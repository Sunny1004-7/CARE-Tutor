"""Cross-session experience accumulation and signature-based retrieval (Eq. 7)."""

import json
from pathlib import Path

from .validation import number, require_fields, signature, strings, text

WEIGHTS = {"emotions": 2.0, "difficulty_focus": 1.5, "knowledge_focus": 1.0, "learning_needs": 0.8}


def validate_experience(value):
    require_fields(value, ("problem_scenario", "student_profile", "teacher_intervention",
                           "observed_effect", "experience_summary", "reuse_guidelines", "retrieval_signature"))
    for key in ("problem_scenario", "experience_summary"):
        text(value[key])
    for key in ("student_profile", "teacher_intervention"):
        require_fields(value[key], ())
    require_fields(value["observed_effect"], ("emotion_shift", "evidence", "understanding_level", "effectiveness_score"))
    for key in ("understanding_level", "effectiveness_score"):
        number(value["observed_effect"][key])
    strings(value["reuse_guidelines"])
    signature(value["retrieval_signature"])
    return value


class ExperienceBank:
    def __init__(self, path=None):
        self.path = Path(path) if path else None
        self.experiences = []
        if self.path and self.path.exists():
            data = json.loads(self.path.read_text(encoding="utf-8"))
            require_fields(data, ("experiences",))
            if not isinstance(data["experiences"], list):
                raise ValueError("The experience bank must contain an experiences list.")
            self.experiences = [validate_experience(e) for e in data["experiences"]]

    def retrieve(self, query, top_k=2):
        signature(query)
        if top_k < 1:
            raise ValueError("top_k must be positive.")
        ranked = []
        for index, experience in enumerate(self.experiences):
            stored = experience["retrieval_signature"]
            match = sum(weight * len(set(query[field]) & set(stored[field])) for field, weight in WEIGHTS.items())
            if match <= 0:
                continue
            effectiveness = number(experience["observed_effect"]["effectiveness_score"])
            ranked.append((match + min(1.0, effectiveness / 10), index, experience))
        ranked.sort(key=lambda item: (-item[0], item[1]))
        return [item[2] for item in ranked[:top_k]]

    def add(self, experience):
        validate_experience(experience)
        updated = self.experiences + [experience]
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            temporary = self.path.with_suffix(self.path.suffix + ".tmp")
            temporary.write_text(json.dumps({"experiences": updated}, indent=2, allow_nan=False), encoding="utf-8")
            temporary.replace(self.path)
        self.experiences = updated
