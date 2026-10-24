"""Interact with CARE-Tutor using records supplied outside the repository."""

import argparse
import json
import os
from pathlib import Path

from care_tutor import CARETutor, LLMClient
from care_tutor.experience import ExperienceBank
from care_tutor.validation import require_fields


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="External JSON session input.")
    parser.add_argument("--output", type=Path, required=True, help="Local session output (do not publish).")
    parser.add_argument("--experience-bank", type=Path, default=Path("runtime/experience_bank.json"))
    args = parser.parse_args()
    data = json.loads(args.input.read_text(encoding="utf-8"))
    require_fields(data, ("historical_records", "target_exercise"))
    tutor = CARETutor(LLMClient(), reviewer=LLMClient(model=os.getenv("CARE_REVIEW_MODEL", "gpt-3.5-turbo")),
                      bank=ExperienceBank(args.experience_bank))
    tutor.start_session(data["historical_records"], data["target_exercise"], data.get("conversation_id"))
    print("CARE-Tutor session started. Enter /finish to reflect and save.")
    while True:
        try:
            message = input("Student: ").strip()
        except (EOFError, KeyboardInterrupt):
            message = "/finish"
        if message == "/finish":
            break
        if message:
            result = tutor.respond(message)
            print("Tutor:", result["response"])
            if not result["trace"]["approved"]:
                print("Review status: revision limit reached; final candidate remains unapproved.")
    result = tutor.finish_session()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False), encoding="utf-8")
    print("Session and cross-session reflection saved locally.")


if __name__ == "__main__":
    main()
