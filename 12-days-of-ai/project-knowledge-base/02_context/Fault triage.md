# Fault triage

Use case 1. Suggest a fault type, a priority and a draft Maximo work order for each new fault contact, for an agent to review and approve.

Source: [[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1|SOW]], [[03_processed/2026-10-07 Wayfinder kickoff and scope|email thread]], [[03_processed/2026-10-21 Contact centre discovery|contact centre discovery]], [[03_processed/2026-10-28 Data and platform session|platform session]], [[03_processed/2026-11-04 Wayfinder use cases and acceptance criteria v1.0|use case workbook]], [[03_processed/2026-11-17 Triage prototype playback|prototype playback]], [[03_processed/2026-11-24 Evaluation results review|evaluation review]]

Related: [[Evaluation and guardrails]], [[Privacy and risk]], [[Systems and data flow]].

## Current process

- About 9,000 fault and service contacts a month: 62% phone, 24% web form, 14% email. Billing is handled separately. ([[03_processed/2026-10-21 Contact centre discovery|contact centre discovery]] about 00:01:40)
- Agents create a Salesforce case, choose one of 46 case types, set P1 to P4, then re-key the work order into Maximo. ([[03_processed/2026-10-21 Contact centre discovery|contact centre discovery]] about 00:04:10)
- Last quarter's QA audit found 18% of fault cases had the wrong type or priority. P1 cases set as P2 are the main concern. (about 00:07:30)
- Median contact to work order for P2 web forms is about 40 minutes, because web forms are worked in hourly batches. (about 00:18:05)
- Agent free text uses shorthand: NWS, BM, CS. See [[Glossary]]. (about 00:27:10)

## P1 definition

Burst main, no water to a critical customer, sewage overflow into a waterway, or suspected contamination. Critical customers are hospitals, dialysis and anyone on the life support register. ([[03_processed/2026-10-21 Contact centre discovery|contact centre discovery]] about 00:09:55) Aged care facilities are being added to the critical customer list after the first evaluation, and the contamination wording in the rules is being reviewed ([[03_processed/2026-11-24 Evaluation results review#Decisions|evaluation review, Decisions]], [[03_processed/2026-11-24 Evaluation results review#Action items|Action items]]).

## Target process

![[diagrams/triage-flow.png]]

Diagram source: [[diagrams/triage-flow.mmd]].

- Triage polls Salesforce every 5 minutes for new cases ([[03_processed/2026-10-28 Data and platform session#Decisions|platform session, Decisions]]).
- Personal information is redacted before the model call. See [[Privacy and risk]].
- The model suggests one of the top 12 fault types (about 91% of fault volume) or other, a priority and a draft work order, with a one line reason and the phrases it relied on ([[03_processed/2026-11-17 Triage prototype playback|prototype playback]] about 00:06:30 to 00:13:48).
- A deterministic rule layer sets P1 when there is any P1 signal (life support flag, critical customer, keywords). Rules can raise priority; the model can never lower it below the rule result. (about 00:09:45 and 00:10:12) In the first evaluation the rules caught neither of the two P1 cases the model missed. See [[Evaluation and guardrails]].
- The reported street and suburb are matched to the nearest network asset and maintenance zone using ArcGIS asset layers, for the draft work order ([[03_processed/2026-10-28 Data and platform session#Key points|platform session, Key points]]).
- The suggestion appears in a Salesforce side panel, about 20 seconds after the case arrives in the prototype. The agent edits and approves. ([[03_processed/2026-11-17 Triage prototype playback|prototype playback]] about 00:01:10)
- Only on approval is a work order created in Maximo, in WAPPR status (agreed in principle, pending CAB) ([[03_processed/2026-10-28 Data and platform session#Decisions|platform session, Decisions]]).

Scope covers email, web form and typed call note text. Call audio is excluded. ([[03_processed/2026-10-07 Wayfinder kickoff and scope#7 October 2026, Grace Whitfield|email, 7 October 2026, Grace Whitfield]])

## Pilot

Fifteen contact centre agents, two weeks from 12 January 2027 ([[03_processed/2026-11-04 Wayfinder use cases and acceptance criteria v1.0#Pilot|use case workbook, Pilot]]).

## Unconfirmed input

- 25 November 2026, Arjun Mehta (unconfirmed): Lachlan said in passing that CAB approved the WAPPR proposal on 12 November.
