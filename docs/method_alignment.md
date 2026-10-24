# Alignment with the manuscript

| Manuscript component | Implementation | Representation |
| --- | --- | --- |
| Section 4.1, Eq. 1 | `CARE-Tutor/care_tutor/profiles.py:diagnose` | Completion/accuracy/mastery summary, mastered and weak concepts, detailed strengths and weaknesses |
| Section 4.1, Eq. 2 | `profiles.py:perceive_affect` | Emotions and intensity; attitude, confidence, motivation; barriers and support needs; retrieval signature |
| Unified learner profile | `tutor.py:respond` | Cognitive and affective profiles combined before pedagogical decisions |
| Section 4.2, Eq. 3 | `prompts.py:INTENTION` and `tutor.py` | Goal, difficulty type, need level, instructional preference, pedagogical analysis |
| Section 4.2, Eq. 4; Appendix C | `prompts.py:STRATEGY_TAXONOMY` | Six categories; primary/secondary strategies, implementation, tone, key points, rationale |
| Section 4.2, Eq. 5 | `prompts.py:RESPONSE` | Socratic response conditioned on learner profile, intention, strategies, and experience |
| Section 4.3, Eq. 6 | `prompts.py:REVIEW` and `tutor.py` | Independent approval, knowledge professionalism, affective appropriateness, revision feedback |
| Section 4.3, structured experience | `tutor.py:finish_session`, `experience.py` | Scenario, learner profile, intervention, observed effect, summary, guidelines, signature |
| Section 4.3, Eq. 7 | `experience.py:retrieve` | Ranked signature-field matches, returning the top two by default |
| Section 4.4.1, Eq. 8 | `Demo/student/agent.py` | Historical records, predefined personality, evolving emotional state |
| Section 4.4.1, Eq. 9; Table 6 | `Demo/student/evaluate.py`, `Demo/rubrics.py` | First-person assessment of experience and perceived effectiveness |
| Section 4.4.2, Eqs. 10-11; Table 7 | `Demo/expert/evaluate.py`, `Demo/rubrics.py` | Independent session-level expert rubric assessment |
| Section 4.4.2, Eqs. 12-13 | `Demo/expert/metrics.py` | Weak Knowledge Recall and Affective Perception Accuracy |

## Explicit release choices

This is an English refactoring of the core research code, aligned with the manuscript. Synchronous orchestration replaces the original message-routing runtime while retaining the cognitive-affective, intention-strategy-response, review, and session-reflection stages. The affect prompt explicitly receives both cognitive evidence and the complete dialogue. Intentions are framed as the tutor's instructional objectives. Evaluation uses the manuscript's unified 0-10 scale and full-session rubrics.

The manuscript specifies a maximum of three revision rounds. The release interprets this as one initial candidate and up to three revised candidates, each independently reviewed (up to four reviews). Approval requires an overall score of at least 7 and each aspect score of at least 6, inherited from the research implementation. At the revision cap, the final candidate is retained and explicitly marked unapproved if it still fails review; reaching the cap never changes its approval status.

The manuscript leaves the retrieval formula unspecified beyond signature-field matching. This implementation uses the research code's weights: emotion 2.0, difficulty 1.5, knowledge 1.0, and instructional need 0.8 per exact matching label. A bounded effectiveness contribution of up to 1.0 supplements matching experiences. An experience with zero signature overlap is excluded, even if its effectiveness score is high. Duplicate labels do not increase similarity. The default is two retrieved experiences.

The default temperatures are inherited where corresponding research calls exist: cognitive diagnosis 0.3, affect perception 0.25, intention 0.3, strategy 0.4, initial response 0.7, revision 0.8, internal review 0.2, reflection 0.3, expert evaluation 0.1, and learner evaluation 0.3. The simulated learner uses 0.7; the default session cap of ten tutor turns is an adjustable release setting rather than a manuscript claim. Token limits are visible at call sites. Outputs are validated; malformed model responses raise errors rather than inserting synthetic fallback profiles or scores.

Reference concept names and emotion labels must use the same annotation vocabulary as predictions. Metrics use exact, case-sensitive matching. An empty reference concept set has undefined recall; no emotion instances have undefined accuracy. Both are represented as `null`. Recall is computed per session; emotion accuracy is computed across aligned predicted turns within that session. Rubric batch means weight sessions equally; this release does not impose a cross-session aggregation convention for reference metrics that is unspecified by the manuscript.

Historical input must exclude the target exercise's response. The code cannot infer chronological leakage from free-form exercise text; the caller is responsible for a valid historical/target split. Ground-truth weak concepts require caller-supplied annotations derived from historical records. Simulated emotion references are the learner agent's generated labels, representing a controlled simulation reference rather than human emotion ground truth.

Perceived learning effectiveness and reflection effectiveness scores are model judgments grounded in dialogue. They must not be interpreted as measured human learning gains. No result reproduction claim is made without the omitted datasets, annotations, original prompts, exact evaluation inputs, and model access.
