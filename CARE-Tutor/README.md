# CARE-Tutor

The core method follows three components in Sections 4.1-4.3:

1. Diagnose cognition from historical exercise records once per session; infer affect from that diagnosis and the full dialogue on every turn.
2. Infer a structured tutoring intention, choose pedagogical strategies, and generate a Socratic tutoring response.
3. Independently review and refine each response, then extract a reusable structured experience after the completed session.

All prompt templates are in `care_tutor/prompts.py`. Retrieval uses four signature fields: emotions, knowledge concepts, learning difficulties, and instructional needs. The bank is created locally at runtime and is empty for a fresh installation.

Run the interactive entry point from the repository root:

```sh
python CARE-Tutor/run.py --input /path/to/session_input.json --output runtime/session.json
```

See the root README for model configuration and `docs/input_format.md` for input requirements.
