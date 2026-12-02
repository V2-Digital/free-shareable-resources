# Project knowledge base

A plain-markdown knowledge base that Claude Code keeps up to date for a project. Drop raw material in `01_inbox`, ask Claude Code to process the inbox, and ask questions against the curated notes in `02_context`. See `../populated-example` for a filled-in version.

## Set up

1. Copy this folder and rename it for your project.
2. Fill in the placeholders in `CLAUDE.md`, `02_context/00 Index.md` and the project background below.
3. If your project needs different standing notes, edit the list in step 4 of `.claude/skills/process-inbox/SKILL.md`.
4. Change the writing conventions in `CLAUDE.md` and the skill if Australian English is not your house style.
5. Open the folder in Claude Code, drop your first files in `01_inbox` and say "process the inbox".

The `.gitkeep` files only keep the empty folders in git. Delete them once the folders have content.

## Layout

| Folder | What lives there |
|---|---|
| `01_inbox/` | New files to process. Empty when up to date. |
| `02_context/` | Curated topic notes, the source of truth. Start at `00 Index.md`. Diagrams in `02_context/diagrams/` as Mermaid `.mmd` plus PNG. |
| `03_processed/` | A markdown conversion of every processed source, with the original file beside it. Evidence, not reading material. |
| `04_work/` | Working analysis (draft designs, reviews). Not agreed facts. |
| `.claude/skills/process-inbox/` | The inbox processing skill. |

The folder is also an Obsidian vault, so wikilinks, backlinks and the graph view work if you open it in Obsidian. Obsidian is optional.

## Project background

This section orients the agent. It is not a source; facts about the project belong in `02_context` with citations.

<Two or three sentences: who is delivering what for whom, the main use cases, the systems involved, and whose side the notes are maintained from.>
