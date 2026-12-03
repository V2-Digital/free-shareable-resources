---
name: memory-cleanup
description: Visualize and prune Claude Code auto memory. Use this whenever the user wants to see, list, browse, review, audit, inspect or "show me" what Claude remembers about them or the project, asks "what's in your memory", "what have you saved", "what do you remember about me", or wants to clean up, prune, tidy, forget, delete or remove memories, stale notes, duplicates, or anything in the ~/.claude/projects memory folder or MEMORY.md. Also use when MEMORY.md is near its 200-line / 25KB load limit or the user says Claude keeps acting on outdated memories.
---

# Memory cleanup

Claude Code's auto memory lives in a per-repo directory (default `~/.claude/projects/<project>/memory/`). It holds a `MEMORY.md` index (only the first 200 lines / 25KB load each session) plus one topic file per memory, each with YAML frontmatter that usually has `name`, `description`, `type` (`user`, `feedback`, `project`, `reference`) and `modified`.

This skill does two things: shows the user what is stored in a way that's easy to scan, and removes the memories they decide they don't need, safely. CLAUDE.md files are out of scope: those are the user's own instructions, so don't touch them here.

## Workflow

### 1. Build the report

Run from the project the user is working in:

```bash
python3 ~/.claude/skills/memory-cleanup/scripts/memory_report.py --html /tmp/memory-report.html
```

(Adjust the path if the skill is installed elsewhere, e.g. `.claude/skills/memory-cleanup/` in the project.)

The script finds the memory directory the same way Claude Code does: `autoMemoryDirectory` from settings, then `CLAUDE_CODE_PROJECT_DIR_NAME`, then the git repo root (shared across worktrees), then the cwd.

**One project per run, and ask before looking elsewhere.** If the script errors, or the folder it found holds no memories (`total` is 0), don't go and report on other projects by yourself. Run `memory_report.py --list`, then ask which project to review with AskUserQuestion: one single-select question, header `Project`, naming the current project in the question ("<repo> has no saved memories. Which project's memory do you want to review?"), up to 4 options for the folders with the most memories (label = the short repo name, description = "<n> memories"), the rest reachable through "Other". Then rerun with `--dir <path>` and `--html` for **that one project only**, and continue from step 2 with it.

Never build pages for several projects in one go unless the user explicitly asks for every project; if they do, still say how many pages you're about to create first.

It prints a JSON summary to stdout and writes the HTML page. The JSON has, per memory: file, name, type, description, modified, age in days, size, whether MEMORY.md indexes it, and a body preview. It also flags:

- `orphan_index_lines`: index lines pointing at files that no longer exist
- `unindexed_files`: memory files the index doesn't mention (Claude may never find them)
- `possible_duplicates`: pairs with very similar names/descriptions
- `stale`: memories not modified in 90+ days (change with `--stale-days`)
- `index_budget`: MEMORY.md lines/bytes against the 200-line / 25KB limit
- `location_check`: whether the folder might be shared (see below)

#### Shared-folder guard

By default auto memory is private to the user's machine. It can be redirected, though, and then deleting a memory may delete it for other people or projects. `location_check.shared_risk` is true when:

- `autoMemoryDirectory` comes from the repo's `.claude/settings.json` (usually committed) or from org managed settings
- `CLAUDE_CODE_PROJECT_DIR_NAME` is set (several projects may share one folder)
- the folder sits outside the user's Claude config directory (`~/.claude` or `CLAUDE_CONFIG_DIR`)

When it's true, tell the user up front, before showing anything else: say the folder may be shared, list the reasons from `location_check.reasons`, and that removals could affect others. The HTML page shows the same warning as a banner. `remove_memories.py --apply` (and `--restore --apply`) refuses with exit code 2 on such a folder unless `--confirm-shared` is passed. Only add `--confirm-shared` after the user has explicitly said yes to removing from a possibly shared folder in this conversation; never add it on your own.

### 2. Show it to the user

Tell the user where the HTML page is (they can open it in a browser; it has filters by type, search, and checkboxes that build a removal list. The selection tray copies it either as a **Claude prompt** ("Use the memory-cleanup skill to remove these memories from <dir>: …") or as a **terminal command** for `remove_memories.py`, a dry run unless the user ticks `--apply`). Both paths go through `remove_memories.py`, so removals are always backed up. Add `--open` to the command if they want it opened automatically.

Then, in chat, give a short summary grouped by type: count per type, and a compact table of memories (file, type, one-line description, age). Don't dump full bodies unless asked.

### 3. Recommend, don't decide

Go through the memories and suggest candidates for removal, with a short reason for each. Good reasons:

- Derivable from the code or git history (architecture, file paths, a bug fix): auto memory isn't supposed to hold these anyway
- Already covered by a CLAUDE.md or `.claude/rules/` file (read them to check)
- A `project` memory about a deadline, sprint or decision that has clearly passed
- Duplicates or near-duplicates (suggest which one to keep, or offer to merge)
- Contradicts a newer memory or the user's current instructions
- Orphan index lines (always safe to clean)

Be conservative with `user` and `feedback` memories: those capture preferences and corrections the user gave on purpose. Flag them only if clearly obsolete or contradicted.

Ask the user which to remove. They might answer by file name, by number from your table, or by pasting the prompt the HTML page copied (it names the memory directory: pass it as `--dir`). Don't remove anything they haven't picked.

### 4. Remove (dry run, then apply)

Always dry-run first and show the user what will happen:

```bash
python3 ~/.claude/skills/memory-cleanup/scripts/remove_memories.py feedback_old.md project_q3.md
```

Once they confirm, apply:

```bash
python3 ~/.claude/skills/memory-cleanup/scripts/remove_memories.py --apply feedback_old.md project_q3.md
```

Pass `--dir` if the report used one. Add `--prune-orphans` to also drop index lines that point at missing files.

What `--apply` does:
- Copies each removed file and the current MEMORY.md into a timestamped backup folder outside the memory directory (`~/.claude/memory-backups/<project>/<timestamp>/`), so Claude doesn't keep finding them as memories
- Deletes the files from the memory directory
- Removes the MEMORY.md lines that reference them, leaving everything else untouched

Tell the user what was removed and where the backup is. To undo, run `remove_memories.py --restore <backup-folder>`.

### 5. Optional follow-ups

- If MEMORY.md is near or over its budget, offer to tighten it: one line per entry, move detail into topic files, merge stale entries. Edit by hand with the user's OK.
- If duplicates were found and the user wants to keep the information, offer to merge them into one file, then remove the other.
- Rerun the report to show the cleaned-up state.

## Notes

- Memory is per machine and per repo. Other repos have their own directories; `memory_report.py --list` shows them all.
- Subagents with persistent memory have separate directories; point `--dir` at one to review it.
- If the user just wants to look and not delete, stop after step 2 or 3.
