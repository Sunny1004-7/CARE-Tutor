"""Sequential orchestration of the three CARE-Tutor components."""

from copy import deepcopy
import uuid

from . import prompts
from .experience import ExperienceBank
from .profiles import diagnose, perceive_affect
from .validation import number, records, require_fields, strings, text


class CARETutor:
    def __init__(self, client, reviewer=None, bank=None, max_revisions=3, top_k=2):
        if not 0 <= max_revisions <= 3:
            raise ValueError("max_revisions must be between 0 and 3.")
        if top_k < 1:
            raise ValueError("top_k must be positive.")
        self.client = client
        self.reviewer = reviewer or client
        self.bank = bank if bank is not None else ExperienceBank()
        self.max_revisions, self.top_k = max_revisions, top_k
        self.active = False

    def start_session(self, historical_records, target_exercise, conversation_id=None):
        if self.active:
            raise RuntimeError("Finish the current session before starting another.")
        records(historical_records)
        text(target_exercise)
        self.cognitive = diagnose(self.client, historical_records)
        self.target = target_exercise
        self.conversation_id = text(conversation_id) if conversation_id is not None else str(uuid.uuid4())
        self.history, self.traces = [], []
        self.active = True

    def respond(self, student_message):
        if not self.active:
            raise RuntimeError("Start a session before requesting a response.")
        text(student_message)
        current = self.history + [{"role": "student", "content": student_message}]
        affect = perceive_affect(self.client, self.cognitive, current, self.target)
        profile = {"cognitive": self.cognitive, "affective": affect}
        experiences = self.bank.retrieve(affect["retrieval_signature"], self.top_k)
        context = {"target_exercise": self.target, "latest_student_message": student_message,
                   "learner_profile": profile, "dialogue": current, "relevant_experiences": experiences}
        intention = self.client.json(prompts.INTENTION, context, temperature=0.3, max_tokens=800)
        require_fields(intention, ("learning_goal", "difficulty_type", "need_level", "learning_preference", "analysis"))
        for key in ("learning_goal", "difficulty_type", "need_level", "learning_preference", "analysis"):
            text(intention[key])
        context["tutoring_intention"] = intention
        strategies = self.client.json(prompts.STRATEGY, {**context, "strategy_taxonomy": prompts.STRATEGY_TAXONOMY},
                                      temperature=0.4, max_tokens=800)
        require_fields(strategies, ("primary_strategy", "secondary_strategies", "implementation_approach",
                                    "communication_tone", "key_points", "pedagogical_rationale"))
        for key in ("primary_strategy", "implementation_approach", "communication_tone", "pedagogical_rationale"):
            text(strategies[key])
        strings(strategies["secondary_strategies"])
        strings(strategies["key_points"])
        context["pedagogical_strategies"] = strategies
        candidate = self.client.complete(prompts.RESPONSE, context, temperature=0.7, max_tokens=300)
        reviews = []
        for revision in range(self.max_revisions + 1):
            review = self.reviewer.json(prompts.REVIEW, {**context, "candidate_response": candidate},
                                        temperature=0.2, max_tokens=1200)
            require_fields(review, ("approved", "overall_score", "professional_score", "affective_score", "reason", "feedback"))
            if type(review["approved"]) is not bool:
                raise ValueError("The reviewer approval must be a boolean.")
            for key in ("overall_score", "professional_score", "affective_score"):
                number(review[key])
            text(review["reason"])
            review["approved"] = (review["approved"] and review["overall_score"] >= 7
                                  and review["professional_score"] >= 6 and review["affective_score"] >= 6)
            reviews.append(deepcopy(review))
            if review["approved"] or revision == self.max_revisions:
                break
            text(review["feedback"])
            candidate = self.client.complete(prompts.RESPONSE, {**context, "previous_candidate": candidate,
                                             "revision_feedback": review["feedback"]}, temperature=0.8, max_tokens=300)
        trace = {"learner_profile": profile, "tutoring_intention": intention, "strategies": strategies,
                 "retrieved_experience_count": len(experiences), "reviews": reviews,
                 "revision_count": len(reviews) - 1, "approved": reviews[-1]["approved"]}
        # At the cap, retain the last candidate with an explicit failed-review flag.
        self.history = current + [{"role": "tutor", "content": candidate}]
        self.traces.append(trace)
        return {"response": candidate, "trace": deepcopy(trace)}

    def finish_session(self, final_student_message=None):
        if not self.active or not self.history:
            raise RuntimeError("Complete at least one tutoring turn before session reflection.")
        history = list(self.history)
        if final_student_message is not None:
            text(final_student_message)
            history.append({"role": "student", "content": final_student_message})
        snapshot = {"conversation_id": self.conversation_id, "target_exercise": self.target,
                    "cognitive_profile": self.cognitive, "dialogue": history, "turn_traces": self.traces}
        experience = self.client.json(prompts.REFLECTION, snapshot, temperature=0.3, max_tokens=4000)
        self.bank.add(experience)
        self.history = history
        self.active = False
        return deepcopy({**snapshot, "experience": experience})
