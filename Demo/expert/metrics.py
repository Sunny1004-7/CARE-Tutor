"""Weak Knowledge Recall and Affective Perception Accuracy (Eqs. 12-13)."""

from Demo.common import require_fields
from care_tutor.validation import strings, text


def weak_knowledge_recall(predicted, reference):
    strings(predicted)
    strings(reference)
    truth, prediction = set(reference), set(predicted)
    if not truth:
        return None
    return len(prediction & truth) / len(truth)


def affective_accuracy(predicted, reference):
    strings(predicted)
    strings(reference)
    if len(predicted) != len(reference):
        raise ValueError("Predicted and reference emotions must align one-to-one.")
    if not reference:
        return None
    for label in predicted + reference:
        text(label)
    return sum(a == b for a, b in zip(predicted, reference)) / len(reference)


def reference_metrics(session):
    references = session.get("references")
    if references is None:
        return {"weak_knowledge_recall": None, "affective_perception_accuracy": None}
    require_fields(references, ())
    output = {"weak_knowledge_recall": None, "affective_perception_accuracy": None}
    if "weak_concepts" in references:
        require_fields(session, ("cognitive_profile",))
        require_fields(session["cognitive_profile"], ("weak_concepts",))
        output["weak_knowledge_recall"] = weak_knowledge_recall(
            session["cognitive_profile"]["weak_concepts"], references["weak_concepts"])
    if "emotions" in references:
        require_fields(session, ("turn_traces",))
        if not isinstance(session["turn_traces"], list):
            raise ValueError("turn_traces must be a list.")
        predicted = [turn["learner_profile"]["affective"]["primary_emotion"] for turn in session["turn_traces"]]
        output["affective_perception_accuracy"] = affective_accuracy(predicted, references["emotions"])
    return output
