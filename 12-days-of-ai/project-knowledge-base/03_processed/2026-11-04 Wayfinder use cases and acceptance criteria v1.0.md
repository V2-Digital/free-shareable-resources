# Wayfinder use cases and acceptance criteria, v1.0

Workbook converted from 2026-11-04 Wayfinder use cases and acceptance criteria v1.0.xlsx. One section per sheet.

## Cover

| Field | Value |
|---|---|
| Document | Wayfinder use cases and acceptance criteria |
| Version | 1.0 |
| Date | 4 November 2026 |
| Owners | Daniel Reyes (use case 1), Sione Taufa (use case 2) |
| Status | Draft for sign-off by Margaret Oyelaran |

## Use cases

| ID | Use case | As a | I want | So that | Priority |
|---|---|---|---|---|---|
| UC1-01 | Triage | contact centre agent | a suggested fault type and priority for each new case | I classify faster and more consistently | Must |
| UC1-02 | Triage | contact centre agent | a draft Maximo work order I can edit and approve | I do not re-key details | Must |
| UC1-03 | Triage | contact centre agent | a short reason for each suggestion | I can judge whether to trust it | Must |
| UC1-04 | Triage | contact centre manager | a weekly report of suggestion accuracy and overrides | I can monitor quality | Should |
| UC1-05 | Triage | water quality team | odour and taste cases clustered by suburb | we spot emerging issues | Could |
| UC2-01 | Field assistant | field crew member | answers to procedure questions with the source document | I can check the answer | Must |
| UC2-02 | Field assistant | field crew member | safety procedures shown in their exact SOP wording | I follow the approved steps | Must |
| UC2-03 | Field assistant | field crew member | past work orders for the asset I am standing at | I learn from previous jobs | Should |
| UC2-04 | Field assistant | field crew member | to use the assistant without mobile coverage | it works in the western zone | Could |

## Acceptance criteria

| ID | Use case | Criterion | Target | Measured on |
|---|---|---|---|---|
| AC-01 | UC1 | Fault type accuracy | 90% or higher | 600 case gold set |
| AC-02 | UC1 | P1 recall | 98% or higher | 600 case gold set |
| AC-03 | UC1 | Suggestion shown after case creation | Within 60 seconds | Pilot telemetry |
| AC-04 | UC1 | Work orders created without agent approval | None | Pilot audit log |
| AC-05 | UC2 | Groundedness | 0.90 or higher | 150 question set |
| AC-06 | UC2 | Answers citing at least one source document | 100% | 150 question set |
| AC-07 | UC2 | Safety SOP answers quoting the verbatim section | 100% | Safety question subset |
| AC-08 | Both | Pilot user satisfaction | 4 out of 5 or higher | End of pilot survey |

## Pilot

| Pilot | Users | Scope | Start | Duration |
|---|---|---|---|---|
| Triage | 15 contact centre agents | Email, web form and typed call notes | 12 January 2027 | 2 weeks |
| Field assistant | 12 field staff, Tallow Creek depot | SOPs, asset manuals, work order history | 12 January 2027 | 2 weeks |
