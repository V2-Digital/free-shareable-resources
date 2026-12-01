# Engagement and scope

Source: [[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1|SOW]], [[03_processed/2026-10-07 Wayfinder kickoff and scope|email thread]], [[03_processed/2026-11-04 Wayfinder use cases and acceptance criteria v1.0|use case workbook]], [[03_processed/2026-11-17 Triage prototype playback|prototype playback]]

Related: [[Current state]], [[Decisions and open items]], [[Fault triage]], [[Field knowledge assistant]].

## What we are delivering

Project Wayfinder Phase 1 is a 12-week AI implementation by Halyard Analytics for Tallowood Water, on Tallowood's Databricks workspace. ([[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Platform|SOW, Platform]])

Objectives ([[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Objectives|SOW, Objectives]]):
- Reduce time from contact to work order for fault contacts.
- Improve fault type and priority accuracy, especially P1.
- Give field crews fast, cited answers from approved documents.
- Establish a reusable evaluation and guardrail approach.

Margaret Oyelaran's stated priority is triage, driven by board focus on P1 response times after the Hendry Street main burst in August 2026. She wants something in agents' hands by January. ([[03_processed/2026-10-07 Wayfinder kickoff and scope#29 September 2026, Margaret Oyelaran|email, 29 September 2026, Margaret Oyelaran]])

## In scope

- Use case 1, fault triage: suggested fault type, priority and draft Maximo work order for email, web form and typed call note text, approved by an agent before creation. Pilot of up to 15 agents. See [[Fault triage]]. ([[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Use case 1, fault triage|SOW, Use case 1]])
- Use case 2, field knowledge assistant: cited answers from SOPs, asset manuals and work order history on tablets. Pilot of up to 12 field staff at one depot. See [[Field knowledge assistant]]. ([[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Use case 2, field knowledge assistant|SOW, Use case 2]])
- Evaluation and guardrails: labelled evaluation sets, MLflow evaluation, rule layer, redaction, and support for the PIA and Responsible AI review. See [[Evaluation and guardrails]] and [[Privacy and risk]]. ([[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Evaluation and guardrails|SOW, Evaluation and guardrails]])

Typed call notes were confirmed in scope by Grace Whitfield on 7 October after Daniel Reyes pointed out 62% of fault contacts are by phone. ([[03_processed/2026-10-07 Wayfinder kickoff and scope#7 October 2026, Grace Whitfield|email, 7 October 2026, Grace Whitfield]])

## Exclusions

From ([[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Exclusions|SOW, Exclusions]]):
- Call audio, speech to text and voice analytics.
- Automated dispatch or work order creation without human approval.
- Offline or native mobile applications.
- Integrations other than Salesforce Service Cloud, Maximo, SharePoint and ArcGIS.
- Contacts handled by third party providers.
- Production rollout beyond the two pilots.

Several of these are under pressure. See [[Decisions and open items]].

## Deliverables

D1 discovery summary, D2 triage service, D3 field assistant, D4 evaluation pack, D5 pilot readout with Phase 2 recommendation. ([[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Deliverables|SOW, Deliverables]])

## Timeline, team and fee

- Twelve delivery weeks from 19 October 2026, paused for Tallowood's Christmas shutdown and IT change freeze from 21 December 2026 to 5 January 2027. Week 10 starts 11 January 2027. Milestones M1 to M5, ending 29 January 2027. See [[Current state]] for status. ([[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Timeline and milestones|SOW, Timeline and milestones]])
- Team: see [[People]].
- Fee: time and materials capped at $465,000 excluding GST. Cloud and model consumption is paid by Tallowood. ([[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Fees|SOW, Fees]])
- Acceptance: Margaret Oyelaran accepts each deliverable within five business days. Pilot success criteria are to be agreed in the use case workbook during discovery; v1.0 of 4 November is still a draft for her sign-off. ([[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Acceptance|SOW, Acceptance]], [[03_processed/2026-11-04 Wayfinder use cases and acceptance criteria v1.0#Cover|use case workbook, Cover]])

## Assumptions to watch

- Tallowood provides workspace and API access by end of week 1. The SharePoint Graph app registration takes about three weeks, so this assumption is at risk for SharePoint (inferred from [[03_processed/2026-10-28 Data and platform session#Key points|platform session, Key points]]). ([[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Assumptions|SOW, Assumptions]])
- Tallowood SMEs label evaluation data, about 40 hours in total. Ruth's team labelled 612 cases and has a further 150 leak cases to label. ([[03_processed/2026-11-24 Evaluation results review#Action items|evaluation review, Action items]])
- A foundation model that keeps data in Australia is available through Databricks Model Serving. Not yet confirmed, see [[Decisions and open items]].
