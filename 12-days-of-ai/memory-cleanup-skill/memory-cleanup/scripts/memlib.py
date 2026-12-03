"""Shared helpers: locate the Claude Code auto memory directory and parse it."""

from __future__ import annotations

import json
import os
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

INDEX = "MEMORY.md"
LINE_LIMIT = 200
BYTE_LIMIT = 25 * 1024


def config_dir() -> Path:
    env = os.environ.get("CLAUDE_CONFIG_DIR")
    return Path(env).expanduser() if env else Path.home() / ".claude"


def encode_project(path: str) -> str:
    # Claude Code names project folders by replacing non-alphanumerics with '-'
    return re.sub(r"[^A-Za-z0-9]", "-", path)


def _read_json(p: Path) -> dict:
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _git(args, cwd):
    try:
        out = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=5)
        return out.stdout.strip() if out.returncode == 0 else None
    except Exception:
        return None


def project_root(cwd: Path) -> Path:
    """Git repo root, shared by all worktrees; falls back to cwd."""
    common = _git(["rev-parse", "--path-format=absolute", "--git-common-dir"], cwd)
    if common:
        p = Path(common)
        if p.name == ".git":
            return p.parent
    top = _git(["rev-parse", "--show-toplevel"], cwd)
    return Path(top) if top else cwd


MANAGED_SETTINGS = [
    Path("/Library/Application Support/ClaudeCode/managed-settings.json"),
    Path("/etc/claude-code/managed-settings.json"),
    Path("C:/Program Files/ClaudeCode/managed-settings.json"),
]


def _inside(p: Path, parent: Path) -> bool:
    try:
        p.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def location_check(mem_dir: Path, how: str) -> dict:
    """Flag memory folders that might be shared with other people or projects."""
    reasons = []
    if "project settings" in how:
        reasons.append("autoMemoryDirectory comes from the repo's .claude/settings.json, "
                       "which is usually committed and shared with the team")
    if "managed settings" in how:
        reasons.append("autoMemoryDirectory is set by your organization's managed settings")
    if how == "CLAUDE_CODE_PROJECT_DIR_NAME":
        reasons.append("CLAUDE_CODE_PROJECT_DIR_NAME is set, so several projects may share this folder")
    if not _inside(mem_dir, config_dir()):
        reasons.append(f"the folder is outside your Claude config directory ({config_dir()}), "
                       "so it may be a shared or synced location")
    return {"shared_risk": bool(reasons), "reasons": reasons}


def find_memory_dir(cwd: Path, override: str | None = None) -> tuple[Path | None, str]:
    if override:
        return Path(override).expanduser().resolve(), "--dir"

    root = project_root(cwd)
    # autoMemoryDirectory: later scopes win (managed > local > project > user)
    candidates = [
        (config_dir() / "settings.json", "user settings"),
        (root / ".claude" / "settings.json", "project settings"),
        (root / ".claude" / "settings.local.json", "local settings"),
    ] + [(m, "managed settings") for m in MANAGED_SETTINGS]
    chosen = None
    for f, label in candidates:
        v = _read_json(f).get("autoMemoryDirectory")
        if v:
            chosen = (Path(v).expanduser(), f"autoMemoryDirectory ({label})")
    if chosen:
        return chosen

    projects = config_dir() / "projects"
    name = os.environ.get("CLAUDE_CODE_PROJECT_DIR_NAME")
    if name:
        return projects / name / "memory", "CLAUDE_CODE_PROJECT_DIR_NAME"

    for base in (root, cwd):
        d = projects / encode_project(str(base)) / "memory"
        if d.is_dir():
            return d, f"project path {base}"

    # long paths may be shortened; try a prefix match
    enc = encode_project(str(root))
    if projects.is_dir():
        for d in projects.iterdir():
            if (d / "memory").is_dir() and (enc.startswith(d.name[:60]) or d.name.startswith(enc[:60])):
                return d / "memory", f"prefix match {d.name}"
    return None, f"no memory directory found for {root}"


def list_memory_dirs() -> list[Path]:
    projects = config_dir() / "projects"
    if not projects.is_dir():
        return []
    return sorted(d / "memory" for d in projects.iterdir() if (d / "memory").is_dir())


def parse_frontmatter(text: str) -> tuple[dict, str]:
    if not text.startswith("---"):
        return {}, text
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?", text, re.S)
    if not m:
        return {}, text
    meta, nested = {}, {}
    parent = None  # top-level key with an empty value, e.g. "metadata:"
    for line in m.group(1).splitlines():
        if not line.strip() or ":" not in line:
            continue
        if not line.startswith((" ", "\t", "-")):
            k, v = line.split(":", 1)
            k, v = k.strip(), v.strip().strip("'\"")
            meta[k] = v
            parent = k if not v else None
        elif parent and not line.lstrip().startswith("-"):
            # one level of nesting, e.g. "metadata:\n  type: feedback"
            k, v = line.split(":", 1)
            nested.setdefault(k.strip(), v.strip().strip("'\""))
    # top-level keys win; nested ones fill the gaps (type, modified, ...)
    for k, v in nested.items():
        if not meta.get(k):
            meta[k] = v
    return meta, text[m.end():]


def index_lines(mem_dir: Path) -> list[str]:
    p = mem_dir / INDEX
    return p.read_text(encoding="utf-8").splitlines() if p.exists() else []


def refs_in_line(line: str) -> set[str]:
    """File names (relative to memory dir) referenced on an index line."""
    found = set()
    for m in re.finditer(r"\(([^)\s]+\.md)\)|`([^`\s]+\.md)`|(?<![\w/.-])([\w./-]+\.md)\b", line):
        ref = next(g for g in m.groups() if g)
        ref = ref.lstrip("./")
        if ref != INDEX:
            found.add(ref)
    return found


def parse_dt(s: str | None):
    if not s:
        return None
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        return None
