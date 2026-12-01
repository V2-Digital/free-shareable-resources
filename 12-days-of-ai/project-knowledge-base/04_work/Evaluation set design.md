# Evaluation set design

Working note by Arjun Mehta, started 2 November 2026, updated 25 November 2026. Not a context note: proposals here have not been agreed with Tallowood.

Context: [[Evaluation and guardrails]], [[Fault triage]], [[Field knowledge assistant]].

## Triage gold set

Proposal:
- Stratified sample from three years of Salesforce cases, weighted to over-represent P1 (target at least 50 P1 cases) and the two leak types.
- Ruth's team labels case type (one of the 46) and priority in a spreadsheet, blind to the original agent labels.
- Update 25 November: after the 17 November playback, labels are mapped to the 12 fault types plus other for scoring.
- Hold out 100 cases that are never used for prompt tuning, so the pilot readout reports on untouched data.
- Track model-only and rule-layer results separately, since the rule layer can hide model regressions.
- The aged care and contamination rules were written after seeing the two misses, so report rule-layer recall on the held out cases too.

Questions for Daniel:
- Is a 7% false P1 rate still acceptable once volumes are real, or does it need a ceiling in the acceptance criteria?
- Should agent overrides in the pilot feed a second gold set?

## Field assistant set

Proposal:
- Keep the 150 crew-written questions as the core set and add 30 adversarial questions (superseded SOP revisions, near-duplicate assets, questions with no answer in the corpus).
- Score groundedness and correctness with an LLM judge, calibrated against Sione's manual marks on a 40 question sample.
- Safety questions scored pass or fail on exact SOP text match, not by the judge.

## Metrics we may need that are not in the workbook

- Abstention rate: how often the assistant correctly says it does not know.
- Latency at the 95th percentile, which matters for AC-03.
- Cost per triaged case, for the Phase 2 business case.
- Contact to work order time against the 40 minute P2 web form baseline. It is the first SOW objective and no acceptance criterion covers it.
