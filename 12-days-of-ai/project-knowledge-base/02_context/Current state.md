# Current state

As at 30 November 2026, week 7 of 12 (delivery weeks started 19 October 2026). Updated at the end of each inbox run.

Source: [[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1|SOW]], [[03_processed/2026-11-04 Wayfinder use cases and acceptance criteria v1.0|use case workbook]], [[03_processed/2026-11-11 Privacy questions with Helen Marsh (Teams chat)|chat with Helen]], [[03_processed/2026-11-17 Triage prototype playback|prototype playback]], [[03_processed/2026-11-24 Evaluation results review|evaluation review]]

Related: [[Engagement and scope]], [[Decisions and open items]], [[Evaluation and guardrails]], [[Meeting log]].

## Summary

- Triage prototype played back on 17 November and accepted with three changes: show a reason, add a deterministic P1 rule layer, and restrict suggestions to 12 fault types plus other. ([[03_processed/2026-11-17 Triage prototype playback|prototype playback]] about 00:20:30)
- First evaluation run on 24 November. All four acceptance criteria measured so far are below target: fault type accuracy (87.3% vs 90%), P1 recall (96.1% vs 98%), groundedness (0.84 vs 0.90) and safety SOP verbatim (19 of 20 vs 100%). ([[03_processed/2026-11-24 Evaluation results review#Triage results|evaluation review, Triage results]])
- The rule layer did not change P1 recall, because neither missed P1 case triggered a rule, and it raised the false P1 rate from 3% to 7%, which Daniel Reyes accepted for the pilot if tracked. Aged care facilities and contamination wording are being added to the rules. ([[03_processed/2026-11-24 Evaluation results review#Triage results|evaluation review, Triage results]])
- Privacy impact assessment draft was due to Helen Marsh on 25 November for the 9 December Responsible AI committee. No source yet confirms it was sent or what the outcome was. ([[03_processed/2026-11-11 Privacy questions with Helen Marsh (Teams chat)#Message 8, Helen Marsh|chat with Helen, message 8]])
- Both pilots are planned to start 12 January 2027 for two weeks. ([[03_processed/2026-11-04 Wayfinder use cases and acceptance criteria v1.0#Pilot|use case workbook, Pilot]])

## Milestones

| Milestone | SOW target | Status |
|---|---|---|
| M1 Discovery complete | 30 October 2026 | Discovery sessions held 21, 23 and 28 October. No acceptance record held. The use case workbook, which should settle the pilot success criteria, is still a draft (4 November). |
| M2 Triage prototype playback | 20 November 2026 | Held 17 November, accepted with changes. |
| M3 Evaluation baseline and PIA draft | 4 December 2026 | Baseline run 24 November. PIA draft submission not confirmed. |
| M4 Pilot readiness and Responsible AI sign-off | 18 December 2026 | Committee meets 9 December. |
| M5 Pilots complete and readout | 29 January 2027 | Not started. |

Milestone targets from ([[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Timeline and milestones|SOW, Timeline and milestones]]).

## Measures against targets

| Criterion | Target | Latest | Date |
|---|---|---|---|
| AC-01 fault type accuracy | 90% | 87.3% | 24 November |
| AC-02 P1 recall | 98% | 96.1%, model only and with rule layer | 24 November |
| AC-05 groundedness | 0.90 | 0.84 | 24 November |
| AC-07 safety SOP verbatim | 100% | 19 of 20 | 24 November |

Targets from ([[03_processed/2026-11-04 Wayfinder use cases and acceptance criteria v1.0#Acceptance criteria|use case workbook, Acceptance criteria]]). Results from ([[03_processed/2026-11-24 Evaluation results review|evaluation review]]). See [[Evaluation and guardrails]].

## Coming up

- 1 December: Daniel to send the aged care facility list. ([[03_processed/2026-11-24 Evaluation results review#Action items|evaluation review, Action items]])
- 8 December: evaluation rerun with re-OCR'd SOPs, revision filter and the expanded critical customer list. ([[03_processed/2026-11-24 Evaluation results review#Decisions|evaluation review, Decisions]])
- 9 December: Responsible AI committee. ([[03_processed/2026-11-11 Privacy questions with Helen Marsh (Teams chat)#Message 8, Helen Marsh|chat with Helen, message 8]])
- 21 December to 5 January: Tallowood Christmas shutdown and IT change freeze, no delivery. ([[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Timeline and milestones|SOW, Timeline and milestones]])
- 12 January 2027: pilots start.
- 29 January 2027: M5, pilots complete and readout. ([[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Timeline and milestones|SOW, Timeline and milestones]])
- End of January 2027: Margaret wants a view on voice for Phase 2. ([[03_processed/2026-11-17 Triage prototype playback|prototype playback]] about 00:19:40)

## Unconfirmed input

- 30 November 2026, Marcus Oduya (unconfirmed): Sione mentioned the field pilot may slip a week because crews will be clearing the backlog built up over the Christmas roster.
