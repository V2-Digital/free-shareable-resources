# Project instructions for Claude

This folder is the knowledge base for Project Wayfinder (Tallowood Water, delivered by Halyard Analytics) and an Obsidian vault. All content is fictional example material. See README.md for the layout.

## Answering questions

- Treat the notes in 02_context as the source of truth. Start every task by reading 02_context/00 Index.md, then the notes relevant to the task, and answer from them.
- Do not search 01_inbox or 03_processed to answer questions.
- Open a file in 03_processed only to verify a cited source, to check a fact a note flags as uncertain or inferred, or when the user asks.
- If the notes do not cover something, say what is missing and suggest adding a source to 01_inbox. Do not fill the gap from the processed files or general knowledge.
- 04_work holds working analysis, not agreed facts. Keep its proposals distinct from confirmed context.

## Changing notes

- To process new files in 01_inbox, follow .claude/skills/process-inbox/SKILL.md (the process-inbox skill). Context notes are only changed through that process or when the user asks.
- Input from the user that has no processed source (recollections, estimates, things heard second-hand) goes under an "Unconfirmed input" heading at the bottom of the relevant topic note, one bullet per item with the date, who said it and "unconfirmed". Quote these as unconfirmed, never as fact, and prefer sourced content when they disagree. When a source in 01_inbox confirms or contradicts an item, move it into the main body with a citation (or record the disagreement under open items) and remove it from the heading. Input that fits no topic goes in a small general note linked from 00 Index.md.
- The user adds their own notes in 02_context. Edit notes in place and never delete user content.
- Diagrams live in 02_context/diagrams: a Mermaid source file (.mmd) and a PNG export with the same name. When a diagram changes, update the .mmd first, then regenerate the PNG (for example `npx -y @mermaid-js/mermaid-cli -i x.mmd -o x.png`). Context notes embed the PNG and link to the .mmd.

## Writing conventions

Australian English, dates like 4 November 2026, sentence case headings, no frontmatter, no bold, no em or en dashes in project notes. Be concise and specific, and attribute uncertain or inferred claims.
