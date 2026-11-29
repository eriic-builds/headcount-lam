#!/usr/bin/env python3
"""Build the offline particle-globe command center from the real Headcount catalog."""
import importlib.util
import json
from pathlib import Path
import sys

from site_config import NAME, REPO_URL, THEME_CSS, THEME_SCRIPT, find_chromium, screenshot
from workflow_catalog import WORKFLOW, validate_workflow

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "headcount-os.html"
PREVIEWS = {
    "dark": ROOT / "docs" / "assets" / "headcount-os-dark.png",
    "light": ROOT / "docs" / "assets" / "headcount-os-light.png",
}

TEMPLATE = r"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__NAME__ | Skill OS</title>
__THEME_SCRIPT__
<style>
__THEME_CSS__
*{box-sizing:border-box}[hidden]{display:none!important}
body{margin:0;background:var(--cp-bg-elevated);color:var(--cp-text);font:13px/1.5 "Segoe UI",Aptos,Calibri,-apple-system,BlinkMacSystemFont,sans-serif;overflow:hidden}
button,input,textarea{font:inherit}button{cursor:pointer}a{color:var(--cp-link)}
button:focus-visible,a:focus-visible,input:focus-visible,textarea:focus-visible,canvas:focus-visible{outline:2px solid var(--cp-accent);outline-offset:3px}
.mono,.eyebrow,.badge,.count{font:10px/1.5 Consolas,"Courier New",Courier,monospace;letter-spacing:.1em;text-transform:uppercase}
.shell{padding:16px 20px 0;max-width:2400px;margin:auto}
.topbar{display:flex;justify-content:space-between;align-items:center;gap:24px;height:64px;border-top:1px solid var(--cp-accent);border-bottom:1px solid var(--cp-border);padding:0 4px}
.brand{display:flex;align-items:center;gap:12px}.brand svg{width:24px;height:24px;color:var(--cp-accent)}
h1{font-size:24px;line-height:1;letter-spacing:-.04em;margin:0;font-weight:600}h1 span{color:var(--cp-accent);font-weight:400}
.subtitle{color:var(--cp-text-muted);font-size:9px;letter-spacing:.18em;margin-top:6px}
.top-actions{display:flex;align-items:center;gap:8px}
.button{border:1px solid var(--cp-border-strong);border-radius:.625rem;background:var(--cp-bg-elevated);color:var(--cp-text-muted);padding:7px 10px;font-size:11px;min-height:34px;text-decoration:none}
.button:hover,.button[aria-pressed=true]{color:var(--cp-accent);border-color:var(--cp-accent);background:var(--cp-accent-soft)}
.metrics{display:flex;gap:24px}.metric b{font-size:22px;line-height:1;font-weight:500;color:var(--cp-text)}.metric span{font-size:9px;color:var(--cp-text-muted);display:block;margin-top:4px;letter-spacing:.1em}
.layout{display:grid;grid-template-columns:260px minmax(0,1fr) 310px;gap:20px;height:calc(100dvh - 112px)}
.sidebar{min-height:0;overflow:auto;scrollbar-width:thin;scrollbar-color:var(--cp-border-strong) var(--cp-bg-elevated);padding:20px 4px 12px}
.left,.right{display:flex;flex-direction:column;overflow:hidden}
.left .panel:nth-child(2),.right .panel:last-child{flex:1;min-height:0;display:flex;flex-direction:column}
.left .department-list,.right .deck{flex:1;min-height:0;max-height:none}
.left .panel:last-child{flex:none}
.panel{border-bottom:1px solid var(--cp-border);padding-bottom:20px;margin-bottom:20px}
.panel:last-child{border-bottom:0;margin-bottom:0}
.panel-heading{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:14px}
.panel-heading h2{font-size:12px;letter-spacing:.16em;text-transform:uppercase;font-weight:600;margin:0;display:flex;gap:8px;align-items:center}
.panel-heading svg{width:15px;height:15px;color:var(--cp-accent)}
.panel-heading .button{font-size:9px;padding:4px 7px;min-height:26px}
.module{display:flex;align-items:center;gap:12px;padding:10px 0;text-decoration:none;color:var(--cp-text);font-size:12px;border-bottom:1px solid var(--cp-border)}
.module:last-of-type{border-bottom:0}.module svg{width:20px;height:20px;color:var(--cp-accent);flex:none}
.module strong{font-weight:500;display:block}.module small{font-size:10px;color:var(--cp-text-muted);display:block}.module .arrow{margin-left:auto;color:var(--cp-text-muted)}
.note{font-size:10px;color:var(--cp-text-muted);margin:10px 0 0;line-height:1.6}
.department-list{max-height:calc(100dvh - 540px);min-height:180px;overflow:auto;scrollbar-width:thin}
.department-row{display:flex;align-items:center;gap:10px;width:100%;border:0;border-bottom:1px solid var(--cp-border);background:none;color:var(--cp-text);padding:10px 4px;text-align:left;font-size:11px;min-height:40px}
.department-row:hover,.department-row[aria-pressed=true]{background:var(--cp-accent-soft);color:var(--cp-accent)}
.department-row svg{width:16px;height:16px;flex:none;color:var(--cp-text-muted)}.department-row .label{flex:1}
.count{font-size:9px;color:var(--cp-accent)}
textarea{width:100%;min-height:120px;background:var(--cp-surface);border:1px solid var(--cp-border);color:var(--cp-text);border-radius:.625rem;padding:10px;resize:vertical;font:11px/1.6 Consolas,"Courier New",Courier,monospace}
.central{min-width:0;min-height:0;display:flex;flex-direction:column;position:relative}
.tools{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:16px 0 12px;flex-wrap:wrap}
.switch{display:flex;gap:4px}.switch .button{border-color:var(--cp-border)}
.search-wrap{position:relative;flex:1;min-width:150px;max-width:320px}
.search-wrap svg{width:14px;height:14px;position:absolute;left:10px;top:10px;color:var(--cp-text-muted)}
input[type=search]{width:100%;background:var(--cp-surface);border:1px solid var(--cp-border);border-radius:.625rem;color:var(--cp-text);padding:8px 10px 8px 30px;font-size:11px}
input::placeholder{color:var(--cp-text-muted)}
.stage{position:relative;flex:1;min-height:0;isolation:isolate;overflow:hidden;background:radial-gradient(ellipse at center,var(--cp-accent-soft),var(--cp-bg-elevated) 66%)}
#universe{display:block;width:100%;height:100%;touch-action:pan-y}
.orbit{position:absolute;inset:0;pointer-events:none}
.orbit-button{position:absolute;transform:translate(-50%,-50%);width:168px;height:46px;display:grid;grid-template-columns:18px minmax(0,1fr) 18px;align-items:center;gap:8px;padding:8px;border:1px solid var(--cp-border-strong);background:var(--cp-surface);color:var(--cp-text);border-radius:.625rem;pointer-events:auto;text-align:left}
.orbit-button svg{width:18px;height:18px}.orbit-button:hover,.orbit-button[aria-pressed=true]{border-color:var(--cp-accent);color:var(--cp-accent);background:var(--cp-surface)}
.orbit-button .count{font-size:10px;letter-spacing:0;text-align:right}
.orbit-label{font-size:12px;line-height:1.2;overflow-wrap:anywhere}
.core{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);border:1px solid var(--cp-accent);border-radius:50%;width:58px;height:58px;background:var(--cp-surface);color:var(--cp-text);display:flex;align-items:center;justify-content:center;flex-direction:column;font-size:12px;z-index:1}
.core small{color:var(--cp-accent);font:7px Consolas,"Courier New",Courier,monospace;letter-spacing:.1em}
.inspecting #orbit,.inspecting .core{display:none}
.skill-network{position:absolute;inset:62px 12px 12px;background:var(--cp-bg-elevated);border:1px solid var(--cp-border);border-radius:16px;display:flex;flex-direction:column;padding:16px;min-height:0}
.network-heading{display:flex;justify-content:space-between;align-items:center;gap:12px;border-bottom:1px solid var(--cp-border);padding-bottom:12px;margin-bottom:12px}
.network-heading h3{font-size:18px;line-height:1.3;margin:0;font-weight:500}.network-heading p{font-size:11px;color:var(--cp-text-muted);margin:4px 0 0}
.network-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;overflow:auto;min-height:0;scrollbar-width:thin;align-content:start;padding:2px}
.network-node{min-width:0;border:1px solid var(--cp-border);border-left:3px solid var(--cp-accent);border-radius:.625rem;background:var(--cp-surface);padding:12px;display:flex;flex-direction:column;gap:8px}
.network-node.selected{outline:2px solid var(--cp-accent);outline-offset:-2px}
.network-node .skill-name{font-size:14px;min-height:44px;font-weight:500}.network-node p{font-size:12px;line-height:1.5;color:var(--cp-text-muted);margin:0;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.network-node .eyebrow{color:var(--cp-accent);font-size:10px;letter-spacing:.02em}
.network-actions{display:flex;gap:8px;flex-wrap:wrap;margin-top:auto}.network-actions .button{font-size:12px;min-height:36px;color:var(--cp-text)}
.hud{position:absolute;left:8px;top:6px;right:8px;display:flex;justify-content:space-between;align-items:start;gap:16px;pointer-events:none}
.hud .eyebrow{color:var(--cp-accent)}.hud p{font-size:10px;color:var(--cp-text-muted);margin:4px 0}
.zoom{display:flex;gap:4px}.zoom .button{width:32px;padding:6px;min-height:32px}
.tooltip{position:absolute;max-width:240px;padding:10px 12px;border:1px solid var(--cp-accent);border-radius:.625rem;background:var(--cp-surface);color:var(--cp-text);font-size:12px;pointer-events:none;z-index:3}
.tooltip small{display:block;color:var(--cp-text-muted);font-size:10px}
.empty{position:absolute;left:50%;top:58%;transform:translateX(-50%);padding:12px;text-align:center;background:var(--cp-surface);border:1px solid var(--cp-border);border-radius:.625rem;max-width:280px;color:var(--cp-text-muted)}
.scene-bottom{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:8px 0 14px;color:var(--cp-text-muted);font-size:11px}
.scene-actions{display:flex;align-items:center;gap:4px;flex:none;flex-wrap:wrap}
.scene-bottom .mono{font-size:9px;letter-spacing:.02em}
.case-title{font-size:18px;line-height:1.2;letter-spacing:-.02em;font-weight:500;margin:0 0 8px}
.phase-list{margin:16px 0 12px}
.phase-row{display:flex;align-items:center;gap:10px;width:100%;background:none;border:0;border-bottom:1px solid var(--cp-border);color:var(--cp-text-muted);font-size:11px;text-align:left;padding:10px 4px;min-height:40px}
.phase-row[aria-pressed=true]{color:var(--cp-text);background:var(--cp-accent-soft);border-left:2px solid var(--cp-accent)}
.phase-row .number{font:10px Consolas,"Courier New",Courier,monospace;color:var(--cp-accent)}.phase-row .label{flex:1}
.badge{font-size:8px;color:var(--cp-text-muted);letter-spacing:.04em}
.gate-preview{border-left:2px solid var(--cp-accent);padding-left:12px;font-size:10px;color:var(--cp-text-muted);line-height:1.6}
.deck{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;max-height:calc(100dvh - 590px);min-height:180px;overflow:auto;scrollbar-width:thin}
.skill-card{min-width:0;background:var(--cp-surface);border:1px solid var(--cp-border);border-radius:.625rem;padding:12px;display:flex;flex-direction:column;gap:6px}
.skill-card.selected{border-color:var(--cp-accent)}.skill-card.review{border-top:2px solid var(--cp-accent)}
.skill-card .eyebrow{font-size:8px;color:var(--cp-accent);letter-spacing:.02em;overflow-wrap:anywhere}
.skill-name{padding:0;border:0;background:none;color:var(--cp-text);text-align:left;font-size:12px;line-height:1.3;overflow-wrap:anywhere;min-height:32px}
.skill-name:hover{color:var(--cp-accent)}
.skill-card .note{font-size:8px;margin:0}.card-actions{display:flex;gap:5px;margin-top:auto;padding-top:4px}
.icon-button{width:25px;height:25px;border:1px solid var(--cp-border-strong);border-radius:5px;display:grid;place-content:center;background:none;color:var(--cp-text-muted)}
.icon-button svg{width:12px;height:12px}.icon-button:hover{border-color:var(--cp-accent);color:var(--cp-accent)}
.footer{height:32px;display:flex;align-items:center;justify-content:space-between;gap:12px;border-top:1px solid var(--cp-border);color:var(--cp-text-muted);font-size:9px}
.footer a{color:var(--cp-text-muted);text-decoration:none}
dialog{width:min(940px,calc(100% - 32px));max-height:90dvh;padding:0;background:var(--cp-surface);color:var(--cp-text);border:1px solid var(--cp-border-strong);border-radius:16px}
dialog::backdrop{background:var(--cp-overlay)}
.reader-top{display:flex;flex-wrap:wrap;align-items:center;gap:16px;position:sticky;top:0;background:var(--cp-surface);border-bottom:1px solid var(--cp-border);padding:16px 24px;z-index:1}
.reader-top h2{margin:0;font-size:18px;flex:1;min-width:0;overflow-wrap:anywhere}.reader-top a{font-size:11px}
#reader-body{padding:24px}#reader-body pre{white-space:pre-wrap;overflow-wrap:anywhere;font:12px/1.7 Consolas,"Courier New",Courier,monospace}
#reader-body h3{font-size:16px;margin-top:24px;border-top:1px solid var(--cp-border);padding-top:20px}
.run-card{border:1px solid var(--cp-border);border-radius:.625rem;padding:16px;margin:12px 0}
.run-card p{font-size:12px;color:var(--cp-text-muted)}.run-card strong{font-size:14px;font-weight:500}
.run-card .button{margin-right:8px}.run-card.review{border-left:2px solid var(--cp-accent)}
.gate-box{background:var(--cp-accent-soft);border:1px solid var(--cp-accent);border-radius:16px;padding:20px;margin-top:24px}
.prompt-field{min-height:300px}
.focus-mode .sidebar{display:none}.focus-mode .layout{grid-template-columns:1fr}.focus-mode .search-wrap{max-width:420px}
@media(max-width:1200px){.layout{grid-template-columns:210px minmax(0,1fr) 260px;gap:14px}.shell{padding:12px 16px 0}.metrics{gap:14px}.deck{grid-template-columns:1fr}.orbit-button{gap:4px}.orbit-button svg{width:16px;height:16px}.network-grid{grid-template-columns:1fr}}
@media(max-height:850px) and (min-width:901px){.left .panel:first-child .note{display:none}.module{padding:7px 0}.panel{padding-bottom:12px;margin-bottom:12px}textarea{height:88px;min-height:88px}.panel-heading{margin-bottom:10px}}
@media(max-width:900px){
 body{overflow:auto}.shell{padding:12px}.topbar{height:auto;min-height:72px;flex-wrap:wrap;padding:12px 0;gap:12px}.metrics{display:none}
 h1{font-size:21px}.top-actions{flex-wrap:wrap}.layout{height:auto;grid-template-columns:1fr;gap:12px}.central{order:-1;min-height:570px}
 .stage{height:500px;flex:none}.sidebar{overflow:visible;padding:16px 0}.department-list{max-height:280px;min-height:0}.deck{max-height:420px;grid-template-columns:repeat(2,minmax(0,1fr))}
 .left,.right{display:block}.left .department-list{max-height:280px}.right .deck{max-height:420px}
 .tools{padding-top:12px}.search-wrap{max-width:none;min-width:170px}.footer{height:auto;min-height:36px;flex-wrap:wrap}.scene-bottom{flex-wrap:wrap}
 .orbit-button{gap:4px}.department-row,.phase-row{min-height:44px}.network-grid{grid-template-columns:1fr}.skill-network{padding:12px}.network-heading{align-items:start}.network-heading h3{font-size:16px}
 .orbit{inset:62px 8px 66px;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;overflow:auto;align-content:start;pointer-events:auto}
 .orbit-button{position:static;transform:none;width:100%!important;height:60px}.orbit-label{font-size:12px}.core{top:auto;bottom:8px;width:120px;height:42px;transform:translateX(-50%);border-radius:.625rem}
 .network-heading .button{min-height:44px}.network-actions .button{min-height:44px}
 .top-actions .button{min-height:40px}.icon-button{width:36px;height:36px}.skill-name{min-height:44px}
 .focus-mode .central{min-height:calc(100dvh - 140px)}.focus-mode .stage{height:calc(100dvh - 240px);min-height:450px}
}
@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto}}
</style></head>
<body><main class="shell">
<header class="topbar"><div class="brand"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" aria-hidden="true"><path d="m12 2 9 5v10l-9 5-9-5V7zM3 7l9 5 9-5M12 12v10"/></svg><div><h1>HEADCOUNT <span>Skill OS</span></h1><div class="subtitle">PRIVATE WORKBENCH / LOCAL CATALOG</div></div></div>
 <div class="metrics"><div class="metric"><b>__TOTAL__</b><span>SKILLS</span></div><div class="metric"><b>__DEPTS__</b><span>DEPARTMENTS</span></div><div class="metric"><b>__SOURCES__</b><span>CITED AUTHORITIES</span></div></div>
 <div class="top-actions"><button class="button" id="guide">How to use</button><button class="button" id="focus" aria-pressed="false">Focus canvas</button><button class="button" id="theme">Light / dark</button></div>
</header>
<section class="layout">
 <aside class="sidebar left" aria-label="Workspace and departments">
  <section class="panel"><div class="panel-heading"><h2>Workspace</h2><span class="badge">LOCAL</span></div>
   <a class="module" href="./capability-atlas.html"><span><strong>Workflow studio</strong><small>Phases, artifacts, and review gates</small></span><span class="arrow">↗</span></a>
   <a class="module" href="./org-chart.html"><span><strong>Original explorer</strong><small>Orbital and searchable skill catalog</small></span><span class="arrow">↗</span></a>
   <a class="module" href="./department-map.html"><span><strong>Department map</strong><small>Zoomable department treemap</small></span><span class="arrow">↗</span></a>
   <p class="note">No connected inbox, calendar, or agent runtime. This workbench explores real skills and prepares prompts.</p>
  </section>
  <section class="panel"><div class="panel-heading"><h2>Departments</h2><button class="button" id="all-departments">All</button></div><div class="department-list" id="departments"></div></section>
  <section class="panel"><div class="panel-heading"><h2>Project brief</h2><span class="badge">EDITABLE</span></div><textarea id="brief" aria-label="Project brief"></textarea><p class="note">Prompts use this context. Nothing is saved or sent by this page.</p></section>
 </aside>
 <section class="central" aria-label="Interactive skill universe">
  <div class="tools"><div class="switch"><button class="button" id="globe-mode" aria-pressed="true">3D globe</button><button class="button" id="rings-mode" aria-pressed="false">2D rings</button><button class="button" id="motion" aria-pressed="true">Motion</button></div>
   <label class="search-wrap"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" aria-hidden="true"><circle cx="10" cy="10" r="6"/><path d="m15 15 6 6"/></svg><input id="search" type="search" placeholder="Search __TOTAL__ real skills..." aria-label="Search departments and skills"></label></div>
  <div class="stage" id="stage"><canvas id="universe" role="img" tabindex="0" aria-label="Rotating 3D skill globe. Drag to rotate, scroll or use plus and minus to zoom. Use the department buttons and skills deck for keyboard access."></canvas>
   <div class="orbit" id="orbit"></div><button class="core" id="ceo" aria-label="CEO: reset to the whole organization">CEO<small>HEADCOUNT</small></button>
   <section class="skill-network" id="skill-network" aria-label="Expanded named skills" hidden></section>
   <div class="hud"><div><div class="eyebrow" id="scene-title">Skill universe / 3D</div><p id="scene-detail">Drag to rotate / hover to hold / scroll to zoom</p></div><div><span class="badge" id="scene-count" role="status" aria-live="polite"></span></div></div>
   <div class="tooltip" id="tooltip" hidden></div><div class="empty" id="empty" hidden>No matching skills. Clear the search or reset the filters.</div>
  </div>
  <div class="scene-bottom"><span id="legend">Stars = real skills. Dotted shell = decorative.</span><div class="scene-actions"><div class="zoom"><button class="button" id="zoom-out" aria-label="Zoom out">−</button><button class="button" id="zoom-reset" aria-label="Reset zoom">1:1</button><button class="button" id="zoom-in" aria-label="Zoom in">+</button></div><button class="button" id="reviewers" aria-pressed="false">Reviewers</button><button class="button" id="workflow-lens" aria-pressed="false">Workflow lens</button></div></div>
 </section>
 <aside class="sidebar right" aria-label="Workflow and skills deck">
  <section class="panel"><div class="panel-heading"><h2>Use-case workflow</h2><button class="button" id="phase-details">Open phase</button></div><h3 class="case-title">Launch a B2B product.</h3><p class="note">A worked private-beta process. Explore stages; navigation is not execution or approval.</p><div class="phase-list" id="phases"></div><div class="gate-preview" id="phase-output"></div></section>
  <section class="panel"><div class="panel-heading"><h2>Skills deck</h2><button class="button" id="deck-scope" aria-pressed="false">All skills</button></div><p class="note" id="deck-context"></p><div class="deck" id="deck"></div></section>
 </aside>
</section>
<footer class="footer"><span>HEADCOUNT-LAM / SELF-CONTAINED / __TOTAL__ REAL SKILLS</span><span id="motion-status">Local catalog · no services connected</span><a href="__REPO_URL__" target="_blank" rel="noopener">Private repository / MIT</a></footer>
</main>
<dialog id="reader" aria-labelledby="reader-title"><div class="reader-top"><h2 id="reader-title"></h2><a id="reader-source" target="_blank" rel="noopener">Source</a><button class="button" id="reader-close">Close</button></div><div id="reader-body"></div></dialog>
<noscript>Enable JavaScript to explore. All skill instructions are also available in the plugins directory.</noscript>
<script>
const DEPARTMENTS=__DATA__, WORKFLOW=__WORKFLOW__, GLYPHS=__GLYPHS__;
const canvas=document.getElementById('universe'),ctx=canvas.getContext('2d'),stage=document.getElementById('stage'),reader=document.getElementById('reader'),search=document.getElementById('search');
function instructionSections(content){
 const titles=[];let fence='';
 for(const line of content.split('\n')){
  const marker=line.match(/^ {0,3}(`{3,}|~{3,})/);
  if(marker){if(!fence)fence=marker[1];else if(marker[1][0]===fence[0]&&marker[1].length>=fence.length)fence='';continue;}
  if(fence)continue;
  const heading=line.match(/^ {0,3}#{2,3}\s+(.+?)(?:\s+#+)?\s*$/);
  if(heading)titles.push(heading[1]);
 }return titles;
}
const SKILLS=DEPARTMENTS.flatMap((d,di)=>d.skills.map((s,si)=>({d,s,di,si,sections:instructionSections(s.content),key:`${d.slug}:${s.name}`})));
const skillIndex=new Map(SKILLS.map(item=>[item.key,item])), reduced=matchMedia('(prefers-reduced-motion: reduce)');
let mode=new URLSearchParams(location.search).get('view')==='rings'?'rings':'globe';
let selectedDepartment='',selectedSkill='',phaseIndex=1,deckAll=false,reviewerOnly=false,workflowLens=false;
let yaw=.32,pitch=-.24,zoom=1,userPaused=reduced.matches,motionOverride=false,held=false,drag=null,hovered='',frame=0,lastTime=0,frameCounter=0;
let width=1,height=1,palette={},projected=[],departmentProjected=[],ambient=[],hoveredDepartment='';
document.getElementById('brief').value=WORKFLOW.brief;
const readable=name=>name.split('-').map(w=>w[0].toUpperCase()+w.slice(1)).join(' ');
function el(tag,cls,text){const node=document.createElement(tag);if(cls)node.className=cls;if(text!==undefined)node.textContent=text;return node;}
function icon(path){
 const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.setAttribute('viewBox','0 0 24 24');svg.setAttribute('fill','none');svg.setAttribute('stroke','currentColor');svg.setAttribute('stroke-width','1.4');svg.setAttribute('aria-hidden','true');
 const p=document.createElementNS(svg.namespaceURI,'path');p.setAttribute('d',path);svg.append(p);return svg;
}
const ICONS={read:'M5 3h10l4 4v14H5zM15 3v5h4M8 12h8M8 16h8',prompt:'m8 5 11 7-11 7z',focus:'M8 3H3v5M16 3h5v5M3 16v5h5M21 16v5h-5M9 9h6v6H9z'};
function phaseTasks(phase){return phase.groups.flatMap(g=>g.tasks);}
function workflowKeys(){return new Set(phaseTasks(WORKFLOW.phases[phaseIndex]).map(t=>t.skill));}
function matches(item){
 const term=search.value.trim().toLowerCase();
 return (!selectedDepartment||item.d.slug===selectedDepartment)&&(!reviewerOnly||item.d.reviewer)&&(!workflowLens||workflowKeys().has(item.key))&&
  (!term||`${item.d.title} ${item.d.slug} ${item.d.exec} ${item.s.name} ${item.s.trigger} ${item.s.summary}`.toLowerCase().includes(term));
}
function visibleSkills(){return SKILLS.filter(matches);}
function selectedDeck(){
 const items=visibleSkills();
 return selectedDepartment||search.value.trim()||deckAll?items:items.filter(item=>workflowKeys().has(item.key));
}
function colors(){
 const css=getComputedStyle(document.documentElement);
 palette={text:css.getPropertyValue('--cp-text').trim(),muted:css.getPropertyValue('--cp-text-muted').trim(),accent:css.getPropertyValue('--cp-accent').trim(),border:css.getPropertyValue('--cp-border-strong').trim(),surface:css.getPropertyValue('--cp-surface').trim()};
}
function spherePoint(lat,angle,r=1){return{x:Math.cos(lat)*Math.cos(angle)*r,y:Math.sin(lat)*r,z:Math.cos(lat)*Math.sin(angle)*r};}
for(let row=1;row<44;row++){
 const lat=-Math.PI/2+row*Math.PI/44,columns=Math.max(8,Math.round(100*Math.cos(lat)));
 for(let i=0;i<columns;i++)ambient.push(spherePoint(lat,2*Math.PI*i/columns+row*.045));
}
function corePosition(item){
 const lat=Math.asin(1-2*(item.di+.5)/DEPARTMENTS.length),angle=item.di*2.399963;
 const center=spherePoint(lat,angle),t={x:-Math.sin(angle),y:0,z:Math.cos(angle)};
 const u={x:-Math.sin(lat)*Math.cos(angle),y:Math.cos(lat),z:-Math.sin(lat)*Math.sin(angle)};
 const spiral=item.si*2.399963,spread=Math.sqrt((item.si+.5)/item.d.skills.length)*.22,r=.34+.12*(item.si/item.d.skills.length);
 return{x:center.x*r+t.x*Math.cos(spiral)*spread+u.x*Math.sin(spiral)*spread,y:center.y*r+t.y*Math.cos(spiral)*spread+u.y*Math.sin(spiral)*spread,z:center.z*r+t.z*Math.cos(spiral)*spread+u.z*Math.sin(spiral)*spread};
}
const positions=new Map(SKILLS.map(item=>[item.key,corePosition(item)]));
function project(point,radius){
 const cy=Math.cos(yaw),sy=Math.sin(yaw),cp=Math.cos(pitch),sp=Math.sin(pitch);
 const x=point.x*cy+point.z*sy,z=point.z*cy-point.x*sy,y=point.y*cp-z*sp,depth=point.y*sp+z*cp,scale=3/(3-depth);
 return{x:width/2+x*radius*scale,y:height/2+y*radius*scale,z:depth,scale};
}
function dot(x,y,r,color,alpha=1){
 ctx.globalAlpha=alpha;ctx.fillStyle=color;ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);ctx.fill();
}
function line(x,y,tx,ty,alpha=.18,color=palette.border){
 ctx.globalAlpha=alpha;ctx.strokeStyle=color;ctx.lineWidth=.6;ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(tx,ty);ctx.stroke();
}
function background(){
 ctx.clearRect(0,0,width,height);ctx.strokeStyle=palette.border;ctx.lineWidth=.5;ctx.globalAlpha=.085;
 const size=26,stepX=size*1.5,stepY=Math.sqrt(3)*size;
 for(let col=-1;col<width/stepX+1;col++)for(let row=-1;row<height/stepY+1;row++){
  const x=col*stepX,y=row*stepY+(col%2)*stepY/2;
  ctx.beginPath();for(let n=0;n<6;n++){const a=n*Math.PI/3,px=x+Math.cos(a)*size,py=y+Math.sin(a)*size;if(n)ctx.lineTo(px,py);else ctx.moveTo(px,py);}ctx.closePath();ctx.stroke();
 }
}
function drawGlobe(items){
 const radius=Math.min(width,height)*.30*zoom,visible=new Set(items.map(i=>i.key)),keys=workflowKeys();
 const shell=ambient.map(p=>project(p,radius)).sort((a,b)=>a.z-b.z);
 for(const p of shell)dot(p.x,p.y,.55+p.scale*.55,palette.text,.08+Math.max(0,(p.z+1)/2)*.46);
 const stars=SKILLS.map(item=>({...project(positions.get(item.key),radius),item})).sort((a,b)=>a.z-b.z);
 for(const p of stars){
  const active=visible.has(p.item.key),accent=active&&(selectedDepartment||keys.has(p.item.key)||selectedSkill===p.item.key);
  const alpha=active?.65+(p.z+.6)*.2:.035,color=active?(accent?palette.text:palette.accent):palette.muted;
  if(active){ctx.shadowBlur=p.item.key===selectedSkill||p.item.key===hovered?14:5;ctx.shadowColor=palette.accent;}
  const r=(accent?2.5:1.9)*p.scale;dot(p.x,p.y,r,color,alpha);ctx.shadowBlur=0;
  if(active)projected.push({x:p.x,y:p.y,r,z:p.z,key:p.item.key});
 }
}
function ringLayout(){
 let start=-Math.PI/2;
 return DEPARTMENTS.map(d=>{const span=d.skills.length/SKILLS.length*Math.PI*2,result={d,start,span};start+=span;return result;});
}
function drawRings(items){
 const base=Math.min(width,height)*.30*zoom,visible=new Set(items.map(i=>i.key)),keys=workflowKeys();
 for(const sector of ringLayout()){
  const centerAngle=sector.start+sector.span/2,anchorR=base*.48,ax=width/2+Math.cos(centerAngle)*anchorR,ay=height/2+Math.sin(centerAngle)*anchorR;
  const selected=items.some(i=>i.d.slug===sector.d.slug);
  line(width/2,height/2,ax,ay,selected?.25:.035,palette.accent);
  ctx.globalAlpha=selected?.25:.025;ctx.strokeStyle=palette.accent;ctx.lineWidth=1;ctx.beginPath();ctx.arc(width/2,height/2,base,sector.start+.02,sector.start+sector.span-.02);ctx.stroke();
  dot(ax,ay,selected?5:3,palette.accent,selected?.8:.06);
  if(selected)departmentProjected.push({x:ax,y:ay,r:5,z:1,department:sector.d.slug});
  if(selectedDepartment===sector.d.slug||hoveredDepartment===sector.d.slug){
   ctx.globalAlpha=1;ctx.fillStyle=palette.text;ctx.font='11px "Segoe UI", Aptos, Calibri, sans-serif';ctx.textAlign='center';ctx.fillText(sector.d.title,ax,ay+18);
  }
  sector.d.skills.forEach((s,si)=>{
   const item=skillIndex.get(`${sector.d.slug}:${s.name}`),active=visible.has(item.key);
   const angle=sector.start+sector.span*(si+.5)/sector.d.skills.length,radius=base*(.78+(si%3)*.075);
   const x=width/2+Math.cos(angle)*radius,y=height/2+Math.sin(angle)*radius,highlight=active&&(keys.has(item.key)||selectedDepartment||selectedSkill===item.key);
   line(ax,ay,x,y,active?.2:.025);
   const r=highlight?3.7:2.5;dot(x,y,r,highlight?palette.text:palette.accent,active?.94:.04);
   if(active)projected.push({x,y,r,z:1,key:item.key});
  });
 }
}
function wantsMotion(){return mode==='globe'&&!userPaused&&!held&&!reader.open&&!document.hidden&&!stage.classList.contains('inspecting')&&visibleSkills().length>0;}
function paint(time=performance.now()){
 frame=0;const dt=Math.min(.05,lastTime?(time-lastTime)/1000:0);lastTime=time;
 if(wantsMotion())yaw+=dt*.12;
 projected=[];departmentProjected=[];background();const items=visibleSkills();if(mode==='globe')drawGlobe(items);else drawRings(items);
 if(width>500&&!stage.classList.contains('inspecting')){
  for(const button of document.querySelectorAll('.orbit-button:not([hidden])')){
   const members=projected.filter(p=>skillIndex.get(p.key).d.slug===button.dataset.department);if(!members.length)continue;
   const target=departmentProjected.find(p=>p.department===button.dataset.department)||{x:members.reduce((n,p)=>n+p.x,0)/members.length,y:members.reduce((n,p)=>n+p.y,0)/members.length};
   const x=parseFloat(button.style.left),y=parseFloat(button.style.top),edge=x+(x<width/2?1:-1)*parseFloat(button.style.width)/2;
   line(edge,y,target.x,target.y,.32,palette.accent);
  }
 }
 ctx.globalAlpha=1;frameCounter++;
 if(wantsMotion())frame=requestAnimationFrame(paint);
}
function refreshMotion(){
 if(frame)cancelAnimationFrame(frame);frame=0;lastTime=0;paint();
 const button=document.getElementById('motion');button.setAttribute('aria-pressed',String(!userPaused));button.textContent=userPaused?'Paused':'Motion';
 document.getElementById('motion-status').textContent=stage.classList.contains('inspecting')?'Named skills / overview motion held':mode==='rings'?'Static 2D membership map':reader.open?'Motion held / reader open':held?'Motion held / inspecting':userPaused?'Motion paused':'Rotating locally / no services connected';
}
function resize(){
 const rect=stage.getBoundingClientRect();width=Math.max(1,rect.width);height=Math.max(1,rect.height);
 const dpr=Math.min(2,devicePixelRatio||1);canvas.width=Math.round(width*dpr);canvas.height=Math.round(height*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);
 const buttons=[...document.querySelectorAll('.orbit-button:not([hidden])')],rows=Math.ceil(buttons.length/2),nodeWidth=Math.min(200,Math.max(150,width*.32));
 buttons.forEach((button,index)=>{
  const column=index<rows?0:1,row=index%rows;
  button.style.width=`${nodeWidth}px`;button.style.left=`${column?width-nodeWidth/2-4:nodeWidth/2+4}px`;
  button.style.top=`${rows===1?height/2:78+row*(height-120)/(rows-1)}px`;
 });
 refreshMotion();
}
function pick(x,y){
 return [...projected,...departmentProjected].map(p=>({...p,distance:Math.hypot(p.x-x,p.y-y)})).filter(p=>p.distance<=Math.max(7,p.r+4)).sort((a,b)=>a.distance-b.distance||b.z-a.z)[0];
}
function tooltip(point,x,y){
 const tip=document.getElementById('tooltip');tip.hidden=!point;if(!point){hovered='';hoveredDepartment='';return;}
 if(point.department){const d=DEPARTMENTS.find(d=>d.slug===point.department);hoveredDepartment=d.slug;hovered='';tip.replaceChildren(document.createTextNode(d.title),el('small','','Department / click to filter'));}
 else{const item=skillIndex.get(point.key);hovered=item.key;hoveredDepartment='';tip.replaceChildren(document.createTextNode(readable(item.s.name)),el('small','',`${item.d.title} / ${item.sections.length} sections / ${item.s.references.length} reference documents`));}
 tip.style.left=`${Math.max(4,Math.min(width-244,x+16))}px`;tip.style.top=`${Math.max(32,Math.min(height-72,y+12))}px`;
}
function setDepartment(slug){
 selectedDepartment=selectedDepartment===slug?'':slug;selectedSkill='';hovered='';document.getElementById('tooltip').hidden=true;renderPanels();
}
function renderDepartments(){
 const list=document.getElementById('departments'),orbit=document.getElementById('orbit');
 if(!list.children.length)DEPARTMENTS.forEach(d=>{
  const row=el('button','department-row');row.dataset.department=d.slug;row.append(icon(GLYPHS[d.slug]),el('span','label',d.title),el('span','count',d.skills.length));row.addEventListener('click',()=>setDepartment(d.slug));list.append(row);
  const button=el('button','orbit-button');button.dataset.department=d.slug;button.setAttribute('aria-label',`${d.title}, ${d.skills.length} skills. Expand named skills.`);button.append(icon(GLYPHS[d.slug]),el('span','orbit-label',d.title),el('span','count',d.skills.length));button.addEventListener('click',()=>setDepartment(d.slug));orbit.append(button);
 });
 for(const d of DEPARTMENTS){
  const count=SKILLS.filter(item=>item.d.slug===d.slug&&(!reviewerOnly||d.reviewer)&&(!workflowLens||workflowKeys().has(item.key))&&
   (!search.value.trim()||`${d.title} ${d.slug} ${d.exec} ${item.s.name} ${item.s.trigger} ${item.s.summary}`.toLowerCase().includes(search.value.trim().toLowerCase()))).length;
  for(const button of document.querySelectorAll(`[data-department="${d.slug}"]`)){
   button.setAttribute('aria-pressed',String(selectedDepartment===d.slug));button.hidden=!count;button.querySelector('.count').textContent=count;
  }
 }
}
function buttonAction(path,label,callback){
 const button=el('button','icon-button');button.title=label;button.setAttribute('aria-label',label);button.append(icon(path));button.addEventListener('click',callback);return button;
}
function renderDeck(){
 const deck=document.getElementById('deck');deck.replaceChildren();
 const items=selectedDeck(),phase=WORKFLOW.phases[phaseIndex];
 document.getElementById('deck-context').textContent=`${items.length} skills / ${selectedDepartment?DEPARTMENTS.find(d=>d.slug===selectedDepartment).title:search.value.trim()?'Search results':deckAll?'Full catalog':phase.title}`;
 for(const item of items){
  const card=el('article','skill-card'+(item.d.reviewer?' review':'')+(selectedSkill===item.key?' selected':''));card.dataset.skill=item.key;
  const name=el('button','skill-name',readable(item.s.name));name.addEventListener('click',()=>openSkill(item));
  card.append(el('span','eyebrow',item.d.slug),name,el('span','note',`${item.s.sources} sources${item.d.reviewer?' / Read-only review':''}`));
  const actions=el('div','card-actions');actions.append(
   buttonAction(ICONS.prompt,`Prepare prompt for ${item.key}`,()=>openPrompt(item)),
   buttonAction(ICONS.read,`Read ${item.key}`,()=>openSkill(item)),
   buttonAction(ICONS.focus,`Highlight ${item.key}`,()=>{selectedDepartment=item.d.slug;selectedSkill=item.key;renderPanels();document.querySelector(`#skill-network [data-skill="${item.key}"]`)?.scrollIntoView({block:'nearest'});})
  );card.append(actions);deck.append(card);
 }
 if(!items.length)deck.append(el('p','note','No matching skills in this view. Try All skills or clear the filters.'));
}
function renderPhases(){
 const list=document.getElementById('phases');list.replaceChildren();
 WORKFLOW.phases.forEach((phase,index)=>{
  const button=el('button','phase-row');button.dataset.phase=phase.id;button.setAttribute('aria-pressed',String(index===phaseIndex));
  button.append(el('span','number',String(index+1).padStart(2,'0')),el('span','label',phase.title),el('span','badge',index===phaseIndex?'Selected':`${phaseTasks(phase).length} steps`));
  button.addEventListener('click',()=>{phaseIndex=index;selectedDepartment='';selectedSkill='';deckAll=false;renderPanels();});list.append(button);
 });
 document.getElementById('phase-output').replaceChildren(el('span','eyebrow','Handoff artifact'),el('div','',WORKFLOW.phases[phaseIndex].output));
}
function renderPanels(){
 renderDepartments();renderPhases();renderDeck();
 renderNetwork();
 document.getElementById('globe-mode').setAttribute('aria-pressed',String(mode==='globe'));document.getElementById('rings-mode').setAttribute('aria-pressed',String(mode==='rings'));
 document.getElementById('deck-scope').setAttribute('aria-pressed',String(deckAll));document.getElementById('deck-scope').textContent=deckAll?'Phase skills':'All skills';
 document.getElementById('scene-title').textContent=selectedDepartment?DEPARTMENTS.find(d=>d.slug===selectedDepartment).title:mode==='globe'?'Skill universe / 3D':'Skill map / 2D rings';
 document.getElementById('scene-count').textContent=`${visibleSkills().length} / ${SKILLS.length} skills`;
 document.getElementById('scene-detail').textContent=selectedDepartment?'Named skills / select instructions or prepare a prompt':mode==='globe'?'Select a labeled department to expand its skills':'CEO → departments → named skills → instructions and embedded references';
 document.getElementById('legend').textContent=mode==='globe'?'Stars = real skills. Dotted shell = decorative. Department labels expand named skills.':'Department branches connect to real skills. Select a department to read named skills.';
 canvas.setAttribute('aria-label',mode==='globe'?'3D skill globe. Drag to rotate; plus, minus and arrow keys adjust the view. Use the skills deck for keyboard access.':'2D skill and reference rings. Click a skill to read it. Use the department buttons and skills deck for keyboard access.');
 document.getElementById('empty').hidden=visibleSkills().length>0;resize();
}
function renderNetwork(){
 const network=document.getElementById('skill-network'),items=visibleSkills();
 const inspecting=Boolean(selectedDepartment||search.value.trim()||reviewerOnly||workflowLens);
 document.querySelector('.zoom').hidden=inspecting&&items.length>0;
 stage.classList.toggle('inspecting',inspecting&&items.length>0);network.hidden=!inspecting||!items.length;network.replaceChildren();
 if(network.hidden)return;
 const title=selectedDepartment?DEPARTMENTS.find(d=>d.slug===selectedDepartment).title:search.value.trim()?'Search results':reviewerOnly?'Independent reviewers':WORKFLOW.phases[phaseIndex].title;
 const heading=el('header','network-heading'),text=el('div'),back=el('button','button','All departments');
 back.setAttribute('aria-label','Back to the whole organization');back.addEventListener('click',resetFilters);
 text.append(el('h3','',`CEO / ${title}`),el('p','',`${items.length} real skills. Read instructions or prepare a contextual prompt.`));heading.append(text,back);
 const grid=el('div','network-grid');network.append(heading,grid);
 for(const item of items){
  const node=el('article','network-node'+(selectedSkill===item.key?' selected':''));node.dataset.skill=item.key;
  const name=el('button','skill-name',readable(item.s.name));name.addEventListener('click',()=>openSkill(item));
  node.append(el('span','eyebrow',item.d.title+(item.d.reviewer?' / Read-only review':'')),name,el('p','',item.s.summary||item.s.trigger));
  const actions=el('div','network-actions'),read=el('button','button','Read instructions'),prompt=el('button','button','Prepare prompt');
  read.addEventListener('click',()=>openSkill(item));prompt.addEventListener('click',()=>openPrompt(item));actions.append(read,prompt);node.append(actions);grid.append(node);
 }
}
function dialog(title,url){
 document.getElementById('reader-title').textContent=title;const source=document.getElementById('reader-source');source.hidden=!url;if(url)source.href=url;
 const body=document.getElementById('reader-body');body.replaceChildren();if(!reader.open)reader.showModal();reader.scrollTop=0;refreshMotion();return body;
}
function openSkill(item){
 const body=dialog(`${item.d.title} / ${readable(item.s.name)}`,item.s.url);
 body.append(el('pre','',item.s.content));for(const ref of item.s.references)body.append(el('h3','',ref.title),el('pre','',ref.content));
}
function taskFor(item){
 const phase=WORKFLOW.phases[phaseIndex];
 for(let index=0;index<phase.groups.length;index++){const task=phase.groups[index].tasks.find(t=>t.skill===item.key);if(task)return{phase,task,index};}
 return null;
}
function promptText(item){
 const run=taskFor(item),inputs=run?[run.phase.input,...run.phase.groups.slice(0,run.index).flatMap(g=>g.tasks.map(t=>t.deliverable))]:[];
 return [
  `Use the ${item.key} skill.`,
  `Project brief:\n${document.getElementById('brief').value.trim()||'Not supplied. Ask for the missing context.'}`,
  run?`Approved inputs to attach:\n${inputs.map(t=>'- '+t).join('\n')}`:'Ask for the relevant input artifacts and constraints before proceeding.',
  run?`Task: ${run.task.mission}\nReturn: ${run.task.deliverable}`:`Scope the requested task using this skill's instructions; name unknowns and the evidence required.`,
  item.d.reviewer?'Review independently and read-only. Do not modify builder-owned outputs or approve your own fixes.':'Stay inside the approved scope. Establish an exclusive write surface before delegated changes.',
  run?`Human decision gate: ${run.phase.gate}`:'Stop for any required human approval.',
  'Read the skill instructions and relevant references. Do not invent interviews, measurements, approval, or passing test output. Do not contact customers, publish, deploy, or expose behavior without explicit approval.',
 ].join('\n\n');
}
function promptField(body,text){
 const field=el('textarea','prompt-field');field.id='prepared-prompt';field.value=text;field.readOnly=true;field.setAttribute('aria-label','Prepared prompt');
 const copy=el('button','button','Copy prompt');copy.id='copy-prompt';copy.addEventListener('click',()=>copyText(field.value,copy));body.append(field,copy);return field;
}
function openPrompt(item){
 const body=dialog(`${item.key} / Prepare prompt`,item.s.url);body.append(el('p','note','Install the department, attach the approved inputs, then paste this into your assistant. This page does not run it.'));
 body.append(el('pre','',`Claude Code:\n/plugin marketplace add eriic-builds/headcount-lam\n/plugin install ${item.d.slug}@headcount\n\nDirect invocation: /${item.key}\nElsewhere, name the skill in your request.`));promptField(body,promptText(item));
}
async function copyText(text,button){
 try{await navigator.clipboard.writeText(text);button.textContent='Copied';}
 catch{const body=dialog('Copy manually'),field=promptField(body,text);body.prepend(el('p','note','Clipboard access was denied. Select and copy the prompt manually.'));field.focus();field.select();}
}
function phasePrompt(phase){
 return [`Work through ${phase.title} for ${WORKFLOW.title}`,`Project brief:\n${document.getElementById('brief').value.trim()||'Not supplied.'}`,`Inputs: ${phase.input}`,
  'Run groups in order. Parallel tasks use the same approved input snapshot, separate outputs and exclusive write surfaces. Security and legal-risk reviews are read-only.',
  ...phase.groups.map((g,i)=>`Group ${i+1}: ${g.title}\n${g.tasks.map(t=>`${t.skill}: ${t.mission}\nReturn: ${t.deliverable}`).join('\n\n')}`),
  `Handoff: ${phase.output}`,`Human gate: ${phase.gate}`,'Do not invent evidence or proceed past required approvals. Browsing this workbench does not execute work.'].join('\n\n');
}
function openPhase(){
 const phase=WORKFLOW.phases[phaseIndex],body=dialog(`${String(phaseIndex+1).padStart(2,'0')} / ${phase.title}`);
 body.append(el('p','',phase.goal),el('h3','','Input artifacts'),el('p','',phase.input));
 const install=el('pre','', '/plugin marketplace add eriic-builds/headcount-lam\n'+[...new Set(phaseTasks(phase).map(t=>t.skill.split(':')[0]))].map(d=>`/plugin install ${d}@headcount`).join('\n'));body.append(install);
 phase.groups.forEach((group,index)=>{
  body.append(el('h3','',`${index+1} / ${group.title}${group.tasks.length>1?' · Parallel':''}`));
  group.tasks.forEach(task=>{
   const item=skillIndex.get(task.skill),card=el('section','run-card'+(item.d.reviewer?' review':''));card.dataset.task=task.skill;
   card.append(el('strong','',task.skill),el('p','',task.mission),el('p','',`Handoff: ${task.deliverable}`));
   const read=el('button','button','Instructions'),prompt=el('button','button','Prepare prompt');read.addEventListener('click',()=>openSkill(item));prompt.addEventListener('click',()=>openPrompt(item));card.append(read,prompt);body.append(card);
  });
 });
 body.append(el('h3','','Output artifact'),el('p','',phase.output));
 const gate=el('section','gate-box');gate.id='human-gate';gate.append(el('strong','','Human decision gate'),el('p','',phase.gate));body.append(gate,el('h3','','What works'),el('p','',phase.works),el('h3','','What breaks the process'),el('p','',phase.pitfall));
 const copy=el('button','button','Copy complete phase brief');copy.id='copy-phase';copy.addEventListener('click',()=>copyText(phasePrompt(phase),copy));body.append(copy,el('p','note','This complete brief includes every task, even when the canvas or deck is filtered. Navigation does not approve the gate.'));
}
function openGuide(){
 const body=dialog('How to use Headcount Skill OS','__REPO_URL__/blob/main/docs/GETTING-STARTED.md');
 const sections=[
  ['Explore the real organization','Department names stay visible in both views. Globe stars and ring branches represent real skills; the large dotted globe shell is decorative. Select a department to replace the overview with readable, named skills. Each skill has instruction and prompt buttons; its reader includes actual Markdown sections and embedded reference documents. Use All departments to return. Switching between 3D globe and 2D rings returns to the whole organization and clears diagram filters, not your project brief or phase. Hover holds the globe still; drag rotates it; scroll or + / − zooms. All labeled controls support keyboard access.'],
  ['Use a workflow lens','Choose a launch phase to see its recommended skills. Workflow lens restricts the universe to that phase. Department, search and reviewer filters narrow the view. All skills switches the deck to the entire matching catalog. Open phase shows ordered groups, handoff artifacts and human gates.'],
  ['Prepare, then run in your assistant','Edit the project brief. Open a skill to read its exact instructions. The triangle button prepares a prompt, it does not execute it. Authenticate Git for this private repository, install only the phase departments in Claude Code, and attach the input artifacts. In other assistants, use their plugin setup and name the skill in your request.'],
  ['Keep evidence and approval explicit','Groups run in order. Parallel work needs stable inputs, separate outputs and non-overlapping write surfaces. Security and legal-risk reviews are independent and read-only. Resolve blockers and obtain human approval before rollout. There is no connected email, calendar, scheduler or agent runtime, and no simulated completion status.'],
  ['Best workflow fit',WORKFLOW.fit],['Use less process when',WORKFLOW.avoid],
 ];
 for(const [title,text] of sections)body.append(el('h3','',title),el('p','',text));
}
function resetFilters(){
 selectedDepartment='';selectedSkill='';search.value='';reviewerOnly=false;workflowLens=false;hovered='';document.getElementById('reviewers').setAttribute('aria-pressed','false');document.getElementById('workflow-lens').setAttribute('aria-pressed','false');tooltip();renderPanels();
}
function setMode(next){mode=next;resetFilters();}
document.getElementById('globe-mode').addEventListener('click',()=>setMode('globe'));
document.getElementById('rings-mode').addEventListener('click',()=>setMode('rings'));
document.getElementById('motion').addEventListener('click',()=>{motionOverride=true;userPaused=!userPaused;refreshMotion();});
document.getElementById('theme').addEventListener('click',()=>{document.documentElement.dataset.theme=document.documentElement.dataset.theme==='dark'?'light':'dark';colors();refreshMotion();});
document.getElementById('focus').addEventListener('click',e=>{const on=document.body.classList.toggle('focus-mode');e.currentTarget.setAttribute('aria-pressed',String(on));e.currentTarget.textContent=on?'Restore panels':'Focus canvas';});
document.getElementById('ceo').addEventListener('click',resetFilters);document.getElementById('all-departments').addEventListener('click',resetFilters);
document.getElementById('reviewers').addEventListener('click',e=>{reviewerOnly=!reviewerOnly;if(reviewerOnly&&selectedDepartment&&!DEPARTMENTS.find(d=>d.slug===selectedDepartment).reviewer)selectedDepartment='';e.currentTarget.setAttribute('aria-pressed',String(reviewerOnly));renderPanels();});
document.getElementById('workflow-lens').addEventListener('click',e=>{workflowLens=!workflowLens;selectedDepartment='';e.currentTarget.setAttribute('aria-pressed',String(workflowLens));renderPanels();});
document.getElementById('deck-scope').addEventListener('click',()=>{deckAll=!deckAll;renderPanels();});
document.getElementById('phase-details').addEventListener('click',openPhase);document.getElementById('guide').addEventListener('click',openGuide);
document.getElementById('reader-close').addEventListener('click',()=>reader.close());reader.addEventListener('close',refreshMotion);
search.addEventListener('input',()=>{hovered='';tooltip();renderPanels();});document.addEventListener('visibilitychange',refreshMotion);
reduced.addEventListener('change',()=>{if(!motionOverride)userPaused=reduced.matches;refreshMotion();});
function changeZoom(value){zoom=Math.max(.65,Math.min(1.4,value));document.getElementById('zoom-reset').textContent=zoom===1?'1:1':`${Math.round(zoom*100)}%`;refreshMotion();}
document.getElementById('zoom-in').addEventListener('click',()=>changeZoom(zoom+.1));document.getElementById('zoom-out').addEventListener('click',()=>changeZoom(zoom-.1));document.getElementById('zoom-reset').addEventListener('click',()=>changeZoom(1));
canvas.addEventListener('pointerenter',()=>{held=true;refreshMotion();});canvas.addEventListener('pointerleave',()=>{if(!drag){held=false;tooltip();refreshMotion();}});
canvas.addEventListener('pointerdown',e=>{if(e.button!==0)return;drag={x:e.clientX,y:e.clientY,yaw,pitch,moved:false};held=true;canvas.setPointerCapture(e.pointerId);refreshMotion();});
canvas.addEventListener('pointermove',e=>{
 const rect=canvas.getBoundingClientRect(),x=e.clientX-rect.left,y=e.clientY-rect.top;
 if(drag){const dx=e.clientX-drag.x,dy=e.clientY-drag.y;if(Math.hypot(dx,dy)>5)drag.moved=true;if(mode==='globe'){yaw=drag.yaw+dx*.008;pitch=Math.max(-1.2,Math.min(1.2,drag.pitch+dy*.008));tooltip();}refreshMotion();}
 else{tooltip(pick(x,y),x,y);refreshMotion();}
});
function finishPointer(e,canceled=false){
 if(!drag)return;const moved=drag.moved;drag=null;if(canvas.hasPointerCapture(e.pointerId))canvas.releasePointerCapture(e.pointerId);
 const rect=canvas.getBoundingClientRect(),inside=e.clientX>=rect.left&&e.clientX<=rect.right&&e.clientY>=rect.top&&e.clientY<=rect.bottom;held=inside&&e.pointerType!=='touch';
 if(!moved&&!canceled){const hit=pick(e.clientX-rect.left,e.clientY-rect.top);if(hit){if(hit.department)setDepartment(hit.department);else openSkill(skillIndex.get(hit.key));}}refreshMotion();
}
canvas.addEventListener('pointerup',e=>finishPointer(e));canvas.addEventListener('pointercancel',e=>finishPointer(e,true));
canvas.addEventListener('wheel',e=>{e.preventDefault();changeZoom(zoom+(e.deltaY<0?.06:-.06));},{passive:false});
canvas.addEventListener('focus',()=>{held=true;refreshMotion();});canvas.addEventListener('blur',()=>{held=false;refreshMotion();});
canvas.addEventListener('keydown',e=>{
 if(e.key==='+'||e.key==='='){e.preventDefault();changeZoom(zoom+.1);}else if(e.key==='-'){e.preventDefault();changeZoom(zoom-.1);}
 else if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();yaw+=e.key==='ArrowLeft'?-.12:.12;refreshMotion();}
 else if(e.key==='Escape'){resetFilters();changeZoom(1);}
});
colors();renderPanels();new ResizeObserver(resize).observe(stage);
</script></body></html>
"""


def render():
    spec = importlib.util.spec_from_file_location("org_chart", ROOT / "scripts" / "build-org-chart.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    departments, _, sources = module.collect()
    validate_workflow(departments)
    html = TEMPLATE
    for key, value in {
        "__NAME__": NAME, "__REPO_URL__": REPO_URL,
        "__THEME_SCRIPT__": THEME_SCRIPT, "__THEME_CSS__": THEME_CSS,
        "__DATA__": json.dumps(departments, ensure_ascii=False).replace("<", "\\u003c"),
        "__WORKFLOW__": json.dumps(WORKFLOW, ensure_ascii=False).replace("<", "\\u003c"),
        "__GLYPHS__": json.dumps(module.GLYPHS),
        "__TOTAL__": str(sum(len(d["skills"]) for d in departments)),
        "__DEPTS__": str(len(departments)), "__SOURCES__": str(sources),
    }.items():
        html = html.replace(key, value)
    return html


def main():
    html = render()
    if "--check" in sys.argv:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != html:
            print("Headcount Skill OS is stale")
            return 1
        print("Headcount Skill OS is current")
        return 0
    OUT.write_text(html, encoding="utf-8")
    print("Headcount Skill OS regenerated")
    if "--html" not in sys.argv:
        browser = find_chromium()
        if not browser:
            print("Set HEADCOUNT_BROWSER to render the Skill OS previews.")
            return 1
        for theme, path in PREVIEWS.items():
            kb = screenshot(browser, OUT, path, 1920, 1120, theme)
            print(f"{path.name}: {kb} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
