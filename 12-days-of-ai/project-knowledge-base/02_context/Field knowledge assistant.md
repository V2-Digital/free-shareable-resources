# Field knowledge assistant

Use case 2. A tablet web assistant that answers crew questions from SOPs, asset manuals and Maximo work order history, citing the source for every answer.

Source: [[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1|SOW]], [[03_processed/2026-10-23 Field operations discovery|field discovery]], [[03_processed/2026-10-28 Data and platform session|platform session]], [[03_processed/2026-11-04 Wayfinder use cases and acceptance criteria v1.0|use case workbook]], [[03_processed/2026-11-24 Evaluation results review|evaluation review]]

Related: [[Evaluation and guardrails]], [[Systems and data flow]].

## Current situation

- Tallow Creek is the largest depot, with 38 field staff working in crews of two or three. ([[03_processed/2026-10-23 Field operations discovery|field discovery]] about 00:00:20)
- About 2,400 SOPs and manuals in SharePoint, many scanned. Finding one on a tablet in the field is impractical, so crews phone colleagues. (about 00:02:50)
- Two senior fitters retire in 2027 and new starters rely on them. (about 00:08:15)

## Requirements

- Every answer cites its source document with a link to the page ([[03_processed/2026-10-23 Field operations discovery|field discovery]] about 00:14:05). AC-06 requires a citation on 100% of answers ([[03_processed/2026-11-04 Wayfinder use cases and acceptance criteria v1.0#Acceptance criteria|use case workbook, Acceptance criteria]]).
- Safety procedures (confined space, chlorine handling, isolations) must show the exact SOP wording, not a paraphrase ([[03_processed/2026-10-23 Field operations discovery|field discovery]] about 00:14:30). AC-07 requires this for 100% of safety answers.
- Only the current revision of each SOP is indexed, after an evaluation answer quoted a superseded chlorine handling SOP ([[03_processed/2026-11-24 Evaluation results review#Field assistant results|evaluation review, Field assistant results]]).
- Past work orders for the asset in front of the crew (UC2-03, Should). Offline use (UC2-04, Could) is excluded from Phase 1. See [[Decisions and open items]].

## Build notes

- The SOP library will be re-OCR'd with a layout aware model; about 22% of evaluation failures traced to poor text extraction from scanned PDFs, mostly older pump station manuals ([[03_processed/2026-11-24 Evaluation results review#Field assistant results|evaluation review, Field assistant results]]).
- Work order history for UC2-03 comes from Maximo long descriptions, which can contain customer names and addresses. Redaction is only planned for triage so far (inferred). See [[Privacy and risk]].
- SharePoint access depends on the Graph app registration ([[03_processed/2026-10-28 Data and platform session#Action items|platform session, Action items]]).

## Pilot

Twelve field staff at Tallow Creek, two weeks from 12 January 2027 ([[03_processed/2026-11-04 Wayfinder use cases and acceptance criteria v1.0#Pilot|use case workbook, Pilot]]). Sione can only release crews in January because crews are on an emergency-only Christmas roster from 21 December to 5 January ([[03_processed/2026-10-23 Field operations discovery|field discovery]] about 00:20:10). A possible one week slip is recorded as unconfirmed in [[Current state]].
