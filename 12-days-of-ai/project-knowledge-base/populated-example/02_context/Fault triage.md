# Fault triage

Suggest a fault type, a priority and a draft Maximo work order for each new fault contact, for an agent to review and approve.

Source: [[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1|SOW]], [[03_processed/2026-10-21 Contact centre discovery|contact centre discovery]], [[03_processed/2026-10-28 Data and platform session|platform session]], [[03_processed/2026-11-24 Evaluation results review|evaluation review]]

Related: [[Engagement and scope]], [[Decisions and open items]].

## Current process

From ([[03_processed/2026-10-21 Contact centre discovery|contact centre discovery]]):
- About 9,000 fault and service contacts a month: 62% phone, 24% web form, 14% email (about 00:01:40).
- Agents create a Salesforce case, choose one of 46 case types, set P1 to P4, then re-key the work order into Maximo (about 00:04:10).
- Last quarter's QA audit found 18% of fault cases had the wrong type or priority. P1 cases set as P2 are the main concern (about 00:07:30).
- Median contact to work order for P2 web forms is about 40 minutes, because web forms are worked in hourly batches (about 00:18:05).
- Leak customer side vs leak network side is often guessed. Agent shorthand: NWS no water supply, BM burst main, CS customer side (about 00:21:30 and 00:27:10).

## P1 definition

Burst main, no water to a critical customer, sewage overflow into a waterway, or suspected contamination. Critical customers are hospitals, dialysis and anyone on the life support register, which is a flag on the Salesforce account ([[03_processed/2026-10-21 Contact centre discovery|contact centre discovery]] about 00:09:55 and 00:12:40). Aged care facilities are being added ([[03_processed/2026-11-24 Evaluation results review#Decisions|evaluation review, Decisions]]).

## Target process

![[diagrams/triage-flow.png]]

Diagram source: [[diagrams/triage-flow.mmd]].

- Triage polls Salesforce every 5 minutes ([[03_processed/2026-10-28 Data and platform session#Decisions|platform session, Decisions]]).
- Personal information is redacted before the model call ([[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Scope|SOW, Scope]]).
- The model suggests a fault type, priority and draft work order with a reason, because agents will not trust a priority without one ([[03_processed/2026-10-21 Contact centre discovery|contact centre discovery]] about 00:16:20).
- A deterministic rule layer sets P1 on any P1 signal; the model cannot lower it. Nothing goes to the field without a person approving it ([[03_processed/2026-10-21 Contact centre discovery|contact centre discovery]] about 00:15:41).
- ArcGIS asset layers match the reported street and suburb to the nearest network asset and maintenance zone for the draft work order ([[03_processed/2026-10-28 Data and platform session#Key points|platform session, Key points]]).
- On approval, the work order is created in Maximo in WAPPR status through a limited API user, pending CAB ([[03_processed/2026-10-28 Data and platform session#Key points|platform session, Key points]]).
- Runs on Tallowood's Databricks workspace in Azure Australia East. The model is not yet chosen and must keep data in Australia ([[03_processed/2026-10-28 Data and platform session#Key points|platform session, Key points]]).

## Evaluation

Gold set: 612 cases labelled by Ruth's team, 600 used after removing 12 duplicates. Results on 24 November ([[03_processed/2026-11-24 Evaluation results review#Results|evaluation review, Results]]):
- Fault type accuracy 87.3% against 90%. Most errors confuse leak customer side and leak network side.
- P1 recall 96.1% (49 of 51) against 98%. The misses were no water at an aged care facility not on the life support register, and a contamination report phrased as "funny smell after the works on our street". Neither triggered a rule, so the rule layer left recall unchanged and raised the false P1 rate from 3% to 7%.
- Median time to suggestion about 6 minutes against 60 seconds, mostly polling.

Next run 8 December 2026 ([[03_processed/2026-11-24 Evaluation results review#Decisions|evaluation review, Decisions]]).

## Privacy

- A privacy impact assessment and Responsible AI committee sign-off are needed before the pilot. Helen Marsh owns the PIA and needed the draft by 25 November for the 9 December committee. The draft proposes keeping prompt logs for 90 days. ([[03_processed/2026-10-28 Data and platform session#Key points|platform session, Key points]])
- All customer data must stay in Australia (same source).

## Pilot

Fifteen contact centre agents, two weeks from 12 January 2027, the earliest date after the Christmas change freeze ([[03_processed/2026-10-21 Contact centre discovery|contact centre discovery]] about 00:31:05). A possible smaller first week is recorded as unconfirmed in [[Current state]].

## Unconfirmed input

- 25 November 2026, Arjun Mehta (unconfirmed): Lachlan said in passing that CAB approved the WAPPR proposal on 12 November.
