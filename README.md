# CARE-Tutor and Demo

Code accompanying **Beyond Knowledge, Toward Care: A Cognition- and Affect-aware Reflective Personalized Tutoring Framework**.

CARE-Tutor is a **Cognition- and Affect-aware REflective personalized Tutoring** framework. Demo is the accompanying **Dual-perspective pre-deployment evaluation** protocol.

CARE-Tutor combines historical-record-grounded cognitive diagnosis, cognition-conditioned affect perception, and explicit pedagogical decisions to generate personalized tutoring responses. Response-level review and cross-session reflection support immediate refinement and experience-informed adaptation. Demo evaluates tutoring sessions from complementary expert and learner perspectives.

## Repository layout

```text
CARE-Tutor/
  care_tutor/
    profiles.py       Historical cognitive diagnosis and conditioned affect perception
    prompts.py        English prompts and the six-category pedagogical taxonomy
    tutor.py          Intentions, strategies, response generation, and refinement
    experience.py     Cross-session reflection storage and signature-based retrieval
    llm.py            Configurable OpenAI-compatible model client
    validation.py     Input and structured-output validation
  run.py              Interactive tutoring entry point
Demo/
  expert/
    evaluate.py       Independent third-person expert evaluation
    metrics.py        Weak Knowledge Recall and Affective Perception Accuracy
  student/
    agent.py          Record- and personality-grounded simulated learner
    simulate.py       Multi-turn interaction with CARE-Tutor
    evaluate.py       First-person learner evaluation
  rubrics.py          Appendix E criteria for both perspectives
  common.py           Evaluation I/O and aggregation
```

## Setup

Use Python 3.10 or newer. The code uses the standard library and requires no third-party runtime packages. A model endpoint and an API key are required for live runs.

Set environment variables in your shell. `.env.example` documents the available variables; it is a template and is not automatically loaded.

PowerShell:

```powershell
$env:OPENAI_API_KEY = "<your-api-key>"
$env:CARE_TUTOR_MODEL = "gpt-3.5-turbo"
$env:CARE_REVIEW_MODEL = "gpt-3.5-turbo"
$env:DEMO_STUDENT_MODEL = "gpt-3.5-turbo"
$env:DEMO_EVALUATOR_MODEL = "gpt-4o"
```

POSIX shell:

```sh
export OPENAI_API_KEY="<your-api-key>"
export CARE_TUTOR_MODEL="gpt-3.5-turbo"
export CARE_REVIEW_MODEL="gpt-3.5-turbo"
export DEMO_STUDENT_MODEL="gpt-3.5-turbo"
export DEMO_EVALUATOR_MODEL="gpt-4o"
```

The default models are GPT-3.5-turbo for tutoring and learner simulation, and GPT-4o for evaluation. The response reviewer runs as a separate model call and can be configured independently through `CARE_REVIEW_MODEL`. `OPENAI_BASE_URL` defaults to `https://api.openai.com/v1`; set it to the compatible API base path when using another endpoint.

## Run CARE-Tutor

Run all commands from the repository root. Prepare a UTF-8 JSON session input using the fields in [Input format](#input-format).

```sh
python CARE-Tutor/run.py --input /path/to/session_input.json --output runtime/session.json --experience-bank runtime/experience_bank.json
```

Enter learner messages interactively, then `/finish` after at least one tutoring turn. Each turn produces a cognitive-affective profile, an instructional intention, selected strategies, and a reviewed tutoring response. The reviewer can request up to three revisions. Session completion extracts a structured experience and stores it in the experience bank for retrieval in subsequent sessions.

## Run Demo

Generate a tutoring trajectory using a simulated learner initialized with historical records and a personality profile:

```sh
python -m Demo.student.simulate --input /path/to/learner_input.json --output runtime/session.json --experience-bank runtime/experience_bank.json --max-turns 10
```

Evaluate the complete trajectory from each perspective independently:

```sh
python -m Demo.expert.evaluate --input runtime/session.json --output runtime/expert_scores.json
python -m Demo.student.evaluate --input runtime/session.json --output runtime/student_scores.json
```

Both evaluators also accept a list of session objects. Each perspective has two groups of five criteria. Individual scores range from 0 to 10; group subtotals range from 0 to 50; the total ranges from 0 to 100. Batch summaries average session scores with equal weight. The expert perspective assesses affective support and instructional professionalism. The learner perspective assesses learning experience and perceived learning effectiveness.

The expert output additionally reports Weak Knowledge Recall and Affective Perception Accuracy when reference annotations are available. These metrics range from 0 to 1 and are reported separately from rubric totals. Undefined metrics are represented as `null`.

Use a separate experience bank for each evaluation method or split. Start with an empty bank for independent-session evaluation, or reuse a bank for cross-session accumulation. Reference annotations are used by the statistical evaluator, while the tutor operates on historical records and the ongoing dialogue.

## Input format

### Tutoring session

| Field | Type | Description |
| --- | --- | --- |
| `conversation_id` | String, optional | Session identifier; generated if absent |
| `historical_records` | Nonempty array of objects | Exercise records preceding the target exercise |
| `historical_records[].exercise` | String | Historical exercise text |
| `historical_records[].concepts` | Nonempty array of strings | Associated knowledge concepts |
| `historical_records[].correct` | Boolean | Observed response correctness |
| `target_exercise` | String | Exercise addressed in the tutoring session |

### Simulated learner

Learner simulation additionally requires a `personality_profile` object with four string fields: `help_seeking_behavior`, `frustration_sensitivity`, `emotional_dynamics`, and `self_evaluation_tendencies`. The learner agent combines this profile with historical exercise records and updates its emotional state during the interaction. The optional `reference_weak_concepts` field supplies an array of concept labels for Weak Knowledge Recall.

### Evaluation session

Both evaluators accept a session object or an array of session objects. Each session has a unique `conversation_id`, a `target_exercise`, and a `dialogue` array. Dialogue entries contain `role` (`student` or `tutor`) and `content` (string), with alternating roles. The learner evaluator also uses the session's `historical_records` and `personality_profile`. Simulation output contains these fields directly.

For Weak Knowledge Recall, provide `references.weak_concepts` and `cognitive_profile.weak_concepts`. For Affective Perception Accuracy, provide `references.emotions` aligned with `turn_traces`, where each trace contains `learner_profile.affective.primary_emotion`. Concept names and emotion labels use exact matching. A terminal learner utterance with no subsequent tutor response remains in the dialogue but has no corresponding affect prediction.

## Output format

Tutoring output contains the dialogue, cognitive profile, per-turn learner profiles, instructional intentions, strategies, review feedback, and session reflection. Simulation output adds the learner's historical records, personality profile, emotional states, and reference annotations. Evaluation output contains criterion scores, category subtotals, the overall score, explanations, and batch means.
