# Demo

Demo implements the dual-perspective pre-deployment evaluation protocol in Section 4.4 and Appendix E.

| Perspective | Code | Assessment |
| --- | --- | --- |
| Expert agent | `expert/evaluate.py` | Affective support and instructional professionalism |
| Student agent | `student/agent.py`, `student/simulate.py`, `student/evaluate.py` | Record-grounded simulation, first-person learning experience, and perceived learning effectiveness |
| Reference statistics | `expert/metrics.py` | Weak Knowledge Recall and Affective Perception Accuracy |

Each evaluator scores the complete tutor-learner trajectory against its ten criteria. The expert judge receives the target exercise and dialogue, without the tutor's internal approval scores or method identity. The student judge receives its historical learning records and the same personality profile used in simulation, in addition to the full dialogue. `rubrics.py` contains all criteria in English.

Run modules from the repository root using `python -m Demo.student.simulate`, `python -m Demo.expert.evaluate`, and `python -m Demo.student.evaluate`. Each command supports `--help`. See the [root README](../README.md) for configuration, input formats, and command examples.
