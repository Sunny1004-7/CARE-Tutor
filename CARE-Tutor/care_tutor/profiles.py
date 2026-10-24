"""Historical cognitive diagnosis and cognition-conditioned affect perception."""

from . import prompts
from .validation import number, records, require_fields, signature, strings, text


def diagnose(client, history):
    records(history)
    result = client.json(prompts.COGNITION, {"historical_records": history}, temperature=0.3, max_tokens=1200)
    require_fields(result, ("overall_summary", "mastered_concepts", "weak_concepts", "detailed_analysis"))
    require_fields(result["overall_summary"], ("exercise_count", "accuracy", "mastery_summary"))
    require_fields(result["detailed_analysis"], ("strengths", "weaknesses"))
    for key in ("mastered_concepts", "weak_concepts"):
        strings(result[key])
    for key in ("strengths", "weaknesses"):
        strings(result["detailed_analysis"][key])
    # Ground observed statistics in the actual input, not generated numbers.
    result["overall_summary"]["exercise_count"] = len(history)
    result["overall_summary"]["accuracy"] = sum(r["correct"] for r in history) / len(history)
    text(result["overall_summary"]["mastery_summary"])
    return result


def perceive_affect(client, cognitive_profile, dialogue, target_exercise):
    result = client.json(prompts.AFFECT, {
        "cognitive_profile": cognitive_profile,
        "dialogue": dialogue,
        "target_exercise": target_exercise,
    }, temperature=0.25, max_tokens=1000)
    require_fields(result, ("primary_emotion", "secondary_emotions", "emotion_intensity",
                           "learning_attitude", "confidence_level", "motivation_level",
                           "cognitive_blockers", "support_needs", "analysis", "retrieval_signature"))
    for key in ("primary_emotion", "learning_attitude", "analysis"):
        text(result[key])
    for key in ("secondary_emotions", "cognitive_blockers", "support_needs"):
        strings(result[key])
    for key, high in (("emotion_intensity", 10), ("confidence_level", 10), ("motivation_level", 5)):
        number(result[key], 1, high)
    signature(result["retrieval_signature"])
    return result
