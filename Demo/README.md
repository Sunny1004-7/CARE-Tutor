# Demo

`expert/` contains expert-perspective evaluation and reference metrics. `student/` contains the simulated student agent, dialogue generation, and student-perspective evaluation. `rubrics.py` defines the scoring criteria, and `common.py` provides shared utilities.

Run modules from the repository root using `python -m Demo.student.simulate`, `python -m Demo.expert.evaluate`, and `python -m Demo.student.evaluate`. Each command supports `--help`. See the [root README](../README.md) for configuration, input formats, and command examples.
