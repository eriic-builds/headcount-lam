#!/usr/bin/env python3
"""Generate a separate, zoomable department-to-skill treemap."""
import importlib.util
import json
from pathlib import Path
import sys

from site_config import NAME, REPO, REPO_URL, THEME_CSS, THEME_SCRIPT
from site_config import find_chromium, screenshot

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "department-map.html"
PREVIEW = ROOT / "docs" / "assets" / "department-map.png"


def collect():
    spec = importlib.util.spec_from_file_location("org_chart", ROOT / "scripts" / "build-org-chart.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    departments, _, source_count = module.collect()
    return departments, source_count


TEMPLATE = r"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__NAME__ | Department map</title>
__THEME_SCRIPT__
<style>
__THEME_CSS__
* { box-sizing:border-box; }
body { margin:0; background:var(--cp-bg); color:var(--cp-text); font:15px/1.5 "Segoe UI",Aptos,Calibri,-apple-system,BlinkMacSystemFont,sans-serif; }
button,input,select { font:inherit; }
button { cursor:pointer; }
a { color:var(--cp-link); }
code,.eyebrow,.metric,.tile-count { font-family:Consolas,"Courier New",Courier,monospace; }
:focus-visible { outline:3px solid var(--cp-accent); outline-offset:2px; }
.wrap { max-width:1440px; margin:auto; padding:32px 32px 48px; }
header { display:flex; flex-wrap:wrap; align-items:start; justify-content:space-between; gap:16px; }
.eyebrow { text-transform:uppercase; letter-spacing:.12em; font-size:11px; color:var(--cp-text-muted); }
h1 { font-size:clamp(28px,4vw,44px); line-height:1.1; letter-spacing:-.04em; margin:8px 0 12px; }
.lede { color:var(--cp-text-muted); max-width:76ch; margin:0; font-size:14px; }
.header-actions { display:flex; flex-wrap:wrap; gap:8px; }
.btn { background:var(--cp-surface); color:var(--cp-text); border:1px solid var(--cp-border-strong); border-radius:0.625rem; padding:8px 12px; text-decoration:none; font-size:13px; }
.btn:hover { border-color:var(--cp-accent); color:var(--cp-accent); }
.btn[aria-pressed="true"] { background:var(--cp-accent-soft); color:var(--cp-accent); border-color:var(--cp-accent); }
.metrics { display:flex; flex-wrap:wrap; gap:24px; margin:24px 0; }
.metric { color:var(--cp-text-muted); font-size:12px; }
.metric b { color:var(--cp-text); font-size:22px; margin-right:6px; font-weight:600; }
.toolbar { display:flex; flex-wrap:wrap; align-items:center; gap:8px; padding:12px; border:1px solid var(--cp-border); border-radius:16px; background:var(--cp-bg-elevated); }
#map-search { flex:1 1 240px; min-width:0; background:var(--cp-surface); color:var(--cp-text); border:1px solid var(--cp-border-strong); border-radius:0.625rem; padding:10px 12px; font-size:14px; }
#map-search::placeholder { color:var(--cp-text-soft); }
#department-select { max-width:260px; background:var(--cp-surface); color:var(--cp-text); border:1px solid var(--cp-border-strong); border-radius:0.625rem; padding:10px 8px; font-size:13px; }
.context { display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:12px; margin:20px 4px 12px; }
.breadcrumb { display:flex; flex-wrap:wrap; align-items:center; gap:10px; }
.root { display:flex; align-items:center; gap:8px; background:var(--cp-accent-soft); color:var(--cp-accent); border:1px solid var(--cp-accent); border-radius:0.625rem; padding:8px 12px; font-weight:600; }
.root svg { width:18px; height:18px; }
.crumb-arrow { color:var(--cp-text-muted); }
#map-heading { margin:0; font-size:17px; font-weight:600; }
#map-count { color:var(--cp-text-muted); font-size:12px; }
#map { position:relative; height:clamp(560px,66vh,740px); background:var(--cp-bg-elevated); border:1px solid var(--cp-border); border-radius:16px; overflow:hidden; }
.department-tile,.skill-tile { position:absolute; display:flex; flex-direction:column; align-items:stretch; text-align:left; border:1px solid var(--cp-border); border-radius:0.625rem; background:var(--cp-surface); color:var(--cp-text); overflow:hidden; transition:border-color .15s,background .15s; }
.department-tile { padding:12px; }
.department-tile:hover,.skill-tile:hover { border-color:var(--cp-accent); background:var(--cp-accent-soft); }
.department-tile.reviewer { border-color:var(--cp-accent); }
.tile-heading { display:flex; align-items:start; justify-content:space-between; gap:8px; margin-bottom:4px; }
.tile-title { font-size:14px; font-weight:600; line-height:1.25; overflow-wrap:anywhere; }
.tile-count { color:var(--cp-accent); font-size:14px; flex:none; }
.tile-role { color:var(--cp-text-muted); font-size:10px; margin-bottom:8px; }
.tile-preview { display:grid; grid-template-columns:repeat(var(--columns),minmax(0,1fr)); grid-auto-rows:minmax(0,1fr); gap:3px; flex:1; min-height:0; }
.mini-skill { display:flex; align-items:center; padding:3px 4px; min-width:0; overflow:hidden; white-space:nowrap; text-overflow:ellipsis; font-size:9px; color:var(--cp-text-muted); background:var(--cp-surface-soft); border:1px solid var(--cp-border); border-radius:4px; }
.skill-tile { padding:16px; gap:8px; }
.skill-title { font-size:15px; font-weight:600; line-height:1.25; overflow-wrap:anywhere; }
.skill-summary { font-size:12px; color:var(--cp-text-muted); display:-webkit-box; -webkit-line-clamp:3; -webkit-box-orient:vertical; overflow:hidden; }
.skill-meta { margin-top:auto; font-size:11px; color:var(--cp-accent); }
.empty { display:grid; place-content:center; text-align:center; height:100%; padding:32px; color:var(--cp-text-muted); }
.empty b { display:block; margin-bottom:8px; font-size:20px; color:var(--cp-text); }
.legend { display:flex; flex-wrap:wrap; justify-content:space-between; gap:12px; font-size:12px; color:var(--cp-text-muted); padding:12px 4px; }
.legend-dot { display:inline-block; width:8px; height:8px; border:1px solid var(--cp-accent); border-radius:2px; margin-right:6px; }
footer { display:flex; justify-content:space-between; flex-wrap:wrap; gap:12px; margin-top:24px; font-size:12px; color:var(--cp-text-muted); }
dialog { width:min(900px,calc(100% - 32px)); max-height:90vh; padding:0; border:1px solid var(--cp-border-strong); border-radius:16px; background:var(--cp-surface); color:var(--cp-text); }
dialog::backdrop { background:var(--cp-overlay); }
.reader-header { display:flex; flex-wrap:wrap; align-items:center; gap:12px; position:sticky; top:0; background:var(--cp-surface); border-bottom:1px solid var(--cp-border); padding:16px 20px; }
.reader-header h2 { font-size:18px; flex:1; margin:0; overflow-wrap:anywhere; }
#map-reader-content { padding:20px; }
#map-reader-content pre { white-space:pre-wrap; overflow-wrap:anywhere; font:13px/1.7 Consolas,"Courier New",Courier,monospace; margin:0; }
#map-reader-content h3 { border-top:1px solid var(--cp-border); padding-top:20px; margin-top:24px; font-size:16px; }
@media (max-width:640px) {
  .wrap { padding:24px 16px; }
  #department-select { max-width:none; width:100%; }
  #map { display:grid; gap:8px; padding:8px; height:auto; min-height:240px; overflow:visible; }
  .department-tile,.skill-tile { position:static; width:100% !important; height:auto !important; min-height:140px; }
  .tile-preview { min-height:64px; grid-auto-rows:24px; }
  .skill-summary { display:block; }
}
@media (prefers-reduced-motion:reduce) { * { transition:none !important; } }
</style></head>
<body><main class="wrap">
<header>
  <div><div class="eyebrow">__REPO__ / Alternate view</div>
    <h1>The company, at a glance.</h1>
    <p class="lede">No spinning nodes. No tangled lines. Each region is a department; every small block is a skill.
      Click a region to zoom in and see the specialists by name.</p></div>
  <div class="header-actions"><a class="btn" href="./headcount-os.html">Skill OS</a><a class="btn" href="./capability-atlas.html">Workflow studio</a><a class="btn" href="./org-chart.html">Orbital view</a>
    <button class="btn" id="map-theme">Switch theme</button></div>
</header>
<div class="metrics" id="map-metrics"></div>
<section class="toolbar" aria-label="Map controls">
  <input type="search" id="map-search" aria-label="Search departments and skills" placeholder="Find a department, skill, or problem..." autocomplete="off">
  <select id="department-select" aria-label="Choose a department"><option value="">All departments</option></select>
  <button class="btn" id="map-reviewers" aria-pressed="false">Reviewers only</button>
  <button class="btn" id="map-reset">Reset</button>
</section>
<div class="context">
  <nav class="breadcrumb" aria-label="Organization ancestry">
    <button class="root" id="map-root" aria-label="CEO: return to all departments">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M4 20h16M6 20V9l6-4 6 4v11M10 20v-5h4v5"/></svg>
      CEO</button><span class="crumb-arrow" aria-hidden="true">›</span>
    <h2 id="map-heading" tabindex="-1">All departments</h2>
  </nav>
  <span id="map-count" role="status" aria-live="polite"></span>
</div>
<section id="map" aria-label="Department and skill treemap"></section>
<div class="legend"><span><i class="legend-dot"></i>Rose outline = independent reviewer</span>
  <span id="map-hint">Region size represents skill count. Select a department to zoom.</span></div>
<footer><span>Same 172 skills. A clearer way to explore. Fully offline.</span>
  <a href="__REPO_URL__" target="_blank" rel="noopener">Private repository · MIT</a></footer>
</main>
<dialog id="map-reader" aria-labelledby="map-reader-title">
  <div class="reader-header"><h2 id="map-reader-title"></h2><a id="map-reader-source" target="_blank" rel="noopener">View on GitHub</a>
    <button class="btn" id="map-reader-close">Close</button></div>
  <div id="map-reader-content"></div>
</dialog>
<noscript>Enable JavaScript to explore the map. Skill instructions are also in the repository's plugins directory.</noscript>
<script>
const MAP_DEPTS = __DATA__;
const mapEl = document.getElementById('map');
const mapSearch = document.getElementById('map-search');
const departmentSelect = document.getElementById('department-select');
const mapReviewers = document.getElementById('map-reviewers');
const mapReader = document.getElementById('map-reader');
let activeDepartment = '';
let layoutKey = '';
const total = MAP_DEPTS.reduce((sum, d) => sum + d.skills.length, 0);
document.getElementById('map-metrics').innerHTML = [
  [MAP_DEPTS.length, 'departments'], [total, 'skills'], [__SOURCES__, 'cited sources'],
  [MAP_DEPTS.filter(d => d.reviewer).length, 'independent reviewers']
].map(([n, label]) => `<span class="metric"><b>${n}</b>${label}</span>`).join('');
for (const d of MAP_DEPTS) {
  const option = document.createElement('option');
  option.value = d.slug; option.textContent = d.title; departmentSelect.append(option);
}
const readable = name => name.split('-').map(word => word[0].toUpperCase() + word.slice(1)).join(' ');
function matches(d) {
  const term = mapSearch.value.trim().toLowerCase();
  const deptHit = !term || `${d.title} ${d.slug} ${d.exec}`.toLowerCase().includes(term);
  return d.skills.filter(s => deptHit || `${s.name} ${s.trigger}`.toLowerCase().includes(term));
}
function treemap(items, width, height) {
  const area = width * height;
  const totalWeight = items.reduce((sum, item) => sum + item.weight, 0);
  const remaining = items.map(item => ({...item, area:area * item.weight / totalWeight}))
    .sort((a, b) => b.area - a.area);
  const result = [];
  let x = 0, y = 0, w = width, h = height;
  function worst(row, side) {
    if (!row.length) return Infinity;
    const sum = row.reduce((n, item) => n + item.area, 0);
    const maximum = Math.max(...row.map(item => item.area));
    const minimum = Math.min(...row.map(item => item.area));
    return Math.max(side * side * maximum / (sum * sum), sum * sum / (side * side * minimum));
  }
  while (remaining.length) {
    const row = [];
    const side = Math.min(w, h);
    while (remaining.length && worst([...row, remaining[0]], side) <= worst(row, side)) {
      row.push(remaining.shift());
    }
    const sum = row.reduce((n, item) => n + item.area, 0);
    if (w >= h) {
      const thickness = sum / h;
      let offset = y;
      for (const item of row) {
        const length = item.area / thickness;
        result.push({...item, x, y:offset, w:thickness, h:length}); offset += length;
      }
      x += thickness; w = Math.max(0, w - thickness);
    } else {
      const thickness = sum / w;
      let offset = x;
      for (const item of row) {
        const length = item.area / thickness;
        result.push({...item, x:offset, y, w:length, h:thickness}); offset += length;
      }
      y += thickness; h = Math.max(0, h - thickness);
    }
  }
  return result;
}
function place(el, box) {
  el.style.left = `${box.x + 4}px`; el.style.top = `${box.y + 4}px`;
  el.style.width = `${Math.max(0, box.w - 8)}px`; el.style.height = `${Math.max(0, box.h - 8)}px`;
}
function zoomDepartment(slug) {
  activeDepartment = slug; departmentSelect.value = slug;
  renderMap();
  document.getElementById('map-heading').focus({preventScroll:true});
}
function openSkill(d, s) {
  document.getElementById('map-reader-title').textContent = `${d.title} / ${readable(s.name)}`;
  document.getElementById('map-reader-source').href = s.url;
  const content = document.getElementById('map-reader-content');
  content.replaceChildren();
  const pre = document.createElement('pre'); pre.textContent = s.content; content.append(pre);
  for (const ref of s.references) {
    const heading = document.createElement('h3'); heading.textContent = ref.title;
    const pre = document.createElement('pre'); pre.textContent = ref.content;
    content.append(heading, pre);
  }
  mapReader.showModal(); mapReader.scrollTop = 0;
}
function departmentTile(box) {
  const d = box.department;
  const el = document.createElement('button');
  el.className = 'department-tile' + (d.reviewer ? ' reviewer' : '');
  el.dataset.department = d.slug;
  el.setAttribute('aria-label', `${d.title}, ${box.skills.length} skills. Zoom into department.`);
  const heading = document.createElement('span'); heading.className = 'tile-heading';
  const title = document.createElement('span'); title.className = 'tile-title'; title.textContent = d.title;
  const count = document.createElement('span'); count.className = 'tile-count'; count.textContent = box.skills.length;
  heading.append(title, count);
  const role = document.createElement('span'); role.className = 'tile-role';
  role.textContent = `${d.exec}${d.reviewer ? ' · Independent reviewer' : ''}`;
  const preview = document.createElement('span'); preview.className = 'tile-preview'; preview.setAttribute('aria-hidden', 'true');
  preview.style.setProperty('--columns', Math.max(2, Math.floor((box.w - 32) / 50)));
  for (const s of box.skills) {
    const mini = document.createElement('span'); mini.className = 'mini-skill';
    mini.textContent = readable(s.name); mini.title = readable(s.name); preview.append(mini);
  }
  el.append(heading, role, preview);
  el.addEventListener('click', () => zoomDepartment(d.slug));
  place(el, box); return el;
}
function skillTile(box, d) {
  const s = box.skill;
  const el = document.createElement('button'); el.className = 'skill-tile';
  el.dataset.skill = s.name; el.setAttribute('aria-label', `${readable(s.name)}. Read skill and references.`);
  const title = document.createElement('span'); title.className = 'skill-title'; title.textContent = readable(s.name);
  const summary = document.createElement('span'); summary.className = 'skill-summary'; summary.textContent = s.summary;
  const meta = document.createElement('span'); meta.className = 'skill-meta';
  meta.textContent = s.sources ? `${s.sources} cited sources · Read skill` : 'Read skill instructions';
  el.append(title, summary, meta); el.addEventListener('click', () => openSkill(d, s));
  place(el, box); return el;
}
function renderMap() {
  const rect = mapEl.getBoundingClientRect();
  layoutKey = window.innerWidth <= 640 ? `mobile:${rect.width}` : `${rect.width}:${rect.height}`;
  const reviewerOnly = mapReviewers.getAttribute('aria-pressed') === 'true';
  const selected = MAP_DEPTS.find(d => d.slug === activeDepartment);
  const departments = MAP_DEPTS.filter(d => (!selected || d.slug === activeDepartment) && (!reviewerOnly || d.reviewer))
    .map(d => ({department:d, skills:matches(d)})).filter(item => item.skills.length);
  document.getElementById('map-heading').textContent = selected ? selected.title : 'All departments';
  departmentSelect.value = activeDepartment;
  document.getElementById('map-hint').textContent = selected
    ? 'One tile per skill. Click to read instructions and references. CEO takes you back.'
    : 'Region size represents the number of skills shown. Select a department to zoom.';
  const skillCount = departments.reduce((sum, item) => sum + item.skills.length, 0);
  document.getElementById('map-count').textContent = `${skillCount} skills${selected ? ` · ${selected.exec}` : ` in ${departments.length} departments`}`;
  mapEl.replaceChildren();
  if (!departments.length) {
    const empty = document.createElement('div'); empty.className = 'empty';
    const title = document.createElement('b'); title.textContent = 'No matching skills.';
    const help = document.createElement('span'); help.textContent = 'Try another search, choose All departments, or reset the filters.';
    empty.append(title, help); mapEl.append(empty); return;
  }
  const width = Math.max(1, mapEl.clientWidth), height = Math.max(1, mapEl.clientHeight);
  if (selected) {
    const items = departments[0].skills.map(skill => ({skill, weight:1}));
    for (const box of treemap(items, width, height)) mapEl.append(skillTile(box, selected));
  } else {
    const items = departments.map(item => ({...item, weight:item.skills.length}));
    for (const box of treemap(items, width, height)) mapEl.append(departmentTile(box));
  }
}
mapSearch.addEventListener('input', renderMap);
departmentSelect.addEventListener('change', () => {
  if (departmentSelect.value && !MAP_DEPTS.find(d => d.slug === departmentSelect.value).reviewer) {
    mapReviewers.setAttribute('aria-pressed', 'false');
  }
  zoomDepartment(departmentSelect.value);
});
mapReviewers.addEventListener('click', () => {
  const next = mapReviewers.getAttribute('aria-pressed') !== 'true';
  mapReviewers.setAttribute('aria-pressed', String(next));
  if (next && activeDepartment && !MAP_DEPTS.find(d => d.slug === activeDepartment).reviewer) activeDepartment = '';
  renderMap();
});
document.getElementById('map-root').addEventListener('click', () => zoomDepartment(''));
document.getElementById('map-reset').addEventListener('click', () => {
  mapSearch.value = ''; mapReviewers.setAttribute('aria-pressed', 'false'); zoomDepartment('');
});
document.getElementById('map-theme').addEventListener('click', () => {
  const root = document.documentElement; root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
});
document.getElementById('map-reader-close').addEventListener('click', () => mapReader.close());
new ResizeObserver(() => {
  const rect = mapEl.getBoundingClientRect();
  const key = window.innerWidth <= 640 ? `mobile:${rect.width}` : `${rect.width}:${rect.height}`;
  if (key !== layoutKey) renderMap();
}).observe(mapEl);
renderMap();
</script></body></html>
"""


def render():
    departments, sources = collect()
    replacements = {
        "__NAME__": NAME, "__REPO__": REPO, "__REPO_URL__": REPO_URL,
        "__THEME_SCRIPT__": THEME_SCRIPT, "__THEME_CSS__": THEME_CSS,
        "__DATA__": json.dumps(departments, ensure_ascii=False).replace("<", "\\u003c"),
        "__SOURCES__": str(sources),
    }
    html = TEMPLATE
    for key, value in replacements.items():
        html = html.replace(key, value)
    return html


def main():
    html = render()
    if "--check" in sys.argv:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != html:
            print("department map is stale")
            return 1
        print("department map is current")
        return 0
    OUT.write_text(html, encoding="utf-8")
    print("department map regenerated")
    if "--html" not in sys.argv:
        browser = find_chromium()
        if not browser:
            print("Set HEADCOUNT_BROWSER to render the department map preview.")
            return 1
        kb = screenshot(browser, OUT, PREVIEW, 1280, 1320, "dark")
        print(f"department-map.png: {kb} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
