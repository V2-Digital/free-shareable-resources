# Claude Code Memory Cleanup Skill

A Claude Code skill that shows what Claude has saved in its auto memory and removes the memories you no longer want, with a backup of everything it deletes. Old project notes and finished decisions keep loading into every session; this makes them easy to review and safe to prune.

## What It Does

- Builds an HTML page of the current project's memories, with type, age, contents, filters and search
- Flags stale, duplicate and unindexed memories, broken `MEMORY.md` lines, and an index near its 200-line / 25KB load limit
- Suggests removals in chat, then deletes only what you pick: dry run first, backup before anything is deleted

## Requirements

Claude Code CLI, Python 3 (standard library only) and a browser.

## Installation

```bash
mkdir -p ~/.claude/skills
cp -r memory-cleanup ~/.claude/skills/
```

Start a new Claude Code session, or run `/memory-cleanup` to check it loads.

## Usage

Ask "show me what's in your memory", or run `/memory-cleanup`. Tick memories on the page, then copy them either as a **Claude prompt** to paste back into Claude Code, or as a **terminal command** (a dry run unless you tick `--apply`). You can also just tell Claude which memories to remove.

## Backups and Undo

Removals copy each file and the current `MEMORY.md` to `~/.claude/memory-backups/<project>/<timestamp>/` before deleting. To undo:

```bash
python3 ~/.claude/skills/memory-cleanup/scripts/remove_memories.py --restore <backup-folder> --apply
```

Deleting memory files by hand leaves no backup.

## Shared Memory Folders

Auto memory is normally private to your machine, but it can be redirected. The skill treats a folder as possibly shared when `autoMemoryDirectory` comes from the repo's `.claude/settings.json` or managed settings, when `CLAUDE_CODE_PROJECT_DIR_NAME` is set, or when the folder is outside your Claude config directory (`~/.claude` by default). It then warns you up front, and removal refuses to run until you explicitly confirm (`--confirm-shared`).

## Limitations

- Claude Code auto memory only. Claude.ai chat and Claude Cowork memory are stored separately and are out of reach.
- One project per run; memory is per machine and per project.
- The HTML page can't delete anything itself: it copies a prompt or command for you to run.

## Further Reading

- [Claude Code memory documentation](https://code.claude.com/docs/en/memory)
- [Claude Code skills documentation](https://code.claude.com/docs/en/skills)
