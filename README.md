# CARE-Tutor and Demo

Code accompanying **Beyond Knowledge, Toward Care: A Cognition- and Affect-aware Reflective Personalized Tutoring Framework**.

CARE-Tutor is a **Cognition- and Affect-aware REflective personalized Tutoring** framework. Demo is the accompanying **Dual-perspective pre-deployment evaluation** protocol.

This anonymous review release contains the core tutoring framework and the expert- and learner-perspective evaluation code. Experimental datasets, learner records, dialogue transcripts, populated experience repositories, and experimental results are excluded.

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
docs/
  method_alignment.md
  input_format.md
  anonymous_review.md
tests/
  test_workflow.py     Offline behavioral checks with synthetic in-memory fixtures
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

The paper uses GPT-3.5-turbo for tutoring and GPT-4o for evaluation. The internal response reviewer is a separate model call, with an independently configurable model. If a named model is unavailable at your endpoint, select an available model and report the substitution. `OPENAI_BASE_URL` defaults to `https://api.openai.com/v1`; provide the complete compatible API base path when using another endpoint.

## Run CARE-Tutor

Run all commands from the repository root. Supply your own records in the format described in [Input format](docs/input_format.md).

```sh
python CARE-Tutor/run.py --input /path/to/session_input.json --output runtime/session.json --experience-bank runtime/experience_bank.json
```

Enter learner messages interactively, then `/finish` after at least one tutoring turn. Session completion extracts a structured experience for subsequent sessions. The experience bank starts empty; no populated bank is included.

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

Both evaluators also accept a list of session objects. Each perspective has two groups of five criteria. Individual scores range from 0 to 10; group subtotals range from 0 to 50; the total ranges from 0 to 100. Batch summaries average session scores with equal weight. The learner perspective measures simulated **perceptions** of experience and effectiveness. These scores do not establish actual learning gains.

The expert output additionally reports Weak Knowledge Recall and Affective Perception Accuracy when external references are available. Statistical metrics range from 0 to 1 and are not added to rubric totals. Undefined metrics are `null`. See [Input format](docs/input_format.md) for reference annotation and turn alignment.

Keep experience banks separate across evaluation methods or splits. Reset to an empty bank for independent-session evaluation; reuse a bank deliberately for cross-session accumulation experiments. Simulation references are retained for scoring and are never passed to the tutor.

## Offline checks

```sh
python -B -m unittest discover -s tests -v
```

Tests use deterministic model doubles and temporary storage. They verify orchestration, conditioned profiling, bounded revision, reflection persistence, reference metrics, and both scoring perspectives without API calls or experimental data.

## Implementation scope

This release refactors the research implementation into a compact sequential pipeline and rewrites prompts in English to match the supplied manuscript. It is intended to make the method and evaluation protocol inspectable and runnable. It does not contain the original experiment data, original Chinese prompts, baseline implementations, or reported result tables, and does not establish numerical reproduction of the paper. Model outputs, endpoint behavior, supplied records, personality profiles, decoding settings, and experience-bank state can affect results.

See [Method alignment](docs/method_alignment.md) for the mapping to manuscript sections and explicit implementation choices, and [Anonymous review](docs/anonymous_review.md) for release preparation.
