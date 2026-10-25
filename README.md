# CARE-Tutor and Demo

Personalized tutoring code with evaluation from expert and student agent perspectives.

## Code structure

```text
CARE-Tutor/
  run.py                  Interactive tutoring entry point
  care_tutor/
    tutor.py              Tutoring workflow and response review
    profiles.py           Cognitive and affective learner profiles
    experience.py         Experience storage and retrieval
    prompts.py            Agent prompts and teaching strategies
    llm.py                Model API client
    validation.py         Input and output validation
Demo/
  expert/
    evaluate.py           Expert-perspective evaluation
    metrics.py            Knowledge recall and affective accuracy
  student/
    agent.py              Simulated student agent
    simulate.py           Student-tutor dialogue generation
    evaluate.py           Student-perspective evaluation
  rubrics.py              Evaluation criteria
  common.py               Shared evaluation utilities
```

## Usage

Use Python 3.10 or newer and set `OPENAI_API_KEY` in your shell. The code uses the Python standard library. See `.env.example` for model and endpoint settings; set these variables in your shell as needed.

Run the following commands from the repository root.

**Interactive tutoring:**

```sh
python CARE-Tutor/run.py --input /path/to/session_input.json --output runtime/session.json
```

The input JSON contains `target_exercise` and a nonempty `historical_records` array. Each record has `exercise` (text), `concepts` (a list of labels), and `correct` (a boolean). Enter student messages interactively, then `/finish` to save the session.

**Simulated student dialogue:**

```sh
python -m Demo.student.simulate --input /path/to/learner_input.json --output runtime/session.json --max-turns 10
```

Simulation input also includes `personality_profile`, with the string fields `help_seeking_behavior`, `frustration_sensitivity`, `emotional_dynamics`, and `self_evaluation_tendencies`. Experiences are saved to `runtime/experience_bank.json` by default; use `--experience-bank` to select another path.

**Expert and student evaluation:**

```sh
python -m Demo.expert.evaluate --input runtime/session.json --output runtime/expert_scores.json
python -m Demo.student.evaluate --input runtime/session.json --output runtime/student_scores.json
```

Both commands accept the simulation output directly and save scores and evaluation notes as JSON. Use `--help` on any entry point for its command-line options.
