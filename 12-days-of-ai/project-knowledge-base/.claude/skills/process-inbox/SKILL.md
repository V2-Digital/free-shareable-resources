---
name: process-inbox
description: "Process new files in this project's 01_inbox: convert each to markdown in 03_processed with the original beside it, then update the 02_context notes with extracted facts that cite the processed source. Use when the user asks to process the inbox, ingest new files, or update the project context from new source material. Ordinary project questions and direct note corrections do not need it."
---

# Inbox processing

Use when the user asks to process the inbox, ingest new files, or update the project context from new source files.

## Folder layout

The project root is the folder containing README.md, CLAUDE.md, AGENTS.md and 02_context/00 Index.md. It is also the Obsidian vault root, so wikilinks resolve across all folders. Work in place.

- 01_inbox: new files dropped by the user. Empty only when every source file has been processed successfully. Ignore operating-system metadata such as .DS_Store.
- 02_context: curated markdown notes. Only relevant extracted information lives here, never full documents.
- 03_processed: a markdown conversion of every inbox file, with the original file beside it.
- 04_work: working analysis. Not changed by this skill unless the user asks.

Keep it simple. Do not add folders, databases or tooling beyond this unless asked.

## Steps

1. Read README.md (including Project background), CLAUDE.md and 02_context/00 Index.md so you know the rules and what is already captured. List 01_inbox, ignoring .DS_Store. If no source files remain, say the inbox is empty and stop without changing files.
2. Convert each file to markdown in 03_processed, named after the original with a .md extension. Never overwrite an existing file. Check first and ask, or add a suffix.
   - .vtt (Teams captions): group consecutive cues by the same speaker into one turn, but start a new turn when that speaker resumes after a gap of more than 10 seconds, so every timestamp a note cites appears in the conversion. Keep the start time (hh:mm:ss) on each turn, strip the `<v>` tags, decode HTML entities such as &amp;. Add a note at the top that captions are lossy and speaker labels can be wrong.
   - .eml: use Python's email module with policy.default. Keep From, To, Cc, Date and Subject, take the plain body (or convert HTML), drop inline images, signatures, contact lines and confidentiality disclaimers. Give each message in the quoted chain its own heading in the form "## 2 October 2026, Grace Whitfield" (date, then sender) so notes can link to a specific message.
   - .docx: use the available documents skill, or pandoc -t gfm --wrap=none when installed, or python-docx. Keep the document's headings so notes can link to them. HTML tables are acceptable.
   - .pdf, .pptx, .xlsx: use the matching skill or a suitable local library. Keep page or slide order, sheet names as headings and meaningful table values.
   - AI meeting summaries and pasted chats already in markdown: keep the original beside the processed copy as "<name> (original).md". In the processed copy, fix obvious heading structure so notes can link to sections, but do not change the content.
   - Anything else: tell the user and leave it in the inbox.
3. Check extraction quality. If conversion fails or is materially incomplete, leave the original in the inbox, report the problem and do not mark it processed. Read successfully converted files fully. Transcripts are lossy, so only record facts you can follow with reasonable confidence and flag the rest.
4. Update 02_context:
   - Add new facts to the existing note they belong in. Create a new note only for a genuinely new topic or process.
   - Do not duplicate content across notes. Link between notes with `[[wikilinks]]`.
   - Keep the standing notes current: Current state, Engagement and scope, Decisions and open items, People, Systems and data flow, the use case notes, Evaluation and guardrails, Privacy and risk, Pain points and opportunities, Meeting log, Glossary.
   - Update Current state last, so it reflects everything processed in this run, and change its "as at" date.
   - When new information contradicts an existing note, update the note and mention the change in your summary. Do not silently overwrite. Where two sources disagree, record both and list it in Decisions and open items.
   - Check each "Unconfirmed input" section. If a new source confirms or contradicts an item, move it into the body with a citation (or record the disagreement) and remove the bullet.
   - Add new notes to 00 Index.md and add each new source to its Sources list.
   - Notes are plain markdown with sentence case headings and no frontmatter. The user adds their own notes in this folder, so edit rather than rewrite whole files and never delete user content.
5. Cite sources (see below).
6. Move only successfully converted and incorporated originals into 03_processed using mv -n. Check for name collisions first and use matching suffixes rather than overwrite. Verify each move. Report the inbox empty only when no source files remain.
7. Reply briefly: which files were processed, which notes changed or were created, anything contradictory or unclear, and any open questions or actions found.

## Citing sources

Every fact added to a context note must be traceable to a processed file.

- Put a "Source:" line at the top of each note listing the processed files it draws on, as wikilinks to the .md file without the extension, for example [[03_processed/2026-10-21 Contact centre discovery]]. Update it whenever a new source adds to the note.
- Cite inline on facts that matter: decisions, numbers, dates, scope changes, contradictions and anything uncertain. Do not cite every sentence.
- Use an alias so notes stay readable, and make the citation as specific as the source allows:
  - Documents: link to the heading, for example [[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Exclusions|SOW, Exclusions]]. Obsidian heading links do not work for headings containing a colon or for duplicated headings. Use the nearest parent heading, or the file plus a section name in plain text.
  - Emails: link to the message heading, for example [[03_processed/2026-10-07 Wayfinder kickoff and scope#2 October 2026, Grace Whitfield|email, 2 October 2026, Grace Whitfield]].
  - Transcripts: link to the file with a short alias and give the start time of the turn as it appears in the processed file, in plain text, for example ([[03_processed/2026-10-21 Contact centre discovery|contact centre discovery]] about 00:12:40). Timestamps are used because captions are too lossy to anchor to exact text.
- Put inline citations in brackets at the end of the bullet or sentence they support.
- If a fact is inferred rather than stated, say so alongside the citation.
- When a heading in a processed file is not unique or does not exist, link to the file only.
- Always prefix processed links with 03_processed/ so Obsidian cannot resolve them to a context note with the same name.
- Add each new source to the Sources list in 00 Index.md with a short description, its date and the date it was processed.
- After updating notes, check that every `[[link]]` resolves to an existing note, processed file or heading.
- Diagrams go in 02_context/diagrams as a .mmd source and a PNG export with the same name. Notes embed the PNG and link to the .mmd.

## Writing conventions

- Australian English (organise, programme only for schedules, 27 October 2026 date style).
- No em or en dashes. No bold. Plain, concise prose, short bullets where the content is a list.
- Be specific: names, numbers, dates and the system involved. Attribute claims to a person or source when it matters.
- Mark inferred roles or uncertain facts as such.
