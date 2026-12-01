# Decisions and open items

Source: [[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1|SOW]], [[03_processed/2026-10-07 Wayfinder kickoff and scope|email thread]], [[03_processed/2026-10-21 Contact centre discovery|contact centre discovery]], [[03_processed/2026-10-28 Data and platform session|platform session]], [[03_processed/2026-11-24 Evaluation results review|evaluation review]]

Related: [[Current state]], [[Engagement and scope]], [[Fault triage]].

## Decisions

| Date | Decision | Source |
|---|---|---|
| 29 September 2026 | SOW countersigned by Margaret Oyelaran, with triage as the priority. | ([[03_processed/2026-10-07 Wayfinder kickoff and scope#29 September 2026, Margaret Oyelaran\|email, 29 September 2026, Margaret Oyelaran]]) |
| 7 October 2026 | Typed call notes are in scope. Call audio and speech to text stay out. | ([[03_processed/2026-10-07 Wayfinder kickoff and scope#7 October 2026, Grace Whitfield\|email, 7 October 2026, Grace Whitfield]]) |
| 28 October 2026 | Triage polls Salesforce every 5 minutes. Platform events deferred. | ([[03_processed/2026-10-28 Data and platform session#Decisions\|platform session, Decisions]]) |
| 28 October 2026 | Draft work orders created in Maximo in WAPPR status. Agreed in principle, pending CAB. | ([[03_processed/2026-10-28 Data and platform session#Decisions\|platform session, Decisions]]) |
| 24 November 2026 | Aged care facilities added to the critical customer list used by the rule layer. | ([[03_processed/2026-11-24 Evaluation results review#Decisions\|evaluation review, Decisions]]) |
| 24 November 2026 | A 7% false P1 rate is acceptable for the pilot if tracked (Daniel Reyes). | ([[03_processed/2026-11-24 Evaluation results review#Results\|evaluation review, Results]]) |

## Open items

1. Voice. About 62% of fault contacts are by phone and call audio is excluded. Margaret assumed phone calls were included. ([[03_processed/2026-10-07 Wayfinder kickoff and scope#29 September 2026, Margaret Oyelaran|email, 29 September 2026, Margaret Oyelaran]], [[03_processed/2026-10-07 Wayfinder kickoff and scope#6 October 2026, Daniel Reyes|email, 6 October 2026, Daniel Reyes]])
2. After-hours provider. Daniel was unsure whether the outsourced after-hours provider is in scope and Marcus took an action to check. The SOW excludes third party contacts, but no source records an answer to Daniel. ([[03_processed/2026-10-21 Contact centre discovery|contact centre discovery]] about 00:32:20, [[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Exclusions|SOW, Exclusions]])
3. Latency. The target is a suggestion within 60 seconds, but 5 minute polling gave a median of about 6 minutes. Arjun is costing platform events. ([[03_processed/2026-11-24 Evaluation results review#Results|evaluation review, Results]], [[03_processed/2026-11-24 Evaluation results review#Action items|Action items]])
4. Model hosting. Which foundation models are served from Australia East, and on what data processing terms. Owen was due to confirm by 6 November. No source records the answer. ([[03_processed/2026-10-28 Data and platform session#Action items|platform session, Action items]])
5. Maximo write-back. The WAPPR proposal was due at CAB on 12 November. Outcome not sourced; see the unconfirmed input in [[Fault triage]].
6. Accuracy and P1 recall below target. The rule layer caught neither missed P1 case; aged care facilities are being added and Arjun and Ruth are reviewing the contamination wording. Ruth's team is labelling 150 more leak cases. ([[03_processed/2026-11-24 Evaluation results review#Action items|evaluation review, Action items]])
7. Privacy impact assessment. Outcome not yet sourced; Responsible AI committee sign-off on 9 December is needed before the pilot. See [[Fault triage]].
8. No measure for time to work order. It is the first SOW objective and the baseline is a median of about 40 minutes for P2 web forms, but no success criterion measures it (inferred, not raised in any source yet). ([[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Objectives|SOW, Objectives]], [[03_processed/2026-10-21 Contact centre discovery|contact centre discovery]] about 00:18:05)
