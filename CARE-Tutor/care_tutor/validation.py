"""Explicit validation for structured model outputs and external inputs."""

import math


def require_fields(value, fields):
    if not isinstance(value, dict):
        raise ValueError("Expected a JSON object.")
    missing = set(fields) - value.keys()
    if missing:
        raise ValueError("Missing fields: " + ", ".join(sorted(missing)))
    return value


def number(value, low=0, high=10):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("Expected a numeric score.")
    if not math.isfinite(value) or not low <= value <= high:
        raise ValueError(f"Score must be finite and in [{low}, {high}].")
    return float(value)


def text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Expected a nonempty string.")
    return value


def strings(value):
    if not isinstance(value, list) or any(not isinstance(x, str) for x in value):
        raise ValueError("Expected a list of strings.")
    return value


def signature(value):
    require_fields(value, ("emotions", "knowledge_focus", "difficulty_focus", "learning_needs"))
    for items in value.values():
        strings(items)
    return value


def records(value):
    if not isinstance(value, list) or not value:
        raise ValueError("Provide nonempty historical_records before the target exercise.")
    for record in value:
        require_fields(record, ("exercise", "concepts", "correct"))
        text(record["exercise"])
        strings(record["concepts"])
        if not record["concepts"]:
            raise ValueError("Each exercise must have at least one concept.")
        if type(record["correct"]) is not bool:
            raise ValueError("The correct field must be a JSON boolean.")
    return value


def dialogue(value, complete=True):
    if not isinstance(value, list) or not value:
        raise ValueError("Provide a nonempty dialogue.")
    roles = []
    for turn in value:
        require_fields(turn, ("role", "content"))
        if turn["role"] not in ("student", "tutor"):
            raise ValueError("Dialogue roles must be student or tutor.")
        text(turn["content"])
        roles.append(turn["role"])
    if complete and set(roles) != {"student", "tutor"}:
        raise ValueError("Evaluation requires both student and tutor turns.")
    if any(a == b for a, b in zip(roles, roles[1:])):
        raise ValueError("Dialogue roles must alternate.")
    return value
