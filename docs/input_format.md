# External input and local output formats

Supply UTF-8 JSON files outside the repository or under the ignored `runtime/` directory. No dataset or experimental result files are included in this release.

## Session input

| Field | Type | Meaning |
| --- | --- | --- |
| `conversation_id` | Nonempty string, optional | Anonymous identifier; generated if absent |
| `historical_records` | Nonempty array of objects | Records preceding the target exercise |
| `historical_records[].exercise` | Nonempty string | Historical exercise text |
| `historical_records[].concepts` | Nonempty array of strings | Associated knowledge concept labels |
| `historical_records[].correct` | Boolean | Observed response correctness |
| `target_exercise` | Nonempty string | The next exercise to tutor |

The target answer and future responses must not be placed in the historical records. Use anonymous identifiers and a consistent English concept vocabulary.

## Additional simulation input

`Demo.student.simulate` requires `personality_profile`, an object with four nonempty string fields: `help_seeking_behavior`, `frustration_sensitivity`, `emotional_dynamics`, and `self_evaluation_tendencies`. These describe the simulated learner's behavior and self-assessment style. They are supplied by the caller, not inferred from protected personal attributes.

Optional `reference_weak_concepts` is an array of weak concept labels annotated from the historical records. It is used only for statistical evaluation and is not passed to the tutoring pipeline.

## Evaluation input

Both evaluators accept a session object or an array of session objects. Each object must have a unique `conversation_id`, `target_exercise`, and nonempty `dialogue`. A dialogue is an array of alternating objects with `role` (`student` or `tutor`) and nonempty `content` (string). Both roles must be present. Evaluations use the complete session rather than isolated tutor responses.

The student evaluator additionally requires the original `historical_records` and `personality_profile` to preserve the simulated learner's identity and perspective. The interactive tutor output does not include a simulated personality; to evaluate an interactive transcript with the simulated student judge, supply a personality profile explicitly. Simulation output already contains these fields.

## Optional reference metrics

To compute Weak Knowledge Recall, include `references.weak_concepts` (array of reference labels) and `cognitive_profile.weak_concepts` (array of predicted labels).

To compute Affective Perception Accuracy, include `references.emotions` (array of reference emotion labels) and `turn_traces` (one trace per evaluated learner message). Each trace must contain `learner_profile.affective.primary_emotion`. Array lengths must match. A simulated learner's terminal utterance that ends the session without requesting another tutor response is excluded from this alignment, because no affect prediction is made for it. The simulation writer includes it in the full dialogue for reflection and evaluation, and also records it as `terminal_student_utterance`.

Labels are compared exactly, without inferred synonyms. Missing references or empty reference denominators produce `null`, never fabricated measurements. These two metrics are in [0, 1]; multiply by 100 for percentage display if needed.

## Runtime output

CARE-Tutor writes the dialogue, cognitive profile, per-turn profiles and decisions, review traces, and extracted experience. The simulation writer adds historical records, personality, learner emotion states, the ending condition, and available reference annotations. Evaluators write criterion scores, two group subtotals, the total, explanations, and equal-weight batch means. Raw criterion scores remain unrounded; rounding is a presentation choice.

All generated files, including populated experience banks, are runtime artifacts and must remain outside the review release. Calls may transmit the provided input to the configured model endpoint; use only data you are authorized to submit.
