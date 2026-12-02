#!/usr/bin/env python3
"""Remove auto memory files and their MEMORY.md index lines, with a backup.

Dry run by default. Usage:
  remove_memories.py [--dir PATH] [--prune-orphans] [--apply] FILE [FILE ...]
  remove_memories.py --restore BACKUP_DIR [--dir PATH] [--apply]
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import memlib as ml  # noqa: E402


def resolve(mem_dir: Path, name: str) -> str | None:
    """Accept 'x.md', 'x', a full path, or a name inside a subfolder."""
    p = Path(name).expanduser()
    if p.is_absolute():
        try:
            return p.resolve().relative_to(mem_dir.resolve()).as_posix()
        except ValueError:
            return None
    if not name.endswith(".md"):
        name += ".md"
    if (mem_dir / name).is_file():
        return Path(name).as_posix()
    hits = [f.relative_to(mem_dir).as_posix() for f in mem_dir.rglob(Path(name).name)]
    return hits[0] if len(hits) == 1 else None


def backup_root(mem_dir: Path) -> Path:
    project = mem_dir.parent.name if mem_dir.name == "memory" else mem_dir.name
    return ml.config_dir() / "memory-backups" / project


def do_restore(mem_dir: Path, src: Path, apply: bool) -> dict:
    files = [f for f in src.rglob("*.md") if f.name != ml.INDEX]
    result = {"restore_from": str(src), "files": [f.relative_to(src).as_posix() for f in files],
              "index_restored": (src / ml.INDEX).exists(), "applied": apply}
    if apply:
        idx = mem_dir / ml.INDEX
        if (src / ml.INDEX).exists():
            if idx.exists():
                shutil.copy2(idx, src / f"{ml.INDEX}.before-restore")
            shutil.copy2(src / ml.INDEX, idx)
        for f in files:
            dest = mem_dir / f.relative_to(src)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dest)
    else:
        result["note"] = "Dry run. Re-run with --apply to restore."
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*")
    ap.add_argument("--dir")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--prune-orphans", action="store_true")
    ap.add_argument("--restore")
    ap.add_argument("--confirm-shared", action="store_true",
                    help="allow --apply on a folder that may be shared (only after the user says yes)")
    a = ap.parse_args()

    mem_dir, how = ml.find_memory_dir(Path.cwd(), a.dir)
    if not mem_dir or not mem_dir.is_dir():
        print(json.dumps({"error": how}, indent=2))
        sys.exit(1)

    check = ml.location_check(mem_dir, how)
    if check["shared_risk"] and a.apply and not a.confirm_shared:
        print(json.dumps({"refused": True, "memory_dir": str(mem_dir), "location_check": check,
                          "note": "This folder may be shared. Nothing changed. Ask the user to confirm, "
                                  "then re-run with --apply --confirm-shared."}, indent=2))
        sys.exit(2)

    if a.restore:
        print(json.dumps(do_restore(mem_dir, Path(a.restore).expanduser(), a.apply), indent=2))
        return

    if not a.files and not a.prune_orphans:
        ap.error("name at least one memory file, or pass --prune-orphans")

    targets, unknown = [], []
    for n in a.files:
        r = resolve(mem_dir, n)
        if r and r != ml.INDEX:
            targets.append(r)
        else:
            unknown.append(n)
    targets = sorted(set(targets))
    drop = set(targets)

    lines = ml.index_lines(mem_dir)
    present = {f.relative_to(mem_dir).as_posix() for f in mem_dir.rglob("*.md")}
    removed_lines, kept, mixed = [], [], []
    for i, line in enumerate(lines, 1):
        refs = ml.refs_in_line(line)
        gone = {r for r in refs if r in drop or (a.prune_orphans and r not in present)}
        if refs and gone == refs:
            removed_lines.append({"line": i, "text": line})
        else:
            if refs & drop:
                # line also points at memories being kept; leave it for a manual edit
                mixed.append({"line": i, "text": line})
            kept.append(line)

    result = {
        "memory_dir": str(mem_dir),
        "location_check": check,
        "applied": a.apply,
        "remove_files": targets,
        "not_found": unknown,
        "index_lines_removed": removed_lines,
        "index_lines_needing_manual_edit": mixed,
        "index_lines_after": len(kept),
    }

    if a.apply and (targets or removed_lines):
        dest = backup_root(mem_dir) / datetime.now().strftime("%Y%m%d-%H%M%S")
        dest.mkdir(parents=True, exist_ok=True)
        idx = mem_dir / ml.INDEX
        if idx.exists():
            shutil.copy2(idx, dest / ml.INDEX)
        for t in targets:
            src = mem_dir / t
            (dest / t).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest / t)
            src.unlink()
        if idx.exists() and removed_lines:
            trailing = "\n" if idx.read_text(encoding="utf-8").endswith("\n") else ""
            idx.write_text("\n".join(kept) + trailing, encoding="utf-8")
        result["backup"] = str(dest)
        result["restore_command"] = f"remove_memories.py --restore '{dest}' --apply"
    elif not a.apply:
        result["note"] = "Dry run. Nothing changed. Re-run with --apply to remove."

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
