"""Offline behavioral tests; fixtures are synthetic and never call a model API."""

from copy import deepcopy
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "CARE-Tutor"))

from care_tutor import CARETutor, LLMClient
from care_tutor import prompts
from care_tutor.experience import ExperienceBank
from care_tutor.validation import number
from Demo.common import aggregate, load_sessions
from Demo.expert.evaluate import evaluate_session as expert_evaluate
from Demo.expert.metrics import affective_accuracy, reference_metrics, weak_knowledge_recall
from Demo.rubrics import EXPERT_RUBRIC, STUDENT_RUBRIC
from Demo.student.agent import StudentAgent
from Demo.student.evaluate import evaluate_session as student_evaluate
from Demo.student.simulate import simulate


def signature(label="test-concept"):
    return {"emotions": ["confused"], "knowledge_focus": [label],
            "difficulty_focus": ["test-difficulty"], "learning_needs": ["guided questions"]}


def experience(label="test-concept"):
    return {"problem_scenario": "Synthetic test scenario", "student_profile": {},
            "teacher_intervention": {}, "observed_effect": {"emotion_shift": "unchanged",
            "evidence": "Synthetic test evidence", "understanding_level": 4, "effectiveness_score": 5},
            "experience_summary": "Synthetic test experience", "reuse_guidelines": ["Ask one question"],
            "retrieval_signature": signature(label)}


def history():
    return [{"exercise": "Synthetic historical exercise", "concepts": ["test-concept"], "correct": False}]


def personality():
    return {"help_seeking_behavior": "Asks for a hint", "frustration_sensitivity": "Moderate",
            "emotional_dynamics": "Gradual changes", "self_evaluation_tendencies": "Cautious"}


class ModelDouble:
    def __init__(self, approved=True):
        self.approved = approved
        self.calls = []

    def json(self, system, payload, **kwargs):
        self.calls.append((system, deepcopy(payload)))
        if system == prompts.COGNITION:
            return {"overall_summary": {"exercise_count": 999, "accuracy": 1, "mastery_summary": "Uncertain"},
                    "mastered_concepts": [], "weak_concepts": ["test-concept"],
                    "detailed_analysis": {"strengths": [], "weaknesses": ["test-difficulty"]}}
        if system == prompts.AFFECT:
            return {"primary_emotion": "confused", "secondary_emotions": [], "emotion_intensity": 4,
                    "learning_attitude": "Neutral", "confidence_level": 4, "motivation_level": 3,
                    "cognitive_blockers": ["test-difficulty"], "support_needs": ["guided questions"],
                    "analysis": "Synthetic evidence", "retrieval_signature": signature()}
        if system == prompts.INTENTION:
            return {key: "Synthetic instruction" for key in
                    ("learning_goal", "difficulty_type", "need_level", "learning_preference", "analysis")}
        if system == prompts.STRATEGY:
            return {"primary_strategy": "Diagnostic Inquiry", "secondary_strategies": [],
                    "implementation_approach": "Ask a question", "communication_tone": "Warm",
                    "key_points": ["test-concept"], "pedagogical_rationale": "Identify the gap"}
        if system == prompts.REVIEW:
            return {"approved": self.approved, "overall_score": 8 if self.approved else 4,
                    "professional_score": 8 if self.approved else 4, "affective_score": 8,
                    "reason": "Synthetic review", "feedback": "" if self.approved else "Ask a clearer question"}
        if system == prompts.REFLECTION:
            return experience()
        if "rubric" in payload:
            return {"scores": {name: 8 for group in payload["rubric"].values() for name in group},
                    "evaluation_notes": "I found the question helpful in this synthetic interaction."}
        if "historical_records" in payload:
            return {"utterance": "I need a hint.", "primary_emotion": "confused", "emotion_intensity": 4,
                    "finished": bool(payload["dialogue"])}
        raise AssertionError("Unexpected model task.")

    def complete(self, system, payload, **kwargs):
        self.calls.append((system, deepcopy(payload)))
        return "What part would you try first?"


class WorkflowTests(unittest.TestCase):
    def test_profiles_and_history_reach_affect_and_decisions(self):
        model = ModelDouble()
        tutor = CARETutor(model)
        tutor.start_session(history(), "Synthetic target exercise")
        first = tutor.respond("I am stuck.")
        tutor.respond("I can try the first part.")
        affect_calls = [p for s, p in model.calls if s == prompts.AFFECT]
        self.assertEqual(len(affect_calls[1]["dialogue"]), 3)
        self.assertEqual(affect_calls[0]["cognitive_profile"]["overall_summary"]["accuracy"], 0)
        self.assertEqual(tutor.cognitive["overall_summary"]["exercise_count"], 1)
        intention = next(p for s, p in model.calls if s == prompts.INTENTION)
        self.assertIn("affective", intention["learner_profile"])
        self.assertTrue(first["trace"]["approved"])
        self.assertEqual(first["trace"]["revision_count"], 0)

    def test_revision_cap_preserves_failed_review(self):
        model = ModelDouble(approved=False)
        tutor = CARETutor(model)
        tutor.start_session(history(), "Synthetic target")
        result = tutor.respond("I am stuck.")
        self.assertFalse(result["trace"]["approved"])
        self.assertEqual(result["trace"]["revision_count"], 3)
        self.assertEqual(len(result["trace"]["reviews"]), 4)
        self.assertEqual(sum(s == prompts.RESPONSE for s, _ in model.calls), 4)

    def test_finish_persists_and_retrieves_cross_session_experience(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bank.json"
            tutor = CARETutor(ModelDouble(), bank=ExperienceBank(path))
            tutor.start_session(history(), "Synthetic target")
            tutor.respond("I am stuck.")
            tutor.finish_session()
            loaded = ExperienceBank(path)
            self.assertEqual(len(loaded.retrieve(signature())), 1)
            tutor.start_session(history(), "Synthetic next target")
            result = tutor.respond("I need a hint.")
            self.assertEqual(result["trace"]["retrieved_experience_count"], 1)

    def test_unrelated_experience_is_not_retrieved(self):
        bank = ExperienceBank()
        exp = experience()
        exp["observed_effect"]["effectiveness_score"] = 10
        bank.add(exp)
        unrelated = {field: ["unrelated"] for field in signature()}
        self.assertEqual(bank.retrieve(unrelated), [])

    def test_reference_metrics_and_empty_denominators(self):
        self.assertEqual(weak_knowledge_recall(["a", "a"], ["a", "b"]), 0.5)
        self.assertEqual(affective_accuracy(["calm", "sad"], ["calm", "calm"]), 0.5)
        self.assertIsNone(weak_knowledge_recall([], []))
        self.assertIsNone(affective_accuracy([], []))
        with self.assertRaises(ValueError):
            affective_accuracy(["calm"], [])

    def test_both_perspectives_and_score_aggregation(self):
        model = ModelDouble()
        session = {"conversation_id": "synthetic", "target_exercise": "Synthetic target",
                   "historical_records": history(), "personality_profile": personality(),
                   "dialogue": [{"role": "student", "content": "I need help."},
                                {"role": "tutor", "content": "What would you try?"}]}
        expert = expert_evaluate(model, session)
        learner = student_evaluate(model, session)
        self.assertEqual(expert["total"], 80)
        self.assertEqual(learner["subtotals"]["learning_experience"], 40)
        self.assertNotIn("personality_profile", model.calls[0][1]["context"])
        self.assertEqual(model.calls[1][1]["context"]["personality_profile"], personality())
        self.assertEqual(aggregate([expert, expert], EXPERT_RUBRIC)["mean_total"], 80)
        self.assertEqual(aggregate([learner], STUDENT_RUBRIC)["session_count"], 1)

    def test_simulation_keeps_references_out_of_tutor_context(self):
        model = ModelDouble()
        tutor = CARETutor(model)
        student = StudentAgent(model, history(), personality())
        data = {"historical_records": history(), "target_exercise": "Synthetic target",
                "personality_profile": personality(), "reference_weak_concepts": ["test-concept"]}
        result = simulate(tutor, student, data, max_turns=3)
        self.assertEqual(result["end_reason"], "learner_finished")
        self.assertEqual(len(result["dialogue"]), 3)
        self.assertEqual(result["dialogue"][-1]["content"], result["terminal_student_utterance"])
        self.assertEqual(len(result["turn_traces"]), len(result["references"]["emotions"]))
        self.assertEqual(reference_metrics(result)["affective_perception_accuracy"], 1)
        for system, payload in model.calls:
            if system in (prompts.AFFECT, prompts.INTENTION, prompts.STRATEGY, prompts.RESPONSE, prompts.REVIEW):
                self.assertNotIn("references", payload)
                self.assertNotIn("reference_weak_concepts", payload)

    def test_invalid_records_fail_before_model_call(self):
        model = ModelDouble()
        with self.assertRaises(ValueError):
            CARETutor(model).start_session([], "Synthetic target")
        self.assertEqual(model.calls, [])

    def test_nonfinite_or_boolean_scores_are_rejected(self):
        for value in (float("nan"), float("inf"), True, -1, 11, "8"):
            with self.assertRaises(ValueError):
                number(value)

    def test_malformed_judge_response_does_not_create_default_scores(self):
        class InvalidJudge(ModelDouble):
            def json(self, *args, **kwargs):
                return {"scores": {}, "evaluation_notes": "Invalid test response"}
        session = {"conversation_id": "synthetic", "target_exercise": "Synthetic target", "dialogue": []}
        with self.assertRaises(ValueError):
            expert_evaluate(InvalidJudge(), session)

    def test_duplicate_session_ids_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sessions.json"
            session = {"conversation_id": "synthetic", "target_exercise": "Synthetic target", "dialogue": [
                {"role": "student", "content": "A question"}, {"role": "tutor", "content": "A prompt"}]}
            path.write_text(json.dumps([session, session]), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_sessions(path)

    def test_remote_plaintext_endpoint_is_rejected(self):
        with self.assertRaises(ValueError):
            LLMClient(base_url="http://example.invalid/v1")
        self.assertEqual(LLMClient(base_url="https://example.invalid/api/v1").endpoint,
                         "https://example.invalid/api/v1/chat/completions")


if __name__ == "__main__":
    unittest.main()
