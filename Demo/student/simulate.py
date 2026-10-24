"""Run a record-grounded learner against CARE-Tutor before separate evaluation."""

import argparse
import json
import os
from pathlib import Path

from Demo.common import LLMClient, require_fields
from care_tutor import CARETutor
from care_tutor.experience import ExperienceBank
from .agent import StudentAgent


def simulate(tutor, student, data, max_turns=10):
    if max_turns < 1:
        raise ValueError("max_turns must be positive.")
    tutor.start_session(data["historical_records"], data["target_exercise"], data.get("conversation_id"))
    labels = []
    states = []
    end_reason = "turn_limit"
    terminal_utterance = None
    for index in range(max_turns):
        reply = student.reply(data["target_exercise"], tutor.history)
        if reply["finished"] and index > 0:
            # Terminal utterances have no tutor prediction and are not metric instances.
            end_reason = "learner_finished"
            terminal_utterance = reply["utterance"]
            break
        labels.append(reply["primary_emotion"])
        states.append(student.state.copy())
        tutor.respond(reply["utterance"])
    result = tutor.finish_session(final_student_message=terminal_utterance)
    result.update({"historical_records": data["historical_records"],
                   "personality_profile": data["personality_profile"],
                   "simulated_student_states": states, "end_reason": end_reason,
                   "references": {"emotions": labels}})
    if end_reason == "learner_finished":
        result["terminal_student_utterance"] = terminal_utterance
    # Weak concepts must come from external annotation, not the tutor's own predictions.
    if "reference_weak_concepts" in data:
        result["references"]["weak_concepts"] = data["reference_weak_concepts"]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--experience-bank", type=Path, default=Path("runtime/experience_bank.json"))
    parser.add_argument("--max-turns", type=int, default=10)
    args = parser.parse_args()
    data = json.loads(args.input.read_text(encoding="utf-8"))
    require_fields(data, ("historical_records", "personality_profile", "target_exercise"))
    student = StudentAgent(LLMClient(model=os.getenv("DEMO_STUDENT_MODEL", "gpt-3.5-turbo")),
                           data["historical_records"], data["personality_profile"])
    tutor = CARETutor(LLMClient(), reviewer=LLMClient(model=os.getenv("CARE_REVIEW_MODEL", "gpt-3.5-turbo")),
                      bank=ExperienceBank(args.experience_bank))
    result = simulate(tutor, student, data, args.max_turns)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False), encoding="utf-8")
    print("Simulated session saved locally. Run each perspective's evaluator separately.")


if __name__ == "__main__":
    main()
