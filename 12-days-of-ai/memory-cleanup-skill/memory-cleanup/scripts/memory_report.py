#!/usr/bin/env python3
"""Summarize Claude Code auto memory as JSON, and optionally an HTML page.

Usage:
  memory_report.py [--dir PATH] [--html OUT.html] [--open] [--stale-days N]
  memory_report.py --list
"""

from __future__ import annotations

import argparse
import html
import json
import sys
import webbrowser
from datetime import datetime, timezone
from difflib import SequenceMatcher
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import memlib as ml  # noqa: E402


def build(mem_dir: Path, stale_days: int) -> dict:
    now = datetime.now(timezone.utc)
    lines = ml.index_lines(mem_dir)
    index_path = mem_dir / ml.INDEX
    referenced: dict[str, list[int]] = {}
    for i, line in enumerate(lines, 1):
        for ref in ml.refs_in_line(line):
            referenced.setdefault(ref, []).append(i)

    memories = []
    for f in sorted(mem_dir.rglob("*.md")):
        rel = f.relative_to(mem_dir).as_posix()
        if rel == ml.INDEX:
            continue
        text = f.read_text(encoding="utf-8", errors="replace")
        meta, body = ml.parse_frontmatter(text)
        mod = ml.parse_dt(meta.get("modified")) or datetime.fromtimestamp(f.stat().st_mtime, timezone.utc)
        age = (now - mod).days
        memories.append({
            "file": rel,
            "name": meta.get("name") or f.stem,
            "type": (meta.get("type") or "unknown").lower(),
            "description": meta.get("description", ""),
            "modified": mod.isoformat(timespec="seconds"),
            "age_days": age,
            "bytes": len(text.encode()),
            "indexed": rel in referenced,
            "index_lines": referenced.get(rel, []),
            "stale": age >= stale_days,
            "body": body.strip(),
        })

    present = {m["file"] for m in memories}
    orphans = [{"line": n, "text": lines[n - 1], "missing": ref}
               for ref, ns in referenced.items() if ref not in present for n in ns]

    dups = []
    for i, a in enumerate(memories):
        for b in memories[i + 1:]:
            sa = f"{a['name']} {a['description']}".lower()
            sb = f"{b['name']} {b['description']}".lower()
            r = SequenceMatcher(None, sa, sb).ratio()
            if r >= 0.75:
                dups.append({"a": a["file"], "b": b["file"], "similarity": round(r, 2)})

    idx_bytes = index_path.stat().st_size if index_path.exists() else 0
    counts: dict[str, int] = {}
    for m in memories:
        counts[m["type"]] = counts.get(m["type"], 0) + 1

    return {
        "memory_dir": str(mem_dir),
        "generated": now.isoformat(timespec="seconds"),
        "counts_by_type": counts,
        "total": len(memories),
        "index_budget": {
            "exists": index_path.exists(),
            "lines": len(lines), "line_limit": ml.LINE_LIMIT,
            "bytes": idx_bytes, "byte_limit": ml.BYTE_LIMIT,
            "over_limit": len(lines) > ml.LINE_LIMIT or idx_bytes > ml.BYTE_LIMIT,
            "near_limit": len(lines) > ml.LINE_LIMIT * 0.85 or idx_bytes > ml.BYTE_LIMIT * 0.85,
        },
        "memories": memories,
        "orphan_index_lines": orphans,
        "unindexed_files": [m["file"] for m in memories if not m["indexed"]],
        "possible_duplicates": dups,
        "stale": [m["file"] for m in memories if m["stale"]],
        "stale_days": stale_days,
        "index_text": "\n".join(lines),
    }


def render_html(r: dict) -> str:
    data = json.dumps(r).replace("</", "<\\/")
    title = html.escape(r["memory_dir"])
    return TEMPLATE.replace("__DATA__", data).replace("__TITLE__", title)


TEMPLATE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Claude Code memory</title>
<style>
:root{--bg:#faf9f6;--card:#fff;--ink:#1f1e1b;--mute:#6b6862;--line:#e4e1da;--accent:#c2603e;
--user:#3b6fb6;--feedback:#b8742a;--project:#3f8a5c;--reference:#7a55b0;--unknown:#777;--warn:#b33a3a}
@media (prefers-color-scheme:dark){:root{--bg:#1a1917;--card:#24231f;--ink:#ecebe6;--mute:#a19e96;--line:#3a3833;
--accent:#e08a66;--user:#7ea6e0;--feedback:#e0a35e;--project:#74c095;--reference:#b393e0;--unknown:#aaa;--warn:#e07070}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);
font:15px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",system-ui,sans-serif}
.wrap{max-width:1000px;margin:0 auto;padding:28px 18px 120px}
h1{font-size:22px;margin:0 0 4px}.sub{color:var(--mute);font-size:13px;word-break:break-all}
.stats{display:flex;flex-wrap:wrap;gap:10px;margin:20px 0}
.stat{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 14px;min-width:110px}
.stat b{display:block;font-size:20px}.stat span{color:var(--mute);font-size:12px}
.bar{height:6px;background:var(--line);border-radius:3px;margin-top:6px;overflow:hidden}.bar i{display:block;height:100%;background:var(--accent)}
.bar i.over{background:var(--warn)}
.alerts{margin:0 0 18px}.alert{border-left:3px solid var(--warn);background:var(--card);padding:8px 12px;margin:6px 0;border-radius:0 8px 8px 0;font-size:14px}
.controls{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:14px}
input[type=search]{flex:1;min-width:180px;padding:8px 10px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--ink);font:inherit}
.chip{border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:999px;padding:5px 12px;cursor:pointer;font:inherit;font-size:13px}
.chip.on{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px;margin:10px 0;display:flex;gap:12px}
.card.sel{border-color:var(--warn);box-shadow:0 0 0 1px var(--warn)}
.card input{margin-top:4px;width:18px;height:18px;accent-color:var(--warn)}
.main{flex:1;min-width:0}.top{display:flex;flex-wrap:wrap;gap:8px;align-items:baseline}
.name{font-weight:600}.file{color:var(--mute);font:12px ui-monospace,Menlo,monospace}
.badge{font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:.04em;padding:2px 8px;border-radius:999px;color:#fff}
.flag{font-size:11px;padding:1px 7px;border-radius:999px;border:1px solid var(--warn);color:var(--warn)}
.desc{margin:4px 0;color:var(--mute)}
details summary{cursor:pointer;font-size:13px;color:var(--accent)}
pre{white-space:pre-wrap;word-break:break-word;background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:10px;font:12.5px/1.45 ui-monospace,Menlo,monospace;max-height:340px;overflow:auto}
.tray{position:fixed;left:0;right:0;bottom:0;background:var(--card);border-top:1px solid var(--line);padding:12px 18px;display:none}
.tray.show{display:block}.tray .in{max-width:1000px;margin:0 auto;display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.tray code{flex:1;min-width:200px;font:12.5px ui-monospace,Menlo,monospace;background:var(--bg);border:1px solid var(--line);border-radius:6px;padding:7px 9px;word-break:break-all}
button.go{background:var(--warn);color:#fff;border:0;border-radius:8px;padding:8px 14px;font:inherit;cursor:pointer}
.seg{display:inline-flex;gap:4px}.applyw{font-size:13px;display:inline-flex;gap:5px;align-items:center;cursor:pointer}
.applyw[hidden]{display:none}.applyw input{accent-color:var(--warn)}.hint{max-width:1000px;margin:6px auto 0;font-size:12px;color:var(--mute)}
.hint.danger{color:var(--warn)}
h2{font-size:16px;margin:28px 0 8px}
</style></head><body><div class="wrap">
<h1>Claude Code memory</h1><div class="sub">__TITLE__</div>
<div id="shared"></div><div class="stats" id="stats"></div><div class="alerts" id="alerts"></div>
<div class="controls"><input type="search" id="q" placeholder="Search names, descriptions, contents"><span id="chips"></span>
<button class="chip" id="flagged">Flagged only</button></div>
<div id="list"></div>
<h2>MEMORY.md index</h2><pre id="index"></pre>
</div>
<div class="tray" id="tray"><div class="in"><span id="count"></span>
<span class="seg" id="modes"><button class="chip" data-m="claude">Claude prompt</button><button class="chip" data-m="term">Terminal command</button></span>
<label class="applyw" id="applyw" hidden><input type="checkbox" id="apply">--apply (delete)</label>
<code id="cmd"></code><button class="go" id="copy">Copy</button></div><div class="hint" id="hint"></div></div>
<script>
const R=__DATA__;const $=s=>document.querySelector(s);
const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const dupSet=new Set(R.possible_duplicates.flatMap(d=>[d.a,d.b]));
const sel=new Set();let type="all",flaggedOnly=false;
const flags=m=>[m.stale&&`stale · ${m.age_days}d`,!m.indexed&&"not in index",dupSet.has(m.file)&&"possible duplicate"].filter(Boolean);
const ib=R.index_budget;const lc=R.location_check||{};
if(lc.shared_risk)$("#shared").innerHTML=`<div class="alert" style="margin-top:14px"><b>This memory folder may be shared.</b> Removing a memory here could remove it for other people or projects too.<br>${lc.reasons.map(esc).join("<br>")}</div>`;
$("#stats").innerHTML=`<div class="stat"><b>${R.total}</b><span>memories</span></div>`+
Object.entries(R.counts_by_type).map(([t,n])=>`<div class="stat"><b style="color:var(--${t in{user:1,feedback:1,project:1,reference:1}?t:"unknown"})">${n}</b><span>${esc(t)}</span></div>`).join("")+
`<div class="stat"><b>${ib.lines}/${ib.line_limit}</b><span>index lines</span><div class="bar"><i class="${ib.over_limit?"over":""}" style="width:${Math.min(100,ib.lines/ib.line_limit*100)}%"></i></div></div>`+
`<div class="stat"><b>${(ib.bytes/1024).toFixed(1)}/${ib.byte_limit/1024}KB</b><span>index size</span><div class="bar"><i class="${ib.over_limit?"over":""}" style="width:${Math.min(100,ib.bytes/ib.byte_limit*100)}%"></i></div></div>`;
const al=[];
if(!ib.exists)al.push("No MEMORY.md index found.");
if(ib.over_limit)al.push("MEMORY.md is over its load limit; anything past it is dropped at session start.");
else if(ib.near_limit)al.push("MEMORY.md is close to its load limit.");
R.orphan_index_lines.forEach(o=>al.push(`Index line ${o.line} points at a missing file: <code>${esc(o.missing)}</code>`));
R.possible_duplicates.forEach(d=>al.push(`Possible duplicates (${Math.round(d.similarity*100)}%): <code>${esc(d.a)}</code> and <code>${esc(d.b)}</code>`));
$("#alerts").innerHTML=al.map(a=>`<div class="alert">${a}</div>`).join("");
const types=["all",...Object.keys(R.counts_by_type)];
$("#chips").innerHTML=types.map(t=>`<button class="chip ${t==="all"?"on":""}" data-t="${esc(t)}">${esc(t)}</button>`).join(" ");
$("#chips").onclick=e=>{const t=e.target.dataset.t;if(!t)return;type=t;document.querySelectorAll("#chips .chip").forEach(c=>c.classList.toggle("on",c.dataset.t===t));draw()};
$("#flagged").onclick=e=>{flaggedOnly=!flaggedOnly;e.target.classList.toggle("on",flaggedOnly);draw()};
$("#q").oninput=draw;
function draw(){const q=$("#q").value.toLowerCase();
const ms=R.memories.filter(m=>(type==="all"||m.type===type)&&(!flaggedOnly||flags(m).length)&&(!q||(m.name+m.description+m.body+m.file).toLowerCase().includes(q)));
$("#list").innerHTML=ms.length?ms.map(m=>{const c=m.type in{user:1,feedback:1,project:1,reference:1}?m.type:"unknown";
return `<label class="card ${sel.has(m.file)?"sel":""}"><input type="checkbox" data-f="${esc(m.file)}" ${sel.has(m.file)?"checked":""}>
<div class="main"><div class="top"><span class="badge" style="background:var(--${c})">${esc(m.type)}</span><span class="name">${esc(m.name)}</span><span class="file">${esc(m.file)}</span>
${flags(m).map(f=>`<span class="flag">${esc(f)}</span>`).join("")}</div>
<div class="desc">${esc(m.description||"(no description)")}</div>
<div class="file">modified ${esc(m.modified.slice(0,10))} · ${m.bytes} bytes${m.indexed?` · index line ${m.index_lines.join(", ")}`:""}</div>
<details><summary>Show contents</summary><pre>${esc(m.body||"(empty)")}</pre></details></div></label>`}).join(""):"<p class='sub'>No memories match.</p>";}
$("#list").onchange=e=>{const f=e.target.dataset.f;if(!f)return;e.target.checked?sel.add(f):sel.delete(f);e.target.closest(".card").classList.toggle("sel",e.target.checked);tray()};
let mode="claude";try{mode=localStorage.getItem("memory-cleanup-mode")==="term"?"term":"claude"}catch{}
const sq=s=>"'"+String(s).replace(/'/g,"'\\''")+"'";
const copyLabel=()=>mode==="claude"?"Copy for Claude":"Copy command";
function tray(){$("#tray").classList.toggle("show",sel.size>0);$("#count").textContent=`${sel.size} selected`;
const files=[...sel],apply=$("#apply").checked,h=$("#hint");
document.querySelectorAll("#modes .chip").forEach(c=>c.classList.toggle("on",c.dataset.m===mode));
$("#applyw").hidden=mode!=="term";$("#copy").textContent=copyLabel();
if(mode==="claude"){
$("#cmd").textContent=`Use the memory-cleanup skill to remove these memories from ${R.memory_dir}: ${files.join(", ")}`;
h.textContent="Paste into Claude Code. Claude runs a dry run first and asks before deleting; removed files are backed up.";h.className="hint";
}else{
$("#cmd").textContent=["python3",sq(R.remove_script),"--dir",sq(R.memory_dir),...(apply?["--apply"]:[]),...files.map(sq)].join(" ");
h.textContent=apply?"Deletes these files when run. A backup goes to ~/.claude/memory-backups/ first; undo with --restore.":"Dry run: shows what would be removed and changes nothing. Tick --apply to delete.";
if(apply&&lc.shared_risk)h.textContent+=" This folder may be shared, so the script will refuse unless you add --confirm-shared.";
h.className=apply?"hint danger":"hint";}}
$("#modes").onclick=e=>{const m=e.target.dataset.m;if(!m)return;mode=m;try{localStorage.setItem("memory-cleanup-mode",m)}catch{}tray()};
$("#apply").onchange=tray;
$("#copy").onclick=async()=>{try{await navigator.clipboard.writeText($("#cmd").textContent);$("#copy").textContent="Copied";setTimeout(()=>$("#copy").textContent=copyLabel(),1500)}catch{const r=document.createRange();r.selectNodeContents($("#cmd"));getSelection().removeAllRanges();getSelection().addRange(r)}};
$("#index").textContent=R.index_text||"(empty)";draw();
</script></body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir")
    ap.add_argument("--html")
    ap.add_argument("--open", action="store_true")
    ap.add_argument("--stale-days", type=int, default=90)
    ap.add_argument("--list", action="store_true", help="list every project memory dir")
    ap.add_argument("--full", action="store_true", help="include full bodies in JSON (default: 300-char preview)")
    a = ap.parse_args()

    if a.list:
        for d in ml.list_memory_dirs():
            n = sum(1 for f in d.rglob("*.md") if f.name != ml.INDEX)
            print(f"{n:4d}  {d}")
        return

    mem_dir, how = ml.find_memory_dir(Path.cwd(), a.dir)
    if not mem_dir or not mem_dir.is_dir():
        print(json.dumps({"error": how if not mem_dir else f"{mem_dir} does not exist ({how})",
                          "available": [str(d) for d in ml.list_memory_dirs()]}, indent=2))
        sys.exit(1)

    r = build(mem_dir, a.stale_days)
    r["resolved_via"] = how
    r["location_check"] = ml.location_check(mem_dir, how)
    r["remove_script"] = str(Path(__file__).resolve().parent / "remove_memories.py")
    if a.html:
        out = Path(a.html).expanduser().resolve()
        out.write_text(render_html(r), encoding="utf-8")
        r["html"] = str(out)
        if a.open:
            webbrowser.open(out.as_uri())
    if not a.full:
        for m in r["memories"]:
            if len(m["body"]) > 300:
                m["body"] = m["body"][:300] + "…"
    r.pop("index_text", None)
    print(json.dumps(r, indent=2))


if __name__ == "__main__":
    main()
