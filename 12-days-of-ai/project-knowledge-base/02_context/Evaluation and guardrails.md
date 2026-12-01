# Evaluation and guardrails

Source: [[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1|SOW]], [[03_processed/2026-10-21 Contact centre discovery|contact centre discovery]], [[03_processed/2026-11-04 Wayfinder use cases and acceptance criteria v1.0|use case workbook]], [[03_processed/2026-11-17 Triage prototype playback|prototype playback]], [[03_processed/2026-11-24 Evaluation results review|evaluation review]]

Related: [[Fault triage]], [[Field knowledge assistant]], [[Privacy and risk]]. Working design for the evaluation sets is in [[04_work/Evaluation set design]] (not agreed).

## Evaluation sets

- Triage gold set: 612 cases labelled by Ruth's team, 600 used after removing 12 duplicates. Labels were given against the 46 case types and mapped to the 12 fault types plus other for scoring ([[03_processed/2026-11-24 Evaluation results review#Triage results|evaluation review, Triage results]]). Ruth offered 600 by 6 November ([[03_processed/2026-10-21 Contact centre discovery|contact centre discovery]] about 00:30:22). A further 150 leak cases are being labelled.
- Field assistant set: 150 questions written by Sione's crews, answers checked by Sione and two senior fitters, with a safety question subset of 20 ([[03_processed/2026-11-24 Evaluation results review#Field assistant results|evaluation review, Field assistant results]]).

## Results

| Criterion | Target | 24 November 2026 |
|---|---|---|
| AC-01 fault type accuracy | 90% | 87.3% |
| AC-02 P1 recall, model only | 98% | 96.1% (49 of 51) |
| AC-02 P1 recall, with rule layer | 98% | 96.1%, no change; false P1 rate up from 3% to 7% |
| AC-05 groundedness | 0.90 | 0.84 |
| Answer correctness | not set | 0.78 |
| AC-07 safety SOP verbatim | 100% | 19 of 20 |

Targets from ([[03_processed/2026-11-04 Wayfinder use cases and acceptance criteria v1.0#Acceptance criteria|use case workbook, Acceptance criteria]]); results from ([[03_processed/2026-11-24 Evaluation results review|evaluation review]]). AC-03, AC-04 and AC-08 are measured in the pilot. AC-06 is measured on the 150 question set but was not reported on 24 November. No criterion measures time from contact to work order; see [[Decisions and open items]].

Error analysis:
- The two missed P1 cases were no water at an aged care facility not on the life support register, and a contamination report phrased as "funny smell after the works on our street".
- Neither miss triggered a rule: aged care facilities were not on the critical customer list, and "funny smell" matches no P1 keyword. Adding plain odour words would flag routine water quality complaints, so Arjun and Ruth are reviewing the contamination wording ([[03_processed/2026-11-24 Evaluation results review#Action items|evaluation review, Action items]]).
- Most fault type errors confuse leak customer side and leak network side.
- About 22% of assistant failures trace to poor OCR. The safety miss quoted a superseded SOP revision.

Next run 8 December 2026. ([[03_processed/2026-11-24 Evaluation results review#Decisions|evaluation review, Decisions]])

## Guardrails

- Human approval before any work order is created; no automated dispatch ([[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Exclusions|SOW, Exclusions]], [[03_processed/2026-10-21 Contact centre discovery|contact centre discovery]] about 00:15:41).
- Deterministic P1 rule layer; the model cannot lower priority below the rules ([[03_processed/2026-11-17 Triage prototype playback|prototype playback]] about 00:10:12).
- Suggestions show a reason so agents can judge trust (about 00:06:30).
- Citations on every assistant answer and verbatim text for safety SOPs. See [[Field knowledge assistant]].
- Redaction before model calls and Responsible AI committee sign-off. See [[Privacy and risk]].
