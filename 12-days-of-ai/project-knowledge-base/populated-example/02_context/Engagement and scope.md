# Engagement and scope

Source: [[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1|SOW]], [[03_processed/2026-10-07 Wayfinder kickoff and scope|email thread]]

Related: [[Current state]], [[Decisions and open items]], [[Fault triage]].

## What we are delivering

Project Wayfinder Phase 1 is a 12-week AI fault triage implementation by Halyard Analytics for Tallowood Water, on Tallowood's Databricks workspace. For email, web form and typed call note text, it suggests a fault type, a priority and a draft Maximo work order, which an agent approves before anything is created. ([[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Scope|SOW, Scope]])

Objectives ([[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Objectives|SOW, Objectives]]):
- Reduce time from contact to work order for fault contacts.
- Improve fault type and priority accuracy, especially P1.
- Establish a reusable evaluation and guardrail approach.

Margaret Oyelaran wants something in agents' hands by January, driven by board focus on P1 response times after the Hendry Street main burst in August 2026. ([[03_processed/2026-10-07 Wayfinder kickoff and scope#29 September 2026, Margaret Oyelaran|email, 29 September 2026, Margaret Oyelaran]])

Typed call notes were confirmed in scope by Grace Whitfield on 7 October after Daniel Reyes pointed out 62% of fault contacts are by phone. ([[03_processed/2026-10-07 Wayfinder kickoff and scope#7 October 2026, Grace Whitfield|email, 7 October 2026, Grace Whitfield]])

## Pilot success criteria

Fault type accuracy of 90% or higher and P1 recall of 98% or higher on a gold set of about 600 cases, a suggestion within 60 seconds of case creation, and no work order without agent approval. ([[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Pilot success criteria|SOW, Pilot success criteria]])

## Exclusions

Call audio and speech to text; automated dispatch or work order creation without approval; integrations other than Salesforce, Maximo and ArcGIS; contacts handled by third party providers; production rollout beyond the pilot. ([[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Exclusions|SOW, Exclusions]]) Voice and the after-hours provider are under pressure. See [[Decisions and open items]].

## Deliverables, timeline and fee

- D1 discovery summary, D2 triage service, D3 evaluation pack, D4 pilot readout with Phase 2 recommendation. ([[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Deliverables|SOW, Deliverables]])
- Twelve delivery weeks from 19 October 2026, paused for the Christmas shutdown and IT change freeze from 21 December 2026 to 5 January 2027. Milestones M1 to M4, ending 29 January 2027. See [[Current state]]. ([[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Timeline and milestones|SOW, Timeline and milestones]])
- Time and materials capped at $380,000 excluding GST. Cloud and model consumption is paid by Tallowood. ([[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Fees|SOW, Fees]])
- Margaret Oyelaran accepts each deliverable within five business days. ([[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Acceptance|SOW, Acceptance]])

## Assumptions to watch

From ([[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Assumptions|SOW, Assumptions]]):
- Tallowood SMEs label evaluation data, about 40 hours. Ruth's team has labelled 612 cases and has 150 more to do, so this is likely exceeded (inferred).
- A foundation model that keeps data in Australia is available through Model Serving. Not yet confirmed.
- Privacy and Responsible AI approvals are obtained before the pilot starts.
