"""Evaluate full tutoring sessions from an independent expert perspective."""

from Demo.common import evaluate_rubric, evaluation_cli
from Demo.rubrics import EXPERT_RUBRIC
from .metrics import reference_metrics


def evaluate_session(client, session):
    # Tutor review scores, method names, and experience summaries are not judge evidence.
    context = {key: session[key] for key in ("target_exercise", "dialogue")}
    result = evaluate_rubric(client, """You are an independent educational expert
assessing instructional quality from a third-person perspective. Assess the overall
performance across the complete tutor-learner session against the expert rubric.
Distinguish subject accuracy, pedagogical quality, and affective support.
""", context, EXPERT_RUBRIC, temperature=0.1)
    return {"conversation_id": session["conversation_id"], **result,
            "reference_metrics": reference_metrics(session)}


if __name__ == "__main__":
    evaluation_cli(evaluate_session, EXPERT_RUBRIC, __doc__)
