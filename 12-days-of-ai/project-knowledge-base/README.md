# Project knowledge harness

A worked example of a plain-markdown knowledge base that an AI coding agent (Claude Code or Codex) keeps up to date for a consulting engagement. You drop raw material in an inbox, the agent converts it, files the original as evidence and updates a small set of curated, cited notes. Everyone then asks questions against those notes rather than against a pile of transcripts.

Everything in this repository is fictional. Tallowood Water, Halyard Analytics, Project Wayfinder, every person, number, date and document were invented for the example. Any resemblance to real organisations or people is unintended. Example domains use `.example`.

## Why

Engagements generate a lot of loosely structured material: meeting captions, AI meeting summaries, email threads, statements of work, requirement spreadsheets, chat messages. Asking an agent to search all of it on every question is slow, inconsistent and hard to audit. This harness splits the work in two:

1. Ingest once. A skill reads each new file, converts it to markdown, extracts what matters into topic notes and cites the source.
2. Answer from the notes. Questions are answered only from the curated notes, which carry citations back to the evidence. Gaps are reported, not filled with guesses.

## Layout

| Folder | What lives there |
|---|---|
| `01_inbox/` | New files to process. Empty when up to date. Two example files are left here so you can try it. |
| `02_context/` | Curated topic notes, the source of truth. Start at `00 Index.md`. Diagrams in `02_context/diagrams/` as Mermaid `.mmd` plus PNG. |
| `03_processed/` | A markdown conversion of every processed source, with the original file beside it. Evidence, not reading material. |
| `04_work/` | Working analysis (draft designs, reviews). Not agreed facts. |
| `.claude/skills/process-inbox/` | The inbox processing skill. Claude Code loads it as a skill; Codex is pointed to the same file by `AGENTS.md`. |

The whole folder is also an Obsidian vault, so `[[wikilinks]]`, heading links, backlinks and the graph view work if you open it in Obsidian. Obsidian is optional.

## How it works

```mermaid
flowchart LR
  A[01_inbox<br/>raw files] -->|process-inbox skill| B[03_processed<br/>markdown + original]
  B -->|extract and cite| C[02_context<br/>curated notes]
  C -->|answer from| D[Questions]
  C -.->|inputs to| E[04_work<br/>analysis]
  U[Unsourced user input] -->|Unconfirmed input heading| C
```

The rules that make it trustworthy:

- Notes are the source of truth. The agent reads `02_context/00 Index.md`, then the relevant notes, and answers from them. It does not search `01_inbox` or `03_processed` to answer questions.
- Every fact is traceable. Each note has a `Source:` line, and facts that matter (decisions, numbers, dates, scope, contradictions) carry an inline citation to a heading or an approximate transcript timestamp.
- Uncertainty is visible. Inferred facts are marked as inferred. Things a user says without a source go under an `Unconfirmed input` heading until a source confirms or contradicts them.
- Contradictions are recorded, never silently overwritten. Two disagreeing sources are both recorded and listed as an open item.
- User content is never deleted. People add their own notes in `02_context`; the agent edits in place.

## Try it

1. Open this folder in Claude Code (or Codex).
2. Ask a question, for example "What is the current P1 recall on triage and what is the target?" The agent should answer from `02_context` with citations.
3. Ask something the notes do not cover, for example "What is the Phase 2 budget?" It should say the notes do not cover it and suggest adding a source.
4. Say "process the inbox". Two files are waiting: a steering committee transcript and an email about the privacy impact assessment. Watch the agent convert them, move them to `03_processed`, update the notes and the index, and report what changed and what conflicts.
5. Tell it something without a source, for example "Nina told me agents want the reason shown above the priority." It should record that under `Unconfirmed input` in the relevant note.

To reset after trying it: `git checkout -- . && git clean -fd`.

## Adapting it to your own project

1. Clear `01_inbox`, `03_processed`, `04_work` and `02_context` (keep `00 Index.md` as a skeleton).
2. Rewrite the project background section below. The skill reads it for orientation.
3. Adjust the standing notes list in the skill (step 4) to the topics your project needs.
4. Edit `.claude/skills/process-inbox/SKILL.md` when you change the workflow.

## Project background

This section orients the agent. It is not a source; facts about the project belong in `02_context` with citations.

Halyard Analytics is delivering Project Wayfinder Phase 1 for Tallowood Water, a regional water utility. It is a 12-week AI implementation on Databricks with two use cases: AI triage of customer fault reports into draft Maximo work orders for human approval, and a cited knowledge assistant for field crews over SOPs, asset manuals and work order history. Systems involved: Salesforce Service Cloud, IBM Maximo, SharePoint, ArcGIS and Databricks (Unity Catalog, Vector Search, Model Serving, MLflow evaluation, Databricks Apps). The notes are maintained from the Halyard side.
