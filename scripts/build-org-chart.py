#!/usr/bin/env python3
"""Generate an offline, searchable org chart and its README screenshots."""
import importlib.util
import json
from pathlib import Path
import re
import sys

from site_config import BLOB, MARKETPLACE, NAME, REPO, REPO_URL
from site_config import THEME_CSS, THEME_SCRIPT, find_chromium, screenshot

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "org-chart.html"
INDEX = ROOT / "docs" / "index.html"
SHOT_LIGHT = ROOT / "docs" / "assets" / "org-chart-light.png"
SHOT_DARK = ROOT / "docs" / "assets" / "org-chart-dark.png"
SHOT_W, SHOT_H = 1180, 1520

source = (ROOT / "scripts" / "build-readme.py").read_text(encoding="utf-8")
META = eval(re.search(r"^META = (\{.*?^\})", source, re.S | re.M).group(1))
REVIEWER = eval(re.search(r"^REVIEWER = (\{.*?\})", source, re.M).group(1))
GLYPHS = {
    "executive": "M4 20h16M6 20V9l6-4 6 4v11M10 20v-5h4v5",
    "technology": "M9 8l-4 4 4 4M15 8l4 4-4 4",
    "it-operations": "M3.5 5h17v10.5h-17zM9.5 20h5M12 15.5V20",
    "security": "M12 3.2l7 2.8v5.4c0 4.3-2.9 7.4-7 8.8-4.1-1.4-7-4.5-7-8.8V6z",
    "product": "M12 3.2l7.6 4.3v8.9L12 20.8l-7.6-4.4V7.5zM4.4 7.5l7.6 4.4 7.6-4.4M12 11.9v8.9",
    "marketing": "M4 10v4h3l7 4V6l-7 4H4zM17.5 9.2a4 4 0 0 1 0 5.6",
    "demand-generation": "M4 4.5h16l-6.2 7.2V19l-3.6 1.8v-9.1z",
    "revenue": "M4 17.5l5.2-5.2 3.4 3.4L20 8.2M14.8 8.2H20v5.2",
    "finance": "M12 4a8 8 0 1 0 0 16 8 8 0 0 0 0-16M12 7v10M15 9H10v3h4v3H9",
    "operations": "M4 12a8 8 0 0 1 14-5M20 12a8 8 0 0 1-14 5M18 3v4h-4M6 21v-4h4",
    "pmo": "M4 7h9M7.5 12h11M4 17h7",
    "customer-experience": "M4 5h16v10.5H9.5L4 20z",
    "data-analytics": "M4 20h16M7 20v-6M12 20V7M17 20v-9",
    "corporate-strategy": "M12 4a8 8 0 1 0 0 16 8 8 0 0 0 0-16M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8",
    "people": "M9 5a3 3 0 1 0 0 6 3 3 0 0 0 0-6M3 20a6 6 0 0 1 12 0M17 7a2 2 0 1 0 0 4 2 2 0 0 0 0-4M17 15a4 4 0 0 1 4 4",
    "legal-risk": "M12 4.5v14.5M8 19h8M4 7.5h16M4 7.5l-2.4 5h4.8zM20 7.5l-2.4 5h4.8z",
}


def catalog():
    spec = importlib.util.spec_from_file_location("check_sources", ROOT / "scripts" / "check-sources.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.load()


def collect():
    entries = catalog()
    counts = {}
    for _, entry in entries:
        for ref in entry.get("skills", []):
            counts[ref] = counts.get(ref, 0) + 1
    depts = []
    found = {path.parent.parent.name for path in (ROOT / "plugins").glob("*/.claude-plugin/plugin.json")}
    if found != set(META) or not found <= set(GLYPHS):
        raise ValueError("Department display metadata and glyphs must match the plugin tree")
    for slug in sorted(found, key=lambda name: META[name][0]):
        skills = []
        for path in sorted((ROOT / "plugins" / slug / "skills").glob("*/SKILL.md")):
            text = path.read_text(encoding="utf-8")
            front = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
            desc = re.search(r"^description:\s*(.*)$", front.group(1), re.M).group(1).strip()
            summary = re.split(r"\.\s+(?:Also )?[Uu]se (?:this|it)\b", desc)[0]
            summary = summary[:149].rstrip(" .,-") + ("..." if len(summary) > 149 else "")
            references = [
                {"title": ref.name, "content": ref.read_text(encoding="utf-8")}
                for ref in sorted((path.parent / "references").glob("*.md"))
            ]
            skills.append({
                "name": path.parent.name, "summary": summary, "trigger": desc,
                "content": text, "references": references,
                "url": f"{BLOB}/{path.relative_to(ROOT).as_posix()}",
                "sources": counts.get(f"{slug}:{path.parent.name}", 0),
            })
        _, title, role = META[slug]
        depts.append({
            "slug": slug, "title": title, "exec": role, "glyph": GLYPHS[slug],
            "reviewer": slug in REVIEWER, "skills": skills,
        })
    docs = {
        name: {"title": title, "content": (ROOT / "docs" / name).read_text(encoding="utf-8"),
               "url": f"{BLOB}/docs/{name}"}
        for name, title in [
            ("GETTING-STARTED.md", "Getting started"), ("USE-CASES.md", "Worked situations"),
            ("SOURCES.md", "Source catalog"),
        ]
    }
    return depts, docs, len({entry["id"] for _, entry in entries})


TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__NAME__ | Interactive org chart</title>
__THEME_SCRIPT__
<style>
__THEME_CSS__
* { box-sizing:border-box; }
body { margin:0; background:var(--cp-bg); color:var(--cp-text); font:15px/1.5 "Segoe UI",Aptos,Calibri,-apple-system,BlinkMacSystemFont,sans-serif; }
button,input { font:inherit; }
code,pre,.eyebrow,.role,.sname { font-family:Consolas,"Courier New",Courier,monospace; }
a { color:var(--cp-link); }
button { cursor:pointer; }
:focus-visible { outline:2px solid var(--cp-accent); outline-offset:3px; }
.wrap { max-width:1200px; margin:auto; padding:40px 24px 64px; }
.eyebrow { text-transform:uppercase; letter-spacing:.12em; color:var(--cp-text-muted); font-size:12px; }
.masthead { display:flex; align-items:start; justify-content:space-between; gap:16px; }
.masthead-actions { display:flex; flex-wrap:wrap; gap:8px; }
h1 { margin:8px 0; font-size:clamp(32px,5vw,48px); letter-spacing:-.04em; line-height:1.12; }
.lede { color:var(--cp-text-muted); max-width:72ch; margin:12px 0; }
.badge { display:inline-block; background:var(--cp-accent-soft); color:var(--cp-accent); border:1px solid var(--cp-accent); border-radius:0.625rem; padding:4px 8px; font-size:12px; }
.figures { display:flex; flex-wrap:wrap; gap:32px; margin:24px 0; }
.figure b { display:block; font-size:28px; font-variant-numeric:tabular-nums; }
.figure span { color:var(--cp-text-muted); font-size:12px; }
.use { padding:20px; background:var(--cp-bg-elevated); border:1px solid var(--cp-border); border-radius:16px; }
.use h2 { font-size:18px; margin:0 0 8px; }
.use p { margin:8px 0; color:var(--cp-text-muted); }
.install { display:flex; align-items:center; gap:8px; background:var(--cp-surface-soft); border:1px solid var(--cp-border); padding:10px 12px; border-radius:0.625rem; margin:12px 0; }
.install code { flex:1; min-width:0; overflow-x:auto; white-space:nowrap; font-size:12px; }
.links { display:flex; flex-wrap:wrap; gap:8px; margin-top:12px; }
.btn,.copy { background:var(--cp-surface); color:var(--cp-text); border:1px solid var(--cp-border-strong); border-radius:0.625rem; padding:8px 12px; }
.btn:hover,.copy:hover { border-color:var(--cp-accent); color:var(--cp-accent); }
.copy { font-size:12px; white-space:nowrap; }
.btn[aria-pressed="true"] { background:var(--cp-accent-soft); color:var(--cp-accent); border-color:var(--cp-accent); }
.controls { display:flex; flex-wrap:wrap; align-items:center; gap:8px; position:sticky; top:0; z-index:2; padding:12px 0; margin-top:20px; background:var(--cp-bg); border-bottom:1px solid var(--cp-border); }
#q { flex:1 1 260px; min-width:0; border:1px solid var(--cp-border-strong); border-radius:0.625rem; background:var(--cp-surface); color:var(--cp-text); padding:10px 12px; }
#q::placeholder { color:var(--cp-text-soft); }
#count { color:var(--cp-text-muted); font-size:12px; padding:4px 0; }
.top { display:flex; flex-direction:column; align-items:center; margin-top:24px; }
.ceo { background:var(--cp-accent); color:var(--cp-accent-fg); border-radius:0.625rem; padding:12px 28px; text-align:center; }
.ceo b,.ceo span { display:block; }
.ceo span { font-size:12px; }
.stem { height:24px; width:2px; background:var(--cp-border-strong); }
.rail { width:100%; padding:16px; border:1px dashed var(--cp-accent); background:var(--cp-accent-soft); border-radius:16px; }
.rail-label { text-align:center; font-size:12px; font-weight:600; color:var(--cp-accent); }
.rail-note { text-align:center; margin:8px auto 16px; max-width:80ch; color:var(--cp-text-muted); font-size:13px; }
.rail-cards { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:12px; }
.grid { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:12px; margin-top:20px; align-items:start; }
.dept { min-width:0; background:var(--cp-surface); border:1px solid var(--cp-border); border-radius:16px; overflow:hidden; }
.dept:hover,.dept.open { border-color:var(--cp-border-strong); }
.dept.rev { border-color:var(--cp-accent); }
.head { display:flex; flex-direction:column; align-items:start; gap:8px; width:100%; border:0; background:none; color:inherit; text-align:left; padding:16px; }
.tile { display:flex; align-items:center; justify-content:center; width:36px; height:36px; background:var(--cp-surface-soft); border:1px solid var(--cp-border); border-radius:0.625rem; color:var(--cp-accent); }
.head h2 { font-size:14px; margin:0; }
.role { font-size:11px; color:var(--cp-text-muted); }
.foot { font-size:12px; color:var(--cp-text-muted); }
.foot b { color:var(--cp-text); }
.revtag { color:var(--cp-accent); }
.body { display:none; border-top:1px solid var(--cp-border); }
.dept.open .body { display:block; }
.body .install { margin:10px; }
ul { list-style:none; padding:0; margin:0; }
li { border-top:1px solid var(--cp-border); }
.skill { display:block; width:100%; text-align:left; padding:12px 16px; border:0; background:none; color:inherit; }
.skill:hover { background:var(--cp-surface-soft); }
.sname { display:block; color:var(--cp-accent); font-size:12px; overflow-wrap:anywhere; }
.sdesc { display:block; font-size:13px; color:var(--cp-text-muted); margin-top:4px; }
.src { display:inline-block; font-size:11px; color:var(--cp-text-soft); margin-top:6px; }
[hidden],.hidden { display:none !important; }
.empty { padding:48px 16px; text-align:center; color:var(--cp-text-muted); }
footer { display:flex; flex-wrap:wrap; justify-content:space-between; gap:12px; margin-top:36px; padding-top:16px; border-top:1px solid var(--cp-border); font-size:12px; color:var(--cp-text-muted); }
dialog { width:min(900px,calc(100% - 32px)); max-height:90vh; padding:0; border:1px solid var(--cp-border-strong); border-radius:16px; background:var(--cp-surface); color:var(--cp-text); }
dialog::backdrop { background:var(--cp-overlay); }
.reader-head { position:sticky; top:0; background:var(--cp-surface); padding:16px 20px; border-bottom:1px solid var(--cp-border); display:flex; flex-wrap:wrap; align-items:center; gap:12px; }
.reader-head h2 { font-size:18px; margin:0; flex:1; overflow-wrap:anywhere; }
.reader-content { padding:20px; }
.reader-content pre { white-space:pre-wrap; overflow-wrap:anywhere; font-size:13px; line-height:1.7; margin:0; }
.reader-content h3 { border-top:1px solid var(--cp-border); padding-top:20px; margin-top:24px; }
.orbit-shell { display:grid; grid-template-columns:minmax(0,1fr) 260px; gap:0; margin:16px 0 24px; background:var(--cp-bg-elevated); border:1px solid var(--cp-border); border-radius:16px; overflow:hidden; }
.orbit-stage { min-width:0; position:relative; }
#orbit { display:block; width:100%; height:auto; overflow:visible; }
.orbit-ring { fill:none; stroke:var(--cp-border); stroke-width:1; }
.orbit-ring.dashed { stroke-dasharray:3 9; }
.orbit-spoke { stroke:var(--cp-border); stroke-width:1; opacity:.55; }
.orbit-spoke.selected { stroke:var(--cp-accent); opacity:.7; }
.orbit-connection { fill:none; stroke:var(--cp-accent); stroke-width:1; opacity:.2; }
.orbit-dept { cursor:pointer; }
.orbit-dept .node { fill:var(--cp-surface); stroke:var(--cp-border-strong); stroke-width:1.5; }
.orbit-dept.reviewer .node { stroke:var(--cp-accent); stroke-dasharray:3 3; }
.orbit-dept.selected .node,.orbit-dept:hover .node,.orbit-dept:focus .node { fill:var(--cp-accent-soft); stroke:var(--cp-accent); stroke-width:2.5; }
.orbit-dept text { fill:var(--cp-text); font:600 12px "Segoe UI",Aptos,Calibri,sans-serif; text-anchor:middle; pointer-events:none; }
.orbit-dept .glyph { stroke:var(--cp-text-muted); fill:none; stroke-width:1.5; stroke-linecap:round; stroke-linejoin:round; pointer-events:none; }
.orbit-dept.selected .glyph { stroke:var(--cp-accent); }
.orbit-skill { cursor:pointer; }
.orbit-skill .hit { fill:var(--cp-bg); fill-opacity:0; stroke:none; }
.orbit-skill .dot { fill:var(--cp-border-strong); stroke:var(--cp-bg-elevated); stroke-width:1; pointer-events:none; }
.orbit-skill.selected .dot { fill:var(--cp-accent); }
.orbit-skill:hover .dot,.orbit-skill:focus .dot { fill:var(--cp-accent); stroke:var(--cp-text); stroke-width:2; }
.orbit-dept.dim,.orbit-skill.dim { opacity:.18; }
.orbit-dept.filtered,.orbit-skill.filtered { opacity:.08; pointer-events:none; }
.orbit-dept:focus,.orbit-skill:focus,#orbit-ceo:focus { outline:none; }
.orbit-dept:focus .node,#orbit-ceo:focus .core { stroke:var(--cp-accent); stroke-width:4; }
.orbit-skill:focus .dot { r:7; }
#orbit-ceo { cursor:pointer; }
.ceo-halo { fill:var(--cp-accent-soft); stroke:var(--cp-accent); stroke-width:1; opacity:.6; }
.ceo-core { fill:var(--cp-surface); stroke:var(--cp-accent); stroke-width:2; }
.ceo-title { fill:var(--cp-text); text-anchor:middle; font:700 28px "Segoe UI",Aptos,Calibri,sans-serif; }
.ceo-subtitle { fill:var(--cp-text-muted); text-anchor:middle; font:11px Consolas,"Courier New",monospace; letter-spacing:2px; }
.orbit-caption { fill:var(--cp-text-soft); text-anchor:middle; font:11px Consolas,"Courier New",monospace; letter-spacing:2px; }
.orbit-sidebar { border-left:1px solid var(--cp-border); padding:24px 20px; min-width:0; }
.orbit-sidebar h2 { margin:12px 0 4px; font-size:22px; line-height:1.2; }
.orbit-sidebar p { color:var(--cp-text-muted); font-size:13px; }
.orbit-sidebar select { width:100%; background:var(--cp-surface); color:var(--cp-text); border:1px solid var(--cp-border-strong); border-radius:0.625rem; padding:8px; margin:12px 0; }
.orbit-sidebar .install { display:block; padding:10px; }
.orbit-sidebar .install code { display:block; font-size:11px; margin-bottom:8px; }
.orbit-legend { display:flex; gap:16px; flex-wrap:wrap; font-size:11px; color:var(--cp-text-muted); margin-top:20px; }
.legend-dot { display:inline-block; width:7px; height:7px; border-radius:50%; background:var(--cp-accent); margin-right:5px; }
.legend-dot.neutral { background:var(--cp-border-strong); }
#orbit-preview { padding:12px; background:var(--cp-surface); border:1px solid var(--cp-border); border-radius:0.625rem; margin:16px 0; min-height:92px; }
#orbit-preview b { display:block; font-size:13px; overflow-wrap:anywhere; }
#orbit-preview span { display:block; font-size:12px; color:var(--cp-text-muted); margin-top:4px; }
#orbit-skill-list { max-height:240px; overflow:auto; margin-top:16px; }
#orbit-skill-list button { display:block; width:100%; border:0; background:none; color:var(--cp-text-muted); text-align:left; padding:8px 0; font-size:12px; overflow-wrap:anywhere; }
#orbit-skill-list button:hover { color:var(--cp-accent); }
.explorer-title { font-size:20px; margin:28px 0 0; }
.use summary { cursor:pointer; font-weight:600; }
.use[open] summary { margin-bottom:16px; }
@media (max-width:900px) { .orbit-shell { grid-template-columns:1fr; } .orbit-sidebar { border-left:0; border-top:1px solid var(--cp-border); } #orbit-skill-list { max-height:160px; } }
@media (max-width:1000px) { .grid { grid-template-columns:repeat(3,minmax(0,1fr)); } }
@media (max-width:760px) { .grid { grid-template-columns:repeat(2,minmax(0,1fr)); } .rail-cards { grid-template-columns:1fr; } }
@media (max-width:480px) { .wrap { padding:24px 16px 40px; } .grid { grid-template-columns:1fr; } .figures { gap:20px; } .masthead { flex-wrap:wrap; } }
</style>
</head>
<body>
<main class="wrap">
  <header class="masthead">
    <div><div class="eyebrow">__REPO__</div><h1>Your expertise, in orbit.</h1><span class="badge">Private repository · Offline-ready</span></div>
    <div class="masthead-actions"><a class="btn" href="./headcount-os.html">Skill OS</a><a class="btn" href="./capability-atlas.html">Workflow studio</a><a class="btn" href="./department-map.html">Department map</a>
      <button class="btn" id="theme" aria-label="Switch color theme">Switch theme</button></div>
  </header>
  <p class="lede">One center of gravity. Sixteen departments. Every skill within reach.
    Select an orbit, follow a specialist, and open its instructions without leaving the page.</p>
  <div class="figures" id="figures"></div>
  <section class="controls" aria-label="Chart controls">
    <input id="q" type="search" aria-label="Search skills and departments" placeholder="Search skills — threat, pricing, backup..." autocomplete="off">
    <button class="btn" id="revonly" aria-pressed="false">Reviewers only</button>
    <button class="btn" id="motion" aria-pressed="false">Pause motion</button>
    <button class="btn" id="expand">Expand all</button>
    <button class="btn" id="reset">Reset</button>
    <span id="count" role="status" aria-live="polite"></span>
  </section>
  <section class="orbit-shell" aria-label="Orbital organization explorer">
    <div class="orbit-stage">
      <svg id="orbit" viewBox="0 0 900 900" role="group" aria-labelledby="orbit-title orbit-description">
        <title id="orbit-title">CEO-centered orbital organization</title>
        <desc id="orbit-description">Departments revolve around the CEO. Skills revolve on the outer ring.
          Hover or focus to hold motion. Select a department to highlight its skills, or activate a skill to read it.</desc>
        <circle class="orbit-ring dashed" cx="450" cy="450" r="120"/>
        <circle class="orbit-ring" cx="450" cy="450" r="255"/>
        <circle class="orbit-ring dashed" cx="450" cy="450" r="310"/>
        <circle class="orbit-ring" cx="450" cy="450" r="370"/>
        <g id="orbit-spokes" aria-hidden="true"></g>
        <g id="orbit-connections" aria-hidden="true"></g>
        <g id="orbit-skills"></g>
        <g id="orbit-departments"></g>
        <g id="orbit-ceo" transform="translate(450 450)" role="button" tabindex="0" aria-label="CEO: show the whole organization">
          <circle class="ceo-halo" r="91"/><circle class="ceo-core core" r="73"/>
          <text class="ceo-subtitle" y="-25">CENTER OF GRAVITY</text>
          <text class="ceo-title" y="12">CEO</text>
          <text class="ceo-subtitle" y="38">DIRECTION + CAPITAL</text>
        </g>
        <text class="orbit-caption" x="450" y="35">DEPARTMENTS / INNER ORBIT</text>
        <text class="orbit-caption" x="450" y="875">SKILLS / OUTER ORBIT</text>
      </svg>
    </div>
    <aside class="orbit-sidebar" aria-label="Selected department">
      <div class="eyebrow">Explore the constellation</div>
      <label for="orbit-select" class="src">Choose a department</label>
      <select id="orbit-select"><option value="">Whole organization</option></select>
      <h2 id="orbit-heading">Everything connects.</h2>
      <p id="orbit-detail">The CEO anchors the center. Departments move on the inner ring; all 172 skills revolve outside.</p>
      <div id="orbit-preview"><b id="orbit-preview-title">Follow your curiosity</b><span id="orbit-preview-text">Hover to hold the orbits still. Click a department to reveal its skills. Click a skill to read it.</span></div>
      <div class="install" id="orbit-install" hidden><code id="orbit-command"></code><button class="copy" id="orbit-copy">Copy install command</button></div>
      <div class="orbit-legend"><span><i class="legend-dot"></i>Selected / reviewer</span><span><i class="legend-dot neutral"></i>Skill</span></div>
      <div id="orbit-skill-list" aria-label="Selected department skills"></div>
    </aside>
  </section>
  <details class="use" aria-labelledby="using">
    <summary>Marketplace, installation, and guides</summary>
    <h2 id="using">Use your marketplace</h2>
    <p>Authenticate Git with an account that can access this private repository, then add the marketplace once.</p>
    <div class="install"><code>/plugin marketplace add __REPO__</code><button class="copy" data-copy="/plugin marketplace add __REPO__">Copy</button></div>
    <p>Install only the departments you need. The namespace stays <code>__MARKETPLACE__</code>
      for compatibility. Claude Code, ChatGPT, and Codex use the same skill files.</p>
    <div class="links">
      <button class="btn" data-doc="GETTING-STARTED.md">Getting started</button>
      <button class="btn" data-doc="USE-CASES.md">Worked situations</button>
      <button class="btn" data-doc="SOURCES.md">Source catalog</button>
      <a class="btn" href="__REPO_URL__" target="_blank" rel="noopener">GitHub repository</a>
      <a class="btn" href="__REPO_URL__/issues" target="_blank" rel="noopener">Report an issue</a>
    </div>
  </details>
  <h2 class="explorer-title">Department explorer</h2>
  <div class="top">
    <section class="rail" id="rail" aria-label="Independent reviewer departments">
      <div class="rail-label">Independent reviewers report to the chief executive</div>
      <p class="rail-note">Security and Legal &amp; Risk review other departments' work.
        Their blocking findings cannot be overruled by the department under review.</p>
      <div class="rail-cards" id="rail-cards"></div>
    </section>
  </div>
  <div class="grid" id="grid"></div>
  <div class="empty" id="empty" hidden>No skill or department matches that. Try a broader search or reset the filters.</div>
  <footer><span>Generated from your repository · No analytics or external assets</span>
    <span><a href="__REPO_URL__" target="_blank" rel="noopener">__REPO__</a> · MIT · Original copyright retained</span></footer>
</main>
<dialog id="reader" aria-labelledby="reader-title">
  <div class="reader-head"><h2 id="reader-title"></h2>
    <a id="reader-source" target="_blank" rel="noopener">View on GitHub</a>
    <button class="btn" id="reader-close">Close</button></div>
  <div class="reader-content" id="reader-content"></div>
</dialog>
<noscript>Enable JavaScript to search the chart. All source skills are also available in this repository's plugins directory.</noscript>
<script>
const DEPTS = __DATA__;
const DOCS = __DOCS__;
const MARKETPLACE = '__MARKETPLACE__';
const q = document.getElementById('q');
const revBtn = document.getElementById('revonly');
const expandBtn = document.getElementById('expand');
const reader = document.getElementById('reader');
const total = DEPTS.reduce((n, d) => n + d.skills.length, 0);
const cards = new Map();
const esc = value => String(value).replace(/[&<>"]/g, ch => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[ch]));
document.getElementById('figures').innerHTML = [
  [DEPTS.length, 'departments'], [total, 'skills'],
  [DEPTS.filter(d => d.reviewer).length, 'independent reviewers'], [__SOURCES__, 'cited sources']
].map(([n, label]) => `<div class="figure"><b>${n}</b><span>${label}</span></div>`).join('');

function openReader(title, doc) {
  document.getElementById('reader-title').textContent = title;
  document.getElementById('reader-source').href = doc.url;
  const content = document.getElementById('reader-content');
  content.replaceChildren();
  const pre = document.createElement('pre');
  pre.textContent = doc.content;
  content.append(pre);
  for (const ref of doc.references || []) {
    const heading = document.createElement('h3');
    heading.textContent = ref.title;
    const body = document.createElement('pre');
    body.textContent = ref.content;
    content.append(heading, body);
  }
  reader.showModal();
  reader.scrollTop = 0;
  manageMotion();
}
document.getElementById('reader-close').addEventListener('click', () => reader.close());
document.querySelectorAll('[data-doc]').forEach(button => button.addEventListener('click', () => {
  const doc = DOCS[button.dataset.doc];
  openReader(doc.title, doc);
}));

async function copyCommand(button, command) {
  try {
    if (!navigator.clipboard?.writeText) throw new Error('Clipboard unavailable');
    await navigator.clipboard.writeText(command);
  } catch {
    const field = document.createElement('textarea');
    field.value = command;
    field.setAttribute('aria-label', 'Install command');
    document.body.append(field);
    field.select();
    const copied = document.execCommand('copy');
    field.remove();
    if (!copied) {
      const range = document.createRange();
      range.selectNodeContents(button.parentElement.querySelector('code'));
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      button.textContent = 'Selected: copy manually';
      return;
    }
  }
  button.textContent = 'Copied';
  setTimeout(() => { button.textContent = 'Copy'; }, 1400);
}
document.querySelectorAll('[data-copy]').forEach(button => button.addEventListener('click',
  () => copyCommand(button, button.dataset.copy)));

function syncExpand() {
  const visible = [...cards.values()].filter(el => !el.hidden);
  expandBtn.textContent = visible.length && visible.every(el => el.classList.contains('open'))
    ? 'Collapse all' : 'Expand all';
}
function setOpen(el, open) {
  el.classList.toggle('open', open);
  el.querySelector('.head').setAttribute('aria-expanded', String(open));
}
for (const d of DEPTS) {
  const el = document.createElement('section');
  el.className = 'dept' + (d.reviewer ? ' rev' : '');
  el.dataset.slug = d.slug;
  el.innerHTML = `<button class="head" aria-expanded="false" aria-controls="skills-${esc(d.slug)}">
    <span class="tile"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor"
    stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${d.glyph}"/></svg></span>
    <h2>${esc(d.title)}</h2><span class="role">${esc(d.exec)}</span>
    <span class="foot"><b>${d.skills.length}</b> skills ${d.reviewer ? '<span class="revtag">· Independent reviewer</span>' : ''}</span>
    </button><div class="body" id="skills-${esc(d.slug)}"><div class="install">
    <code>/plugin install ${esc(d.slug)}@${MARKETPLACE}</code><button class="copy">Copy</button></div>
    <ul>${d.skills.map((s, i) => `<li data-index="${i}"><button class="skill">
      <span class="sname">${esc(d.slug)}:${esc(s.name)}</span><span class="sdesc">${esc(s.summary)}</span>
      ${s.sources ? `<span class="src">${s.sources} cited source${s.sources === 1 ? '' : 's'} · Read skill and references</span>` : '<span class="src">Read skill instructions</span>'}
      </button></li>`).join('')}</ul></div>`;
  el.querySelector('.head').addEventListener('click', () => {
    setOpen(el, !el.classList.contains('open')); syncExpand();
  });
  el.querySelector('.copy').addEventListener('click', event =>
    copyCommand(event.currentTarget, `/plugin install ${d.slug}@${MARKETPLACE}`));
  el.querySelectorAll('.skill').forEach((button, i) => button.addEventListener('click', () =>
    openReader(`${d.slug}:${d.skills[i].name}`, d.skills[i])));
  document.getElementById(d.reviewer ? 'rail-cards' : 'grid').append(el);
  cards.set(d.slug, el);
}
function apply() {
  const term = q.value.trim().toLowerCase();
  const revOnly = revBtn.getAttribute('aria-pressed') === 'true';
  let shown = 0, departments = 0;
  for (const d of DEPTS) {
    const el = cards.get(d.slug);
    const deptHit = !term || `${d.title} ${d.slug} ${d.exec}`.toLowerCase().includes(term);
    let matches = 0;
    el.querySelectorAll('li').forEach((li, i) => {
      const s = d.skills[i];
      const hit = deptHit || `${s.name} ${s.trigger} ${s.sources ? 'sources cited authority' : ''}`.toLowerCase().includes(term);
      li.hidden = !hit;
      if (hit) matches++;
    });
    el.hidden = (revOnly && !d.reviewer) || matches === 0;
    if (!el.hidden) {
      shown += matches; departments++;
      if (term) setOpen(el, true);
    }
  }
  const railVisible = DEPTS.some(d => d.reviewer && !cards.get(d.slug).hidden);
  document.getElementById('rail').hidden = !railVisible;
  document.getElementById('count').textContent =
    `${shown} skill${shown === 1 ? '' : 's'} in ${departments} department${departments === 1 ? '' : 's'}`;
  document.getElementById('empty').hidden = departments !== 0;
  syncExpand();
  updateOrbit();
}
q.addEventListener('input', apply);
revBtn.addEventListener('click', () => {
  revBtn.setAttribute('aria-pressed', String(revBtn.getAttribute('aria-pressed') !== 'true')); apply();
});
expandBtn.addEventListener('click', () => {
  const visible = [...cards.values()].filter(el => !el.hidden);
  const open = visible.some(el => !el.classList.contains('open'));
  visible.forEach(el => setOpen(el, open)); syncExpand();
});
document.getElementById('reset').addEventListener('click', () => {
  q.value = ''; revBtn.setAttribute('aria-pressed', 'false');
  cards.forEach(el => setOpen(el, false)); selectDepartment(''); apply();
});
document.getElementById('theme').addEventListener('click', () => {
  const root = document.documentElement;
  root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
});
document.addEventListener('keydown', event => {
  if (event.key === '/' && !reader.open && !['INPUT', 'TEXTAREA'].includes(document.activeElement.tagName)) {
    event.preventDefault(); q.focus();
  }
});

const orbit = document.getElementById('orbit');
const motionBtn = document.getElementById('motion');
const orbitSelect = document.getElementById('orbit-select');
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
const orbitDepartments = new Map();
const orbitSkills = [];
const orbitSpokes = new Map();
let selectedDepartment = '';
let motionPaused = reducedMotion.matches;
let motionChosen = false;
let orbitHovered = false;
let orbitFocused = false;
let orbitFrame = null;
let lastFrame = null;
let departmentAngle = 0;
let skillAngle = 0;
const labels = {
  executive:'Office of the CEO', technology:'Technology', security:'Security',
  'it-operations':'IT Operations', product:'Product', marketing:'Marketing',
  'demand-generation':'Demand Gen', revenue:'Revenue', finance:'Finance',
  operations:'Operations', pmo:'PMO', 'customer-experience':'Customer Experience',
  'data-analytics':'Data & Analytics', 'corporate-strategy':'Strategy',
  people:'People', 'legal-risk':'Legal & Risk'
};
function svgElement(tag, attributes = {}) {
  const el = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for (const [name, value] of Object.entries(attributes)) el.setAttribute(name, value);
  return el;
}
function activateWithKeyboard(el, action) {
  el.addEventListener('click', action);
  el.addEventListener('keydown', event => {
    if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); action(); }
  });
}
function preview(title, text) {
  document.getElementById('orbit-preview-title').textContent = title;
  document.getElementById('orbit-preview-text').textContent = text;
}
let skillIndex = 0;
DEPTS.forEach((d, index) => {
  const option = document.createElement('option');
  option.value = d.slug; option.textContent = d.title; orbitSelect.append(option);
  const spoke = svgElement('line', {class:'orbit-spoke', x1:450, y1:450});
  document.getElementById('orbit-spokes').append(spoke);
  orbitSpokes.set(d.slug, spoke);
  const group = svgElement('g', {
    class:'orbit-dept' + (d.reviewer ? ' reviewer' : ''), role:'button', tabindex:0,
    'aria-label':`${d.title}: ${d.skills.length} skills. Select department.`,
    'aria-pressed':'false', 'data-department':d.slug
  });
  group.append(svgElement('circle', {class:'node', r:25}));
  const glyph = svgElement('path', {class:'glyph', d:d.glyph, transform:'translate(-12 -12)'});
  group.append(glyph);
  const label = svgElement('text', {y:45});
  label.textContent = labels[d.slug] || d.title;
  group.append(label);
  const title = svgElement('title'); title.textContent = `${d.title} · ${d.exec}`; group.append(title);
  activateWithKeyboard(group, () => selectDepartment(selectedDepartment === d.slug ? '' : d.slug));
  const showDepartment = () => preview(d.title, `${d.exec} · ${d.skills.length} skills${d.reviewer ? ' · Independent reviewer' : ''}`);
  group.addEventListener('pointerenter', showDepartment);
  group.addEventListener('focus', showDepartment);
  document.getElementById('orbit-departments').append(group);
  orbitDepartments.set(d.slug, {el:group, angle:index * Math.PI * 2 / DEPTS.length - Math.PI / 2});
  d.skills.forEach((s, i) => {
    const node = svgElement('g', {
      class:'orbit-skill', role:'button', tabindex:0, 'data-department':d.slug,
      'data-skill':s.name, 'aria-label':`${d.slug}:${s.name}. Read skill instructions.`
    });
    node.append(svgElement('circle', {class:'hit', r:7}), svgElement('circle', {class:'dot', r:3.5}));
    const title = svgElement('title'); title.textContent = `${d.slug}:${s.name}`; node.append(title);
    activateWithKeyboard(node, () => openReader(`${d.slug}:${s.name}`, s));
    const showSkill = () => preview(`${d.slug}:${s.name}`, s.summary);
    node.addEventListener('pointerenter', showSkill);
    node.addEventListener('focus', showSkill);
    document.getElementById('orbit-skills').append(node);
    orbitSkills.push({el:node, department:d.slug, index:i, angle:skillIndex++ * Math.PI * 2 / total - Math.PI / 2});
  });
});
function selectDepartment(slug) {
  selectedDepartment = slug;
  orbitSelect.value = slug;
  const d = DEPTS.find(department => department.slug === slug);
  document.getElementById('orbit-heading').textContent = d ? d.title : 'Everything connects.';
  document.getElementById('orbit-detail').textContent = d
    ? `${d.exec} · ${d.skills.length} skills${d.reviewer ? ' · Independent reviewer' : ''}. Highlighted skills on the outer orbit belong to this department.`
    : `The CEO anchors the center. Departments move on the inner ring; all ${total} skills revolve outside.`;
  document.getElementById('orbit-install').hidden = !d;
  if (d) {
    document.getElementById('orbit-command').textContent = `/plugin install ${d.slug}@${MARKETPLACE}`;
    preview(d.title, 'Choose a highlighted point or a skill below to read its instructions.');
  } else {
    preview('Follow your curiosity', 'Hover to hold the orbits still. Click a department to reveal its skills. Click a skill to read it.');
  }
  const list = document.getElementById('orbit-skill-list');
  list.replaceChildren();
  for (const s of d?.skills || []) {
    const button = document.createElement('button');
    button.textContent = s.name;
    button.addEventListener('click', () => openReader(`${d.slug}:${s.name}`, s));
    list.append(button);
  }
  updateOrbit();
}
activateWithKeyboard(document.getElementById('orbit-ceo'), () => {
  q.value = ''; revBtn.setAttribute('aria-pressed', 'false'); selectDepartment(''); apply();
});
orbitSelect.addEventListener('change', () => selectDepartment(orbitSelect.value));
document.getElementById('orbit-copy').addEventListener('click', event =>
  copyCommand(event.currentTarget, document.getElementById('orbit-command').textContent));
function updateOrbit() {
  if (selectedDepartment && cards.get(selectedDepartment).hidden) {
    selectDepartment(''); return;
  }
  for (const d of DEPTS) {
    const group = orbitDepartments.get(d.slug).el;
    const selected = d.slug === selectedDepartment;
    const filtered = cards.get(d.slug).hidden;
    group.classList.toggle('selected', selected);
    group.classList.toggle('dim', !!selectedDepartment && !selected);
    group.classList.toggle('filtered', filtered);
    group.setAttribute('aria-pressed', String(selected));
    group.setAttribute('aria-hidden', String(filtered));
    group.setAttribute('tabindex', filtered ? '-1' : '0');
    orbitSpokes.get(d.slug).classList.toggle('selected', selected);
    orbitSpokes.get(d.slug).style.opacity = filtered ? '0' : '';
    orbitSelect.querySelector(`option[value="${d.slug}"]`).disabled = filtered;
  }
  for (const s of orbitSkills) {
    const card = cards.get(s.department);
    const filtered = card.hidden || card.querySelectorAll('li')[s.index].hidden;
    const selected = s.department === selectedDepartment;
    s.el.classList.toggle('selected', selected);
    s.el.classList.toggle('dim', !!selectedDepartment && !selected);
    s.el.classList.toggle('filtered', filtered);
    s.el.setAttribute('aria-hidden', String(filtered));
    s.el.setAttribute('tabindex', filtered ? '-1' : '0');
    s.el.querySelector('.dot').setAttribute('r', selected ? '6' : '3.5');
  }
  const connections = document.getElementById('orbit-connections');
  connections.replaceChildren();
  for (const s of orbitSkills.filter(s => s.department === selectedDepartment && !s.el.classList.contains('filtered'))) {
    const line = svgElement('path', {class:'orbit-connection'});
    connections.append(line);
    s.connection = line;
  }
  positionOrbits();
}
function positionOrbits() {
  for (const d of DEPTS) {
    const node = orbitDepartments.get(d.slug);
    const angle = node.angle + departmentAngle;
    node.x = 450 + Math.cos(angle) * 255;
    node.y = 450 + Math.sin(angle) * 255;
    node.el.setAttribute('transform', `translate(${node.x.toFixed(2)} ${node.y.toFixed(2)})`);
    const spoke = orbitSpokes.get(d.slug);
    spoke.setAttribute('x2', node.x); spoke.setAttribute('y2', node.y);
  }
  for (const s of orbitSkills) {
    const angle = s.angle + skillAngle;
    const x = 450 + Math.cos(angle) * 370, y = 450 + Math.sin(angle) * 370;
    s.el.setAttribute('transform', `translate(${x.toFixed(2)} ${y.toFixed(2)})`);
    if (s.connection?.isConnected) {
      const d = orbitDepartments.get(s.department);
      s.connection.setAttribute('d', `M${d.x},${d.y} Q450,450 ${x},${y}`);
    }
  }
}
function canAnimate() {
  return !motionPaused && !orbitHovered && !orbitFocused && !reader.open && !document.hidden;
}
function animateOrbit(timestamp) {
  orbitFrame = null;
  if (!canAnimate()) { lastFrame = null; return; }
  const delta = lastFrame === null ? 0 : Math.min((timestamp - lastFrame) / 1000, .1);
  lastFrame = timestamp;
  departmentAngle = (departmentAngle + delta * .07) % (Math.PI * 2);
  skillAngle = (skillAngle - delta * .035) % (Math.PI * 2);
  positionOrbits();
  orbitFrame = requestAnimationFrame(animateOrbit);
}
function manageMotion() {
  motionBtn.setAttribute('aria-pressed', String(motionPaused));
  motionBtn.textContent = motionPaused ? 'Resume motion' : 'Pause motion';
  if (!canAnimate()) {
    if (orbitFrame !== null) cancelAnimationFrame(orbitFrame);
    orbitFrame = null; lastFrame = null;
  } else if (orbitFrame === null) {
    lastFrame = null; orbitFrame = requestAnimationFrame(animateOrbit);
  }
}
motionBtn.addEventListener('click', () => {
  motionPaused = !motionPaused; motionChosen = true; manageMotion();
});
orbit.addEventListener('pointerenter', () => { orbitHovered = true; manageMotion(); });
orbit.addEventListener('pointerleave', () => { orbitHovered = false; manageMotion(); });
orbit.addEventListener('focusin', () => { orbitFocused = true; manageMotion(); });
orbit.addEventListener('focusout', () => queueMicrotask(() => {
  orbitFocused = orbit.contains(document.activeElement); manageMotion();
}));
reader.addEventListener('close', manageMotion);
document.addEventListener('visibilitychange', manageMotion);
reducedMotion.addEventListener('change', event => {
  if (!motionChosen) motionPaused = event.matches;
  manageMotion();
});
apply();
manageMotion();
</script>
</body>
</html>
"""


def render():
    depts, docs, sources = collect()
    replacements = {
        "__NAME__": NAME, "__REPO__": REPO, "__REPO_URL__": REPO_URL,
        "__MARKETPLACE__": MARKETPLACE, "__THEME_SCRIPT__": THEME_SCRIPT,
        "__THEME_CSS__": THEME_CSS, "__SOURCES__": str(sources),
        "__DATA__": json.dumps(depts, ensure_ascii=False).replace("<", "\\u003c"),
        "__DOCS__": json.dumps(docs, ensure_ascii=False).replace("<", "\\u003c"),
    }
    html = TEMPLATE
    for key, value in replacements.items():
        html = html.replace(key, value)
    return html, len(depts), sum(len(d["skills"]) for d in depts)


def render_index():
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{NAME}</title>
{THEME_SCRIPT}
<style>{THEME_CSS}
body {{ margin:40px; background:var(--cp-bg); color:var(--cp-text);
font-family:"Segoe UI",Aptos,Calibri,-apple-system,BlinkMacSystemFont,sans-serif; }}
a {{ color:var(--cp-link); }}
</style></head><body>
<p>Open <a href="./headcount-os.html">your Headcount Skill OS</a>.</p>
<script>window.location.replace('./headcount-os.html' + window.location.search + window.location.hash);</script>
</body></html>
"""


def main():
    html, departments, skills = render()
    wanted = {OUT: html, INDEX: render_index()}
    if "--check" in sys.argv:
        stale = [path for path, text in wanted.items()
                 if not path.exists() or path.read_text(encoding="utf-8") != text]
        for path in stale:
            print(f"  {path.relative_to(ROOT)} is stale")
        print(f"org chart: {len(stale)} stale files")
        return 1 if stale else 0
    for path, text in wanted.items():
        path.write_text(text, encoding="utf-8")
    print(f"org chart regenerated: {departments} departments, {skills} skills; offline reader included")
    if "--html" not in sys.argv:
        browser = find_chromium()
        if not browser:
            print("No Chromium browser found; set HEADCOUNT_BROWSER to render screenshots.")
            return 1
        for theme, path in [("light", SHOT_LIGHT), ("dark", SHOT_DARK)]:
            kb = screenshot(browser, OUT, path, SHOT_W, SHOT_H, theme)
            print(f"{path.name}: {kb} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
