# Claude Code Memory Cleanup Skill

A Claude Code skill that shows you what Claude has saved in its auto memory and removes the memories you no longer want, with a backup of everything it deletes.

Auto memory builds up quietly. Old project notes, finished decisions and one-off workarounds keep loading into every session, and Claude keeps acting on them. This skill makes the memory easy to review and safe to prune.

## What It Does

When you ask Claude to show or clean up its memory, the skill:

1. Finds the memory folder for the current project the same way Claude Code does, and asks which project to review if the current one has no memories.
2. Builds an HTML page you can open in a browser: every memory with its type, age, description and full contents, plus filters by type and a search box.
3. Flags memories worth a second look:
   - stale: not changed in 90 days or more
   - possible duplicates: very similar names or descriptions
   - not in the index: memory files `MEMORY.md` doesn't mention, so Claude may never find them
   - broken index lines: lines in `MEMORY.md` that point at files that no longer exist
   - index budget: `MEMORY.md` length against the 200-line / 25KB limit Claude Code loads each session
4. Summarises the memories in chat and suggests which to remove, with a reason for each. It is conservative with `user` and `feedback` memories, since those record preferences you gave on purpose.
5. Removes only the memories you pick, with a dry run first and a backup before anything is deleted.

## Requirements

- Claude Code CLI
- Python 3 (standard library only, no packages to install)
- A browser to open the HTML page

## Installation

Copy the `memory-cleanup` folder into your Claude Code skills directory.

For all projects:

```bash
mkdir -p ~/.claude/skills
cp -r memory-cleanup ~/.claude/skills/
```

For a single project:

```bash
mkdir -p .claude/skills
cp -r memory-cleanup .claude/skills/
```

If you install it per project, change the `~/.claude/skills/memory-cleanup/scripts/` paths in `SKILL.md` to `.claude/skills/memory-cleanup/scripts/`.

Start a new Claude Code session, or run `/memory-cleanup` to check it loads.

## Usage

Ask in plain words, or run the skill directly:

```text
Show me what's in your memory.
Clean up your memories for this project.
/memory-cleanup
```

Claude builds the page, tells you where it is and summarises it in chat. To have it open the page for you, ask it to open the report in your browser.

To pick memories to remove, tick them on the page. A bar at the bottom offers two ways to act on the selection:

| Mode | What it copies | What happens next |
|---|---|---|
| Claude prompt | `Use the memory-cleanup skill to remove these memories from <folder>: a.md, b.md` | Paste it into Claude Code. Claude runs a dry run and asks before deleting. |
| Terminal command | A `remove_memories.py` command with full paths | Run it yourself. It is a dry run unless you tick `--apply`. |

You can also just tell Claude which memories to remove, by file name or by number from its table.

## Backups and Undo

Every removal goes through `scripts/remove_memories.py`, so every removal is backed up. With `--apply` it:

1. Copies each removed file and the current `MEMORY.md` to `~/.claude/memory-backups/<project>/<timestamp>/`, outside the memory folder so Claude doesn't load the copies as memories.
2. Deletes the files.
3. Removes the `MEMORY.md` lines that point at them and leaves every other line as it was.

To undo a removal:

```bash
python3 ~/.claude/skills/memory-cleanup/scripts/remove_memories.py --restore <backup-folder> --apply
```

Backups are only made when memories are deleted through the skill. Deleting memory files by hand, in Finder or with `rm`, leaves no backup. Old backups are never cleaned up automatically.

### Shared Memory Folders

Auto memory is normally private to your machine, but it can be redirected to a folder other people or projects use. The skill treats the folder as possibly shared when:

- `autoMemoryDirectory` is set in the repo's `.claude/settings.json` or in managed settings
- `CLAUDE_CODE_PROJECT_DIR_NAME` is set
- the folder is outside your Claude config directory (`~/.claude`, or `CLAUDE_CONFIG_DIR`)

In that case the page shows a warning, Claude tells you before anything else, and `remove_memories.py --apply` refuses to run without an extra `--confirm-shared` flag. Claude adds that flag only after you say yes.

## Limitations

- It manages Claude Code's auto memory only: the files under `~/.claude/projects/<project>/memory/`. Claude.ai chat and Claude Cowork keep their memory separately, and this skill can't see or change it.
- Memory is per machine and per project. Each run reviews one project. Ask Claude to list all memory folders to see the others.
- The HTML page can't delete anything itself. It's a static file, so it copies a prompt or a command for you to run.
- `CLAUDE.md` files are out of scope. They are your instructions, not Claude's memory.
- Frontmatter is read with a small built-in parser, not a YAML library. It handles top-level keys and keys nested one level deep (such as `metadata: type:`), which covers the files Claude Code writes.

## Further Reading

- [Claude Code memory documentation](https://code.claude.com/docs/en/memory)
- [Claude Code skills documentation](https://code.claude.com/docs/en/skills)
