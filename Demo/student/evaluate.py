"""Evaluate the session as the same simulated learner who experienced it."""

from Demo.common import evaluate_rubric, evaluation_cli
from Demo.rubrics import STUDENT_RUBRIC
from .agent import validate_personality
from care_tutor.validation import records, require_fields


def evaluate_session(client, session):
    require_fields(session, ("historical_records", "personality_profile"))
    records(session["historical_records"])
    validate_personality(session["personality_profile"])
    context = {key: session[key] for key in ("historical_records", "personality_profile", "target_exercise", "dialogue")}
    result = evaluate_rubric(client, """You are the SAME simulated learner who took
part in the supplied tutoring dialogue. Preserve the cognitive characteristics from
your historical records and the supplied personality, including help seeking,
frustration sensitivity, emotional dynamics, and self-evaluation tendencies.
Evaluate from your FIRST-PERSON experience of the entire session. Explain your
ratings in first person. Rate how the interaction felt and your perceived learning
effectiveness, using the learner rubric rather than an external expert perspective.
""", context, STUDENT_RUBRIC, temperature=0.3)
    return {"conversation_id": session["conversation_id"], **result}


if __name__ == "__main__":
    evaluation_cli(evaluate_session, STUDENT_RUBRIC, __doc__)
