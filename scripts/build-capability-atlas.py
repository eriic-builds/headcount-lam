#!/usr/bin/env python3
"""Generate the offline capability constellation from the shared skill catalog."""
import importlib.util
import json
from pathlib import Path
import sys

from site_config import NAME, REPO_URL, THEME_CSS, THEME_SCRIPT, find_chromium, screenshot

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "capability-atlas.html"
PREVIEW = ROOT / "docs" / "assets" / "capability-atlas.png"

TEMPLATE = r"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__NAME__ | Capability atlas</title>
__THEME_SCRIPT__
<style>
__THEME_CSS__
*{box-sizing:border-box}
body{margin:0;background:var(--cp-bg);color:var(--cp-text);font:14px/1.5 "Segoe UI",Aptos,Calibri,-apple-system,BlinkMacSystemFont,sans-serif}
button,input{font:inherit}button{cursor:pointer}a{color:var(--cp-link)}
button:focus-visible,a:focus-visible,input:focus-visible,[role=button]:focus-visible{outline:3px solid var(--cp-accent);outline-offset:4px}
.shell{max-width:1920px;margin:auto;padding:24px 40px}
.topbar{display:flex;align-items:center;justify-content:space-between;gap:20px;border-bottom:1px solid var(--cp-border);padding-bottom:20px}
.wordmark{font-size:18px;font-weight:700;letter-spacing:-.04em;display:flex;align-items:center;gap:12px}
.brand{width:26px;height:26px;color:var(--cp-accent)}
.mono,.kicker,.number,.stage-note,.tag{font:11px/1.5 Consolas,"Courier New",Courier,monospace;letter-spacing:.08em;text-transform:uppercase}
.toplinks{display:flex;align-items:center;gap:20px;font-size:12px}
.toplinks a{color:var(--cp-text-muted);text-decoration:none}
.text-button{border:0;background:none;color:var(--cp-text-muted);padding:8px 0}
.text-button:hover,.toplinks a:hover{color:var(--cp-accent)}
.intro{display:flex;align-items:flex-end;justify-content:space-between;gap:32px;padding:32px 0 28px}
.kicker{color:var(--cp-accent);display:flex;align-items:center;gap:12px}
.kicker:before{content:"";width:28px;height:1px;background:var(--cp-accent)}
h1{font-size:clamp(40px,4.5vw,76px);line-height:1.03;font-weight:500;letter-spacing:-.065em;margin:12px 0 0}
h1 em{font-style:normal;color:var(--cp-accent)}
.intro-copy{max-width:340px;color:var(--cp-text-muted);font-size:14px;margin:0 0 4px}
.workspace{display:grid;grid-template-columns:minmax(0,1fr) 300px;border-top:1px solid var(--cp-border);border-bottom:1px solid var(--cp-border)}
.scene{min-width:0;position:relative}
.controls{display:flex;align-items:center;gap:12px;padding:16px 20px 16px 0;flex-wrap:wrap}
.search{flex:1;min-width:170px;position:relative}
.search svg{position:absolute;left:12px;top:13px;width:16px;height:16px;color:var(--cp-text-muted)}
input{width:100%;padding:10px 12px 10px 38px;background:var(--cp-bg-elevated);color:var(--cp-text);border:1px solid var(--cp-border);border-radius:.625rem;font-size:12px}
input::placeholder{color:var(--cp-text-muted)}
.pill{background:var(--cp-bg-elevated);border:1px solid var(--cp-border);color:var(--cp-text-muted);border-radius:.625rem;padding:10px 12px;font-size:12px}
.pill:hover,.pill[aria-pressed=true]{color:var(--cp-accent);border-color:var(--cp-accent);background:var(--cp-accent-soft)}
.scene-top{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:0 20px 0 0;color:var(--cp-text-muted)}
#ancestry{color:var(--cp-text);border:0;background:none;padding:8px 0;font-size:12px}
#ancestry span{color:var(--cp-accent)}
.canvas{overflow:hidden;position:relative;background:radial-gradient(ellipse at center,var(--cp-accent-soft),var(--cp-bg) 65%)}
#atlas{display:block;width:100%;height:clamp(510px,calc(100vh - 500px),820px)}
#atlas .guide{fill:none;stroke:var(--cp-border);stroke-width:1}
#atlas .spine{fill:none;stroke:var(--cp-border-strong);stroke-width:1;opacity:.5}
#atlas .pulse{fill:none;stroke:var(--cp-accent);stroke-width:1.5;stroke-dasharray:3 90;opacity:.5;animation:flow 12s linear infinite}
#atlas .branch{fill:none;stroke:var(--cp-border-strong);stroke-width:1;opacity:.65}
#atlas .petal{fill:var(--cp-accent-soft);stroke:var(--cp-border);stroke-width:1}
#atlas .satellite{fill:var(--cp-surface);stroke:var(--cp-accent);stroke-width:1.5}
#atlas .hub{fill:var(--cp-surface);stroke:var(--cp-accent);stroke-width:1.5}
#atlas .halo{fill:none;stroke:var(--cp-accent);stroke-width:1;opacity:.3}
#atlas text{fill:var(--cp-text);font-family:"Segoe UI",Aptos,Calibri,sans-serif;pointer-events:none}
#atlas .hub-title{font-size:15px;font-weight:600;text-anchor:middle}
#atlas .hub-sub{font:10px Consolas,"Courier New",monospace;fill:var(--cp-text-muted);text-anchor:middle;letter-spacing:2px}
#atlas .department-title{font-size:19px;font-weight:500;letter-spacing:-.4px}
#atlas .department-meta{font:11px Consolas,"Courier New",monospace;fill:var(--cp-text-muted);letter-spacing:.5px}
#atlas .hit{fill:var(--cp-bg);fill-opacity:0;stroke:none}
#atlas .cluster{cursor:pointer}
#atlas .cluster,#atlas .skill-node{animation:reveal .5s ease-out both;animation-delay:var(--delay,0ms)}
#atlas .cluster:hover .petal,#atlas .cluster:focus-visible .petal{stroke:var(--cp-accent);fill:var(--cp-highlight)}
#atlas .cluster:hover .department-title,#atlas .cluster:focus-visible .department-title{fill:var(--cp-accent)}
#atlas .skill-label{font-size:16px;font-weight:500}
#atlas .skill-card{fill:var(--cp-surface);stroke:var(--cp-border)}
#atlas .skill-node:hover .skill-card,#atlas .skill-node:focus-visible .skill-card{stroke:var(--cp-accent);fill:var(--cp-accent-soft)}
#atlas .skill-node{cursor:pointer}
.stage-footer{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:12px 20px 20px 0;color:var(--cp-text-muted)}
.key{display:flex;gap:14px;font-size:11px}.key span{display:flex;align-items:center;gap:6px}
.key i{width:6px;height:6px;border:1px solid var(--cp-accent);border-radius:50%}
.key .review{border-radius:0;transform:rotate(45deg)}
.inspector{border-left:1px solid var(--cp-border);padding:24px 0 20px 24px;display:flex;flex-direction:column;min-width:0}
.inspector .kicker{font-size:10px}.inspector .kicker:before{width:16px}
#panel-title{font-size:30px;line-height:1.12;letter-spacing:-.04em;margin:14px 0 12px;font-weight:500}
#panel-copy{font-size:12px;color:var(--cp-text-muted);margin:0 0 20px}
.statistics{display:flex;gap:24px;padding:16px 0;border-top:1px solid var(--cp-border);border-bottom:1px solid var(--cp-border);margin-bottom:16px}
.statistics strong{font-size:28px;font-weight:400;letter-spacing:-.05em;display:block}
.statistics span{font-size:10px;color:var(--cp-text-muted)}
.list-heading{display:flex;align-items:center;justify-content:space-between;color:var(--cp-text-muted);margin:0 0 8px}
#directory{max-height:clamp(220px,calc(100vh - 800px),440px);overflow:auto;scrollbar-width:thin;scrollbar-color:var(--cp-border-strong) var(--cp-bg)}
.directory-button{width:100%;min-height:48px;border:0;border-bottom:1px solid var(--cp-border);background:none;color:var(--cp-text);text-align:left;padding:12px 4px;display:flex;align-items:center;gap:10px;font-size:12px}
.directory-button:hover,.directory-button:focus-visible{background:var(--cp-accent-soft);color:var(--cp-accent)}
.directory-button .number{color:var(--cp-text-muted);width:20px;flex:none;font-size:10px}
.directory-button .label{flex:1}
.directory-button .count{color:var(--cp-accent);font:11px Consolas,"Courier New",monospace}
.inspector-note{font-size:11px;color:var(--cp-text-muted);border-top:1px solid var(--cp-border);padding-top:16px;margin-top:auto}
.bottom{display:flex;justify-content:space-between;gap:16px;padding-top:16px;font-size:11px;color:var(--cp-text-muted)}
.bottom a{color:var(--cp-text-muted)}
.empty{fill:var(--cp-text-muted);font-size:20px;text-anchor:middle}
dialog{width:min(880px,calc(100% - 32px));max-height:90vh;padding:0;background:var(--cp-surface);color:var(--cp-text);border:1px solid var(--cp-border);border-radius:16px}
dialog::backdrop{background:var(--cp-overlay)}
.reader-top{display:flex;align-items:center;gap:16px;position:sticky;top:0;padding:16px 24px;background:var(--cp-surface);border-bottom:1px solid var(--cp-border)}
.reader-top h2{font-size:18px;flex:1;margin:0}.reader-top a{font-size:12px}
#reader-content{padding:24px}
#reader-content pre{white-space:pre-wrap;overflow-wrap:anywhere;font:13px/1.7 Consolas,"Courier New",Courier,monospace}
#reader-content h3{border-top:1px solid var(--cp-border);padding-top:20px}
.paused #atlas .pulse{animation-play-state:paused}
.immersive .intro,.immersive .topbar,.immersive .bottom{display:none}
.immersive .workspace{border-top:0}
.immersive #atlas{height:calc(100vh - 184px)}
.immersive #directory{max-height:calc(100vh - 480px)}
@keyframes flow{to{stroke-dashoffset:-372}}
@keyframes reveal{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:translateY(0)}}
@media(prefers-reduced-motion:reduce){.pulse,.cluster,.skill-node{animation:none!important}}
@media(max-width:1100px){.shell{padding:20px 24px}.workspace{grid-template-columns:minmax(0,1fr) 260px}.inspector{padding-left:20px}.intro-copy{max-width:270px}}
@media(max-width:760px){
 .shell{padding:16px}.toplinks{gap:12px}.toplinks a{display:none}.intro{display:block;padding:24px 0}.intro-copy{margin:20px 0 0;max-width:100%}
 .workspace{grid-template-columns:1fr}.inspector{border-left:0;border-top:1px solid var(--cp-border);padding:24px 0}.controls{padding-right:0;gap:8px}
 .canvas{overflow:auto}#atlas{width:760px;height:549px}.stage-note{font-size:9px}.stage-footer{padding-right:0}
 .bottom{flex-wrap:wrap}#directory{max-height:360px}.scene-top{padding-right:0}
}
</style></head>
<body><main class="shell">
<div class="topbar">
 <div class="wordmark"><svg class="brand" viewBox="0 0 32 32" fill="none" stroke="currentColor" aria-hidden="true"><circle cx="16" cy="16" r="4"/><circle cx="16" cy="16" r="12"/><path d="M16 0v8m0 16v8M0 16h8m16 0h8"/></svg>headcount<span class="mono">/ LAM</span></div>
 <nav class="toplinks" aria-label="Other views"><a href="./org-chart.html">Orbit</a><a href="./department-map.html">Treemap</a><button class="text-button" id="theme">Light / dark</button></nav>
</div>
<header class="intro"><div><div class="kicker">Capability atlas / 01</div><h1>Many minds.<br><em>One organization.</em></h1></div>
 <p class="intro-copy">A living map of specialist intelligence.<br>Trace the lines from leadership to departments to the skills that make things happen.</p></header>
<section class="workspace" aria-label="Interactive organization">
 <div class="scene">
  <div class="controls"><label class="search"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" aria-hidden="true"><circle cx="10" cy="10" r="6"/><path d="m15 15 6 6"/></svg><input id="search" type="search" placeholder="Find a skill, team, or problem" aria-label="Search skills and departments"></label>
   <button class="pill" id="reviewers" aria-pressed="false">Reviewers</button><button class="pill" id="motion" aria-pressed="false">Pause flow</button><button class="pill" id="expand" aria-pressed="false">Expand</button><button class="pill" id="reset">Reset</button></div>
  <div class="scene-top"><button id="ancestry" aria-label="Return to CEO overview">CEO <span>/ Organization</span></button><span class="stage-note" id="status" role="status" aria-live="polite"></span></div>
  <div class="canvas"><svg id="atlas" viewBox="0 0 1440 1040" role="group" aria-label="CEO, department clusters and their skills"></svg></div>
  <div class="stage-footer"><div class="key"><span><i></i>Specialist</span><span><i class="review"></i>Independent reviewer</span></div><span class="stage-note" id="hint">Select a cluster to unfold its skills</span></div>
 </div>
 <aside class="inspector" aria-label="Department and skill directory">
  <div class="kicker" id="panel-kicker">Organization index</div><h2 id="panel-title">Intelligence,<br>connected.</h2>
  <p id="panel-copy">Sixteen departments. One shared purpose. Follow a connection to discover the specialists behind each team.</p>
  <div class="statistics"><div><strong id="stat-skills"></strong><span>SKILLS IN VIEW</span></div><div><strong id="stat-depts"></strong><span>DEPARTMENTS</span></div></div>
  <div class="list-heading"><span class="mono" id="directory-heading">Explore departments</span><span class="mono">↗</span></div>
  <div id="directory"></div><p class="inspector-note">From the big picture to the working details.<br>Open a specialist for its instructions and cited references. Everything runs offline.</p>
 </aside>
</section>
<footer class="bottom"><span>HEADCOUNT / CAPABILITY ATLAS</span><span>__SOURCES__ cited sources · No server. No tracking.</span><a href="__REPO_URL__" target="_blank" rel="noopener">Private repository / MIT</a></footer>
</main>
<dialog id="reader" aria-labelledby="reader-title"><div class="reader-top"><h2 id="reader-title"></h2><a id="reader-source" target="_blank" rel="noopener">Source</a><button id="reader-close" class="pill">Close</button></div><div id="reader-content"></div></dialog>
<noscript>Enable JavaScript to explore. Instructions are also available in the plugins directory.</noscript>
<script>
const DEPARTMENTS=__DATA__;
const svg=document.getElementById('atlas'), search=document.getElementById('search'), reviewers=document.getElementById('reviewers'), reader=document.getElementById('reader');
let selected='', paused=false;
const readable=name=>name.split('-').map(w=>w[0].toUpperCase()+w.slice(1)).join(' ');
function node(tag,attrs={},text){
 const el=document.createElementNS('http://www.w3.org/2000/svg',tag);
 for(const [key,value] of Object.entries(attrs))el.setAttribute(key,value);
 if(text!==undefined)el.textContent=text;
 return el;
}
function activate(el,callback){
 el.setAttribute('role','button');el.setAttribute('tabindex','0');
 el.addEventListener('click',callback);
 el.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();callback();}});
}
function matching(d){
 const term=search.value.trim().toLowerCase();
 const team=!term||`${d.title} ${d.slug} ${d.exec}`.toLowerCase().includes(term);
 return d.skills.filter(s=>team||`${s.name} ${s.trigger} ${s.summary}`.toLowerCase().includes(term));
}
function connection(x,y,tx,ty,cls='spine'){
 return node('path',{class:cls,d:`M${x},${y} C${x+(tx-x)*.55},${y} ${tx},${ty-(ty-y)*.35} ${tx},${ty}`});
}
function wrapped(parent,text,x,y,width,attrs={}){
 const words=text.split(' '),lines=[''];
 for(const word of words){let last=lines.length-1;if((lines[last]+word).length>width&&lines[last])lines.push('');lines[lines.length-1]+=word+' ';}
 const el=node('text',{x,y,...attrs});
 lines.forEach((line,i)=>el.append(node('tspan',{x,dy:i?22:0},line.trim())));
 parent.append(el);return lines.length;
}
function hub(title,subtitle,back){
 const g=node('g',{class:'core','aria-label':back?'CEO: return to overview':title});
 g.append(node('circle',{cx:720,cy:520,r:110,class:'halo'}),node('circle',{cx:720,cy:520,r:94,class:'halo'}),node('circle',{cx:720,cy:520,r:78,class:'hub'}));
 const lines=wrapped(g,title,720,515,18,{class:'hub-title'});
 g.append(node('text',{x:720,y:515+(lines-1)*22+24,class:'hub-sub'},subtitle));
 if(back)activate(g,()=>choose(''));svg.append(g);
}
function overview(items){
 svg.append(node('ellipse',{cx:720,cy:520,rx:430,ry:395,class:'guide','stroke-dasharray':'2 10'}));
 svg.append(node('ellipse',{cx:720,cy:520,rx:220,ry:230,class:'guide'}));
 for(const {d,skills} of items){
  const index=DEPARTMENTS.indexOf(d),side=index<8?-1:1,row=index%8;
  const y=90+row*122,dy=y-520,x=720+side*(300+110*Math.sqrt(Math.max(0,1-(dy/470)**2)));
  const group=node('g',{class:'cluster','data-department':d.slug,'aria-label':`${d.title}, ${skills.length} skills. Explore department.`});
  group.style.setProperty('--delay',`${row*30}ms`);
  svg.append(connection(720,520,x,y),connection(720,520,x,y,'pulse'));
  const radius=50+Math.sqrt(skills.length)*6,height=radius*.62;
  group.append(node('path',{class:'petal',d:`M${x-radius},${y} C${x-radius},${y-height*1.4} ${x+radius*.4},${y-height*1.3} ${x+radius},${y-height*.3} C${x+radius*1.3},${y+height*.9} ${x-radius*.5},${y+height*1.4} ${x-radius},${y}Z`}));
  skills.forEach((s,i)=>{
   const angle=i*2.399963,rad=16+Math.sqrt(i)*9;
   const sx=x+Math.cos(angle)*rad,sy=y+Math.sin(angle)*rad*.7;
   group.append(connection(x,y,sx,sy,'branch'));
   const mark=d.reviewer?node('rect',{x:sx-3.5,y:sy-3.5,width:7,height:7,transform:`rotate(45 ${sx} ${sy})`,class:'satellite'}):node('circle',{cx:sx,cy:sy,r:3.8,class:'satellite'});
   mark.dataset.skill=s.name;mark.append(node('title',{},readable(s.name)));group.append(mark);
  });
  group.append(node('circle',{cx:x,cy:y,r:9,class:'hub'}));
  const lx=side<0?32:1190,edge=side<0?245:1180;
  group.append(node('path',{class:'branch',d:`M${x+side*78},${y} L${edge},${y}`}));
  const lines=wrapped(group,d.title,lx,y-9,23,{class:'department-title'});
  group.append(node('text',{x:lx,y:y+14+(lines-1)*22,class:'department-meta'},`${String(index+1).padStart(2,'0')} / ${skills.length} SKILLS${d.reviewer?' / REVIEW':''}`));
  group.append(node('rect',{x:side<0?24:x-90,y:y-56,width:side<0?x+70:1416-x+90,height:112,rx:16,class:'hit'}));
  activate(group,()=>choose(d.slug));svg.append(group);
 }
 hub('CEO','ORCHESTRATOR',false);
}
function focus(d,skills){
 const leftCount=Math.ceil(skills.length/2);
 skills.forEach((s,i)=>{
  const side=i<leftCount?-1:1,row=i<leftCount?i:i-leftCount,count=side<0?leftCount:skills.length-leftCount;
  const y=count===1?520:110+row*820/(count-1),x=side<0?40:1010,width=390,end=side<0?x+width:x;
  svg.append(connection(720,520,end,y,'spine'),connection(720,520,end,y,'pulse'));
  const g=node('g',{class:'skill-node','data-skill':s.name,'aria-label':`${readable(s.name)}. Read instructions.`});
  g.style.setProperty('--delay',`${row*20}ms`);
  g.append(node('rect',{x,y:y-32,width,height:64,rx:12,class:'skill-card'}));
  g.append(node('circle',{cx:side<0?end-16:end+16,cy:y,r:4,class:'satellite'}));
  const lines=wrapped(g,readable(s.name),x+28,y-5,35,{class:'skill-label'});
  if(lines===1)g.append(node('text',{x:x+28,y:y+17,class:'department-meta'},`${s.sources} CITED SOURCES / READ SKILL`));
  activate(g,()=>openSkill(d,s));svg.append(g);
 });
 hub(d.title,d.exec,true);
}
function choose(slug){selected=slug;render();document.getElementById('ancestry').focus({preventScroll:true});}
function openSkill(d,s){
 document.getElementById('reader-title').textContent=`${d.title} / ${readable(s.name)}`;
 document.getElementById('reader-source').href=s.url;
 const content=document.getElementById('reader-content');content.replaceChildren();
 const pre=document.createElement('pre');pre.textContent=s.content;content.append(pre);
 for(const ref of s.references){const h=document.createElement('h3'),p=document.createElement('pre');h.textContent=ref.title;p.textContent=ref.content;content.append(h,p);}
 reader.showModal();reader.scrollTop=0;updateMotion();
}
function directoryButton(title,count,index,callback,attr,value){
 const button=document.createElement('button');button.className='directory-button';button.dataset[attr]=value;
 for(const [cls,text] of [['number',String(index+1).padStart(2,'0')],['label',title],['count',count]]){
  const span=document.createElement('span');span.className=cls;span.textContent=text;button.append(span);
 }
 button.addEventListener('click',callback);return button;
}
function render(){
 const items=DEPARTMENTS.filter(d=>(!selected||selected===d.slug)&&(reviewers.getAttribute('aria-pressed')!=='true'||d.reviewer))
  .map(d=>({d,skills:matching(d)})).filter(item=>item.skills.length);
 const d=DEPARTMENTS.find(d=>d.slug===selected),total=items.reduce((n,item)=>n+item.skills.length,0);
 svg.replaceChildren();
 if(!items.length)svg.append(node('text',{x:720,y:520,class:'empty'},'No matches. Try another search or reset.'));
 else if(d)focus(d,items[0].skills);else overview(items);
 document.getElementById('status').textContent=`${items.length} departments / ${total} skills`;
 document.getElementById('stat-skills').textContent=total;document.getElementById('stat-depts').textContent=items.length;
 document.getElementById('ancestry').replaceChildren(document.createTextNode('CEO / '));
 const crumb=document.createElement('span');crumb.textContent=d?d.title:'Organization';document.getElementById('ancestry').append(crumb);
 document.getElementById('panel-kicker').textContent=d?`${d.exec} / Department focus`:'Organization index';
 document.getElementById('panel-title').textContent=d?d.title:'Intelligence, connected.';
 document.getElementById('panel-copy').textContent=d?`${d.skills.length} specialist skills.${d.reviewer?' Independent review authority.':''} Select a connected skill to read its full instructions.`:'Sixteen departments. One shared purpose. Follow a connection to discover the specialists behind each team.';
 document.getElementById('hint').textContent=d?'Select a skill / CEO returns to overview':'Select a cluster to unfold its skills';
 document.getElementById('directory-heading').textContent=d?'Explore specialists':'Explore departments';
 const directory=document.getElementById('directory');directory.replaceChildren();
 if(d&&items.length)items[0].skills.forEach((s,i)=>directory.append(directoryButton(readable(s.name),'↗',i,()=>openSkill(d,s),'skill',s.name)));
 else items.forEach(({d,skills},i)=>directory.append(directoryButton(d.title,skills.length,i,()=>choose(d.slug),'department',d.slug)));
 if(!items.length){const p=document.createElement('p');p.textContent='No matching skills. Reset to explore all departments.';directory.append(p);}
 updateMotion();
}
function updateMotion(){
 document.querySelector('.scene').classList.toggle('paused',paused||reader.open||document.hidden);
 const motion=document.getElementById('motion');
 motion.textContent=paused?'Resume flow':'Pause flow';motion.setAttribute('aria-pressed',String(paused));
}
search.addEventListener('input',render);
reviewers.addEventListener('click',()=>{
 const on=reviewers.getAttribute('aria-pressed')!=='true';reviewers.setAttribute('aria-pressed',String(on));
 if(on&&selected&&!DEPARTMENTS.find(d=>d.slug===selected).reviewer)selected='';render();
});
document.getElementById('ancestry').addEventListener('click',()=>choose(''));
document.getElementById('reset').addEventListener('click',()=>{search.value='';reviewers.setAttribute('aria-pressed','false');choose('');});
document.getElementById('motion').addEventListener('click',()=>{paused=!paused;updateMotion();});
document.getElementById('expand').addEventListener('click',()=>{
 const on=document.body.classList.toggle('immersive');
 const button=document.getElementById('expand');button.textContent=on?'Collapse':'Expand';button.setAttribute('aria-pressed',String(on));
});
document.getElementById('theme').addEventListener('click',()=>{document.documentElement.dataset.theme=document.documentElement.dataset.theme==='dark'?'light':'dark';});
document.getElementById('reader-close').addEventListener('click',()=>reader.close());
reader.addEventListener('close',updateMotion);document.addEventListener('visibilitychange',updateMotion);
render();
</script></body></html>
"""


def render():
    spec = importlib.util.spec_from_file_location("department_map", ROOT / "scripts" / "build-department-map.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    departments, sources = module.collect()
    html = TEMPLATE
    for key, value in {
        "__NAME__": NAME, "__REPO_URL__": REPO_URL,
        "__THEME_SCRIPT__": THEME_SCRIPT, "__THEME_CSS__": THEME_CSS,
        "__DATA__": json.dumps(departments, ensure_ascii=False).replace("<", "\\u003c"),
        "__SOURCES__": str(sources),
    }.items():
        html = html.replace(key, value)
    return html


def main():
    html = render()
    if "--check" in sys.argv:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != html:
            print("capability atlas is stale")
            return 1
        print("capability atlas is current")
        return 0
    OUT.write_text(html, encoding="utf-8")
    print("capability atlas regenerated")
    if "--html" not in sys.argv:
        browser = find_chromium()
        if not browser:
            print("Set HEADCOUNT_BROWSER to render the capability atlas preview.")
            return 1
        kb = screenshot(browser, OUT, PREVIEW, 1600, 1200, "dark")
        print(f"capability-atlas.png: {kb} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
