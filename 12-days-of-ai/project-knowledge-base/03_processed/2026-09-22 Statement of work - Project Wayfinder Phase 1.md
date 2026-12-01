# Statement of work: Project Wayfinder, Phase 1

Converted from 2026-09-22 Statement of work - Project Wayfinder Phase 1.docx.

Client: Tallowood Water. Consultant: Halyard Analytics Pty Ltd. Date: 22 September 2026. Version 1.0.

## Background

Tallowood Water's contact centre handles about 9,000 fault and service contacts a month. Agents classify each contact in Salesforce Service Cloud and re-key work orders into IBM Maximo. Field crews rely on around 2,400 SOPs and asset manuals held in SharePoint. Tallowood wants to test whether AI can make triage faster and more accurate, and make operational knowledge easier for crews to find, with appropriate controls.

## Objectives

- Reduce time from contact to work order for fault contacts.
- Improve the accuracy of fault type and priority classification, especially P1.
- Give field crews fast, cited answers from approved operational documents.
- Establish an evaluation and guardrail approach Tallowood can reuse for later AI use cases.

## Scope

### Use case 1, fault triage

For email and web form contacts, and the text of call notes typed by agents, suggest a fault type, a priority and a draft Maximo work order. An agent reviews and approves every suggestion before a work order is created. Piloted with up to 15 contact centre agents.

### Use case 2, field knowledge assistant

A web assistant for tablets that answers crew questions from SOPs, asset manuals and Maximo work order history, citing the source document for every answer. Piloted with up to 12 field staff at one depot.

### Evaluation and guardrails

Labelled evaluation sets for both use cases, automated evaluation with MLflow, a rule layer for safety-critical decisions, redaction of personal information before model calls, and support for Tallowood's privacy impact assessment and Responsible AI committee review.

### Platform

Delivered on Tallowood's existing Databricks workspace: Unity Catalog, Vector Search, Model Serving, MLflow and Databricks Apps. Integrations limited to Salesforce Service Cloud, IBM Maximo, SharePoint and ArcGIS.

## Deliverables

| Deliverable | Description |
|---|---|
| D1 Discovery summary | Current state, data assessment and pilot design. |
| D2 Triage service | Classification, rule layer, draft work order and Salesforce side panel. |
| D3 Field assistant | Retrieval index, assistant app and citation display. |
| D4 Evaluation pack | Evaluation sets, results and monitoring dashboard. |
| D5 Pilot readout | Pilot results, value assessment and Phase 2 recommendation. |

## Exclusions

- Call audio, speech to text and voice analytics.
- Automated dispatch or work order creation without human approval.
- Offline or native mobile applications.
- Integrations other than Salesforce Service Cloud, IBM Maximo, SharePoint and ArcGIS.
- Contacts handled by third party providers.
- Production rollout beyond the two pilots.

## Assumptions

- Tallowood provides workspace access and system API access by the end of week 1.
- Tallowood subject matter experts label evaluation data, about 40 hours in total.
- A foundation model that keeps data in Australia is available through Databricks Model Serving.
- Tallowood's privacy and Responsible AI approvals are obtained before pilots start.

## Timeline and milestones

Twelve delivery weeks starting 19 October 2026. There is no delivery during Tallowood's Christmas shutdown and IT change freeze from 21 December 2026 to 5 January 2027, when field crews work an emergency-only roster. Week 10 starts on 11 January 2027.

| Milestone | Week | Target date |
|---|---|---|
| M1 Discovery complete | 2 | 30 October 2026 |
| M2 Triage prototype playback | 5 | 20 November 2026 |
| M3 Evaluation baseline and PIA draft | 7 | 4 December 2026 |
| M4 Pilot readiness and Responsible AI sign-off | 9 | 18 December 2026 |
| M5 Pilots complete and readout | 12 | 29 January 2027 |

## Team

| Name | Role | Allocation |
|---|---|---|
| Grace Whitfield | Engagement Director | 10% |
| Marcus Oduya | Delivery Lead | 60% |
| Arjun Mehta | Lead AI Engineer | 100% |
| Bec Lindqvist | Data Engineer | 100% |
| Nina Park | UX Designer, from week 3 | 50% |

## Fees

Time and materials, capped at $465,000 excluding GST. Cloud and model consumption costs are paid by Tallowood directly and are not included.

## Acceptance

Each deliverable is accepted by the Tallowood sponsor, Margaret Oyelaran, Executive General Manager Customer and Operations, within five business days of delivery. Pilot success criteria are agreed in the use cases and acceptance criteria workbook during discovery.
