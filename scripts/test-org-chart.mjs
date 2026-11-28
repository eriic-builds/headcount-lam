import assert from 'node:assert/strict';
import { spawn, spawnSync } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const candidates = [
  process.env.HEADCOUNT_BROWSER,
  join(process.env['PROGRAMFILES(X86)'] || '', 'Microsoft', 'Edge', 'Application', 'msedge.exe'),
  join(process.env.PROGRAMFILES || '', 'Google', 'Chrome', 'Application', 'chrome.exe'),
  ...['chromium', 'google-chrome', 'chromium-browser'].map(name =>
    spawnSync('which', [name], { encoding: 'utf8' }).stdout?.trim()),
];
const browserPath = candidates.find(path => path && existsSync(path));
assert.ok(browserPath, 'Set HEADCOUNT_BROWSER to a Chromium browser executable');
const profile = mkdtempSync(join(tmpdir(), 'headcount-browser-test-'));
const browser = spawn(browserPath, [
  '--headless', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
  '--remote-debugging-address=127.0.0.1', '--remote-debugging-port=0',
  `--user-data-dir=${profile}`, 'about:blank',
], { stdio: ['ignore', 'ignore', 'pipe'] });
let socket;
let nextId = 0;
const pending = new Map();
const exceptions = [];
const requests = [];
let browserFailure;
browser.on('error', error => { browserFailure = error; });

try {
  const endpoint = await new Promise((resolveEndpoint, reject) => {
    const timer = setTimeout(() => reject(new Error('Browser debugging endpoint timed out')), 20000);
    let output = '';
    browser.stderr.on('data', chunk => {
      output += chunk;
      const match = output.match(/DevTools listening on (ws:\/\/[^\s]+)/);
      if (match) { clearTimeout(timer); resolveEndpoint(match[1]); }
    });
    browser.once('error', error => { clearTimeout(timer); reject(error); });
    browser.once('exit', code => { clearTimeout(timer); reject(new Error(`Browser exited: ${code}`)); });
  });
  const port = new URL(endpoint).port;
  const response = await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: 'PUT' });
  assert.ok(response.ok);
  const target = await response.json();
  socket = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((resolveOpen, reject) => {
    socket.addEventListener('open', resolveOpen, { once: true });
    socket.addEventListener('error', reject, { once: true });
  });
  socket.addEventListener('message', event => {
    const message = JSON.parse(event.data);
    if (message.id) {
      const waiter = pending.get(message.id);
      if (waiter) {
        pending.delete(message.id);
        clearTimeout(waiter.timer);
        if (message.error) waiter.reject(new Error(message.error.message));
        else waiter.resolve(message.result);
      }
    } else if (message.method === 'Runtime.exceptionThrown') {
      exceptions.push(message.params.exceptionDetails);
    } else if (message.method === 'Network.requestWillBeSent') {
      requests.push(message.params.request.url);
    }
  });
  function send(method, params = {}) {
    return new Promise((resolveCommand, reject) => {
      const id = ++nextId;
      const timer = setTimeout(() => {
        pending.delete(id); reject(new Error(`CDP timeout: ${method}`));
      }, 10000);
      pending.set(id, { resolve: resolveCommand, reject, timer });
      socket.send(JSON.stringify({ id, method, params }));
    });
  }
  async function evaluate(expression) {
    const result = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
    assert.ok(!result.exceptionDetails, JSON.stringify(result.exceptionDetails));
    return result.result.value;
  }
  const waitFor = async expression => {
    for (let i = 0; i < 100; i++) {
      if (await evaluate(expression)) return;
      await new Promise(resolveWait => setTimeout(resolveWait, 50));
    }
    assert.fail(`Page did not reach expected state: ${expression}`);
  };
  await send('Runtime.enable');
  await send('Network.enable');
  await send('Page.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: 1180, height: 1170, deviceScaleFactor: 1, mobile: false });
  const chartUrl = pathToFileURL(join(root, 'docs', 'org-chart.html')).href;
  await send('Page.navigate', { url: `${chartUrl}?scoutTheme=light` });
  await waitFor("document.querySelectorAll('.dept').length === 16");
  assert.equal(await evaluate("document.getElementById('count').textContent"), '172 skills in 16 departments');
  assert.equal(await evaluate('document.documentElement.dataset.theme'), 'light');
  assert.equal(await evaluate("document.querySelectorAll('.orbit-dept').length"), 16);
  assert.equal(await evaluate("document.querySelectorAll('.orbit-skill').length"), 172);
  const orbitPosition = () => evaluate("document.querySelector('.orbit-dept').getAttribute('transform')");
  const initialPosition = await orbitPosition();
  await new Promise(resolveWait => setTimeout(resolveWait, 180));
  assert.notEqual(await orbitPosition(), initialPosition, 'Department orbit does not animate');
  await evaluate("document.getElementById('motion').click()");
  const pausedPosition = await orbitPosition();
  await new Promise(resolveWait => setTimeout(resolveWait, 180));
  assert.equal(await orbitPosition(), pausedPosition, 'Pause motion did not hold the orbit');
  await evaluate("document.getElementById('motion').click()");
  await new Promise(resolveWait => setTimeout(resolveWait, 180));
  assert.notEqual(await orbitPosition(), pausedPosition, 'Resume motion did not restart the orbit');
  const orbitCenter = await evaluate("(() => { const r=document.getElementById('orbit').getBoundingClientRect(); return {x:r.x+r.width/2,y:r.y+r.height/2}; })()");
  await send('Input.dispatchMouseEvent', { type: 'mouseMoved', ...orbitCenter });
  const hoveredPosition = await orbitPosition();
  await new Promise(resolveWait => setTimeout(resolveWait, 180));
  assert.equal(await orbitPosition(), hoveredPosition, 'Hover did not hold targets still');
  await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: 0, y: 0 });
  await evaluate("document.querySelector('.orbit-dept[data-department=\"technology\"]').dispatchEvent(new MouseEvent('click', {bubbles:true}))");
  assert.equal(await evaluate("document.getElementById('orbit-heading').textContent"), 'Technology');
  assert.equal(await evaluate("document.querySelectorAll('.orbit-skill.selected').length"), 19);
  assert.equal(await evaluate("document.getElementById('orbit-skill-list').querySelectorAll('button').length"), 19);
  await evaluate("document.querySelector('.orbit-skill[data-department=\"technology\"][data-skill=\"api-design\"]').dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true}))");
  assert.equal(await evaluate('reader.open'), true);
  assert.equal(await evaluate("document.getElementById('reader-title').textContent"), 'technology:api-design');
  await evaluate("document.getElementById('reader-close').click(); document.getElementById('reset').click()");
  const skills = await evaluate('DEPTS.flatMap(d => d.skills.map(s => ({slug:d.slug, ...s})))');
  assert.equal(skills.length, 172);
  for (const skill of skills) {
    const original = readFileSync(join(root, 'plugins', skill.slug, 'skills', skill.name, 'SKILL.md'), 'utf8');
    assert.equal(skill.content, original.replace(/\r\n/g, '\n'), `Embedded instructions changed: ${skill.name}`);
    assert.ok(skill.url.startsWith('https://github.com/eriic-builds/headcount-lam/blob/main/'));
    assert.ok(!skill.url.includes('\\'), 'GitHub source URLs must use URL separators');
  }
  await evaluate("q.value='threat-modeling'; q.dispatchEvent(new Event('input'))");
  assert.ok(await evaluate("[...document.querySelectorAll('.dept:not([hidden]) li:not([hidden]) .sname')].some(el => el.textContent === 'security:threat-modeling')"));
  await evaluate("q.value='CFO'; q.dispatchEvent(new Event('input'))");
  assert.equal(await evaluate("document.querySelector('[data-slug=\"finance\"]').querySelectorAll('li:not([hidden])').length"), 13);
  await evaluate("document.getElementById('reset').click(); document.getElementById('revonly').click()");
  assert.equal(await evaluate("document.querySelectorAll('.dept:not([hidden])').length"), 2);
  assert.equal(await evaluate("document.querySelectorAll('.orbit-dept:not(.filtered)').length"), 2);
  assert.equal(await evaluate("document.querySelectorAll('.orbit-skill:not(.filtered)').length"), 16);
  await evaluate("q.value='no-such-skill-987654'; q.dispatchEvent(new Event('input'))");
  assert.equal(await evaluate("document.getElementById('empty').hidden"), false);
  assert.equal(await evaluate("document.getElementById('count').textContent"), '0 skills in 0 departments');
  await evaluate("document.getElementById('reset').click(); document.getElementById('expand').click()");
  assert.equal(await evaluate("document.querySelectorAll('.dept.open').length"), 16);
  assert.equal(await evaluate("document.getElementById('expand').textContent"), 'Collapse all');
  await evaluate("document.getElementById('expand').click()");
  assert.equal(await evaluate("document.querySelectorAll('.dept.open').length"), 0);
  await evaluate("q.value='threat-modeling'; q.dispatchEvent(new Event('input')); [...document.querySelectorAll('.skill')].find(el => el.querySelector('.sname').textContent === 'security:threat-modeling').click()");
  assert.equal(await evaluate('reader.open'), true);
  assert.ok(await evaluate("document.getElementById('reader-content').textContent.includes('## Never')"));
  assert.ok(await evaluate("document.getElementById('reader-content').querySelectorAll('h3').length > 0"));
  await send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Escape', code: 'Escape', windowsVirtualKeyCode: 27 });
  await send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Escape', code: 'Escape', windowsVirtualKeyCode: 27 });
  await waitFor('!reader.open');
  await evaluate("document.querySelector('[data-doc=\"GETTING-STARTED.md\"]').click()");
  assert.ok(await evaluate("document.getElementById('reader-content').textContent.includes('/plugin marketplace add eriic-builds/headcount-lam')"));
  await evaluate("document.getElementById('reader-close').click()");
  await evaluate(`Object.defineProperty(navigator,'clipboard',{configurable:true,value:{
    writeText:async value => { window.copiedCommand=value; }
  }}); document.querySelector('[data-copy]').click()`);
  await waitFor("window.copiedCommand === '/plugin marketplace add eriic-builds/headcount-lam'");
  await evaluate(`navigator.clipboard.writeText=async () => { throw new Error('Denied'); };
    document.execCommand=() => false;
    document.getElementById('reset').click();
    document.querySelector('[data-slug="finance"] .head').click();
    document.querySelector('[data-slug="finance"] .copy').click()`);
  await waitFor("window.getSelection().toString() === '/plugin install finance@headcount'");
  assert.equal(await evaluate("document.querySelector('[data-slug=\"finance\"] .copy').textContent"), 'Selected: copy manually');
  await evaluate("document.getElementById('reset').click(); document.getElementById('theme').click()");
  assert.equal(await evaluate('document.documentElement.dataset.theme'), 'dark');
  await send('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 1, mobile: true });
  assert.ok(await evaluate('document.documentElement.scrollWidth <= window.innerWidth'), 'Mobile chart overflows horizontally');
  await send('Page.navigate', { url: `${pathToFileURL(join(root, 'docs', 'index.html')).href}?scoutTheme=dark` });
  await waitFor("document.querySelectorAll('.dept').length === 16 && location.pathname.endsWith('org-chart.html')");
  assert.equal(await evaluate('document.documentElement.dataset.theme'), 'dark');
  assert.equal(await evaluate('location.search'), '?scoutTheme=dark');
  await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] });
  await send('Page.navigate', { url: `${chartUrl}?scoutTheme=dark` });
  await waitFor("document.querySelectorAll('.orbit-skill').length === 172");
  assert.equal(await evaluate("document.getElementById('motion').textContent"), 'Resume motion');
  const reducedPosition = await orbitPosition();
  await new Promise(resolveWait => setTimeout(resolveWait, 180));
  assert.equal(await orbitPosition(), reducedPosition, 'Reduced-motion preference was ignored');
  await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'no-preference' }] });
  await waitFor("document.getElementById('motion').textContent === 'Pause motion'");
  await new Promise(resolveWait => setTimeout(resolveWait, 180));
  assert.notEqual(await orbitPosition(), reducedPosition, 'Live motion preference changes were ignored');
  await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 1040, deviceScaleFactor: 1, mobile: false });
  await send('Page.navigate', { url: `${pathToFileURL(join(root, 'docs', 'department-map.html')).href}?scoutTheme=dark` });
  await waitFor("document.querySelectorAll('.department-tile').length === 16");
  assert.equal(await evaluate("document.querySelectorAll('.mini-skill').length"), 172);
  assert.deepEqual(await evaluate("MAP_DEPTS.flatMap(d => d.skills.map(s => ({slug:d.slug,name:s.name,content:s.content})))"),
    skills.map(s => ({slug:s.slug, name:s.name, content:s.content})), 'Alternate map changed the skill catalog');
  assert.ok(await evaluate(`(() => {
    const boxes=treemap(MAP_DEPTS.map(d => ({weight:d.skills.length})),1000,600);
    const sum=boxes.reduce((n,b) => n+b.w*b.h,0);
    return Math.abs(sum-600000)<.01 && boxes.every(b =>
      b.w>0 && b.h>0 && b.x>=0 && b.y>=0 && b.x+b.w<=1000.01 && b.y+b.h<=600.01 &&
      Math.abs(b.w*b.h/b.weight-600000/172)<.01) &&
      boxes.every((a,i) => boxes.every((b,j) => i===j ||
        a.x+a.w<=b.x+.01 || b.x+b.w<=a.x+.01 || a.y+a.h<=b.y+.01 || b.y+b.h<=a.y+.01));
  })()`), 'Department regions overlap, leave gaps, or misrepresent skill counts');
  await evaluate("document.querySelector('.department-tile[data-department=\"technology\"]').click()");
  assert.equal(await evaluate("document.getElementById('map-heading').textContent"), 'Technology');
  assert.equal(await evaluate("document.querySelectorAll('.skill-tile').length"), 19);
  await evaluate("document.querySelector('.skill-tile[data-skill=\"api-design\"]').click()");
  assert.equal(await evaluate('mapReader.open'), true);
  assert.ok(await evaluate("document.getElementById('map-reader-content').textContent.includes('## Never')"));
  assert.ok(await evaluate("document.getElementById('map-reader-source').href.includes('eriic-builds/headcount-lam')"));
  await evaluate("document.getElementById('map-reader-close').click(); document.getElementById('map-root').click()");
  assert.equal(await evaluate("document.querySelectorAll('.department-tile').length"), 16);
  await evaluate("mapSearch.value='threat-modeling'; mapSearch.dispatchEvent(new Event('input'))");
  assert.ok(await evaluate("!!document.querySelector('.department-tile[data-department=\"security\"]')"));
  await evaluate("document.querySelector('.department-tile[data-department=\"security\"]').click()");
  assert.ok(await evaluate("!!document.querySelector('.skill-tile[data-skill=\"threat-modeling\"]')"));
  await evaluate("document.getElementById('map-reset').click(); document.getElementById('map-reviewers').click()");
  assert.equal(await evaluate("document.querySelectorAll('.department-tile').length"), 2);
  await evaluate("mapSearch.value='no-such-skill-987654'; mapSearch.dispatchEvent(new Event('input'))");
  assert.ok(await evaluate("!!document.querySelector('#map .empty')"));
  assert.equal(await evaluate("document.querySelectorAll('.department-tile,.skill-tile').length"), 0);
  await evaluate("document.getElementById('map-reset').click(); document.getElementById('map-theme').click()");
  assert.equal(await evaluate('document.documentElement.dataset.theme'), 'light');
  await send('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 1, mobile: true });
  await waitFor("getComputedStyle(document.getElementById('map')).display === 'grid'");
  assert.ok(await evaluate('document.documentElement.scrollWidth <= innerWidth'), 'Mobile department map overflows');
  assert.ok(await evaluate("[...document.querySelectorAll('.department-tile')].every(el => el.getBoundingClientRect().height >= 140)"), 'Mobile department labels are too cramped');
  await evaluate("departmentSelect.value='technology'; departmentSelect.dispatchEvent(new Event('change'))");
  assert.equal(await evaluate("document.querySelectorAll('.skill-tile').length"), 19);
  assert.ok(await evaluate("[...document.querySelectorAll('.skill-tile')].every(el => el.getBoundingClientRect().height >= 140)"), 'Mobile skill tiles are too cramped');
  await send('Emulation.setDeviceMetricsOverride', { width: 1600, height: 1200, deviceScaleFactor: 1, mobile: false });
  await send('Page.navigate', { url: `${pathToFileURL(join(root, 'docs', 'capability-atlas.html')).href}?scoutTheme=dark` });
  await waitFor("document.querySelectorAll('.cluster').length === 16");
  assert.equal(await evaluate("document.querySelectorAll('[data-skill].satellite').length"), 172);
  assert.deepEqual(await evaluate("DEPARTMENTS.flatMap(d => d.skills.map(s => ({slug:d.slug,name:s.name,content:s.content})))"),
    skills.map(s => ({slug:s.slug, name:s.name, content:s.content})), 'Atlas changed the skill catalog');
  assert.ok(await evaluate("[...document.querySelectorAll('.cluster')].every(el => el.getAttribute('role') === 'button' && el.tabIndex === 0)"), 'Constellation clusters are not keyboard accessible');
  assert.ok(await evaluate(`(() => {
    const groups=[...document.querySelectorAll('.cluster')];
    return groups.every(el=>{const b=el.getBBox();return b.x>=0&&b.y>=0&&b.x+b.width<=1440&&b.y+b.height<=1040;}) &&
      groups.every((a,i)=>groups.every((b,j)=>{if(i===j)return true;const ar=a.getBBox(),br=b.getBBox();
        return ar.x+ar.width<=br.x||br.x+br.width<=ar.x||ar.y+ar.height<=br.y||br.y+br.height<=ar.y;}));
  })()`), 'Department labels or clusters overlap or leave the scene');
  const captureAtlas = async name => {
    if (!process.env.HEADCOUNT_CAPTURE_DIR) return;
    await evaluate('document.fonts.ready');
    await evaluate('Promise.all(document.getAnimations().filter(a=>a.effect.getComputedTiming().iterations!==Infinity).map(a=>a.finished))');
    const image = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
    writeFileSync(join(process.env.HEADCOUNT_CAPTURE_DIR, name), Buffer.from(image.data, 'base64'));
  };
  await captureAtlas('atlas-overview.png');
  await evaluate("document.querySelector('.cluster[data-department=\"technology\"]').dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true}))");
  assert.equal(await evaluate("document.getElementById('panel-title').textContent"), 'Technology');
  assert.equal(await evaluate("document.querySelectorAll('.skill-node').length"), 19);
  assert.equal(await evaluate("document.querySelectorAll('.directory-button[data-skill]').length"), 19);
  assert.ok(await evaluate(`(() => {
    const cards=[...document.querySelectorAll('.skill-card')].map(el=>el.getBBox());
    return cards.every(a=>a.x>=0&&a.y>=0&&a.x+a.width<=1440&&a.y+a.height<=1040) &&
      cards.every((a,i)=>cards.every((b,j)=>i===j||a.x+a.width<=b.x||b.x+b.width<=a.x||a.y+a.height<=b.y||b.y+b.height<=a.y));
  })()`), 'Focused skill cards overlap or leave the scene');
  await captureAtlas('atlas-focus.png');
  await evaluate("document.querySelector('.skill-node[data-skill=\"api-design\"]').dispatchEvent(new KeyboardEvent('keydown',{key:' ',bubbles:true}))");
  assert.equal(await evaluate('reader.open'), true);
  assert.ok(await evaluate("document.getElementById('reader-content').textContent.includes('## Never')"));
  assert.ok(await evaluate("document.querySelector('.scene').classList.contains('paused')"));
  await send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Escape', code: 'Escape', windowsVirtualKeyCode: 27 });
  await send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Escape', code: 'Escape', windowsVirtualKeyCode: 27 });
  await waitFor('!reader.open');
  await evaluate("document.getElementById('ancestry').click(); search.value='threat-modeling'; search.dispatchEvent(new Event('input'))");
  assert.equal(await evaluate("document.querySelectorAll('.cluster').length"), 1);
  assert.ok(await evaluate("!!document.querySelector('.cluster[data-department=\"security\"]')"));
  await evaluate("document.getElementById('reset').click(); document.getElementById('reviewers').click()");
  assert.equal(await evaluate("document.querySelectorAll('.cluster').length"), 2);
  assert.equal(await evaluate("document.querySelectorAll('[data-skill].satellite').length"), 16);
  await evaluate("search.value='no-such-skill-987654'; search.dispatchEvent(new Event('input'))");
  assert.equal(await evaluate("document.querySelectorAll('.cluster,.skill-node').length"), 0);
  assert.ok(await evaluate("document.querySelector('.empty').textContent.includes('No matches')"));
  await evaluate("document.getElementById('reset').click(); document.getElementById('motion').click()");
  assert.equal(await evaluate("getComputedStyle(document.querySelector('.pulse')).animationPlayState"), 'paused');
  await evaluate("document.getElementById('motion').click()");
  assert.equal(await evaluate("getComputedStyle(document.querySelector('.pulse')).animationPlayState"), 'running');
  await evaluate("document.getElementById('expand').click()");
  assert.ok(await evaluate("document.body.classList.contains('immersive') && document.getElementById('expand').getAttribute('aria-pressed') === 'true'"));
  await captureAtlas('atlas-expanded.png');
  await evaluate("document.getElementById('expand').click()");
  assert.equal(await evaluate("document.getElementById('expand').textContent"), 'Expand');
  await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] });
  assert.equal(await evaluate("getComputedStyle(document.querySelector('.pulse')).animationName"), 'none');
  await evaluate("document.getElementById('theme').click()");
  assert.equal(await evaluate('document.documentElement.dataset.theme'), 'light');
  await captureAtlas('atlas-light.png');
  await send('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 1, mobile: true });
  assert.ok(await evaluate('document.documentElement.scrollWidth <= innerWidth'), 'Mobile atlas overflows the viewport');
  assert.ok(await evaluate("[...document.querySelectorAll('.directory-button')].every(el=>el.getBoundingClientRect().height>=44)"), 'Mobile directory targets are too small');
  await evaluate("document.querySelector('.directory-button[data-department=\"technology\"]').click(); document.querySelector('.directory-button[data-skill=\"api-design\"]').click()");
  assert.equal(await evaluate('reader.open'), true);
  await evaluate("document.getElementById('reader-close').click()");
  assert.deepEqual(exceptions, [], 'Browser reported JavaScript errors');
  assert.deepEqual(requests.filter(url => /^https?:/.test(url)), [], 'Offline chart made external network requests');
  assert.ok(!browserFailure);
  console.log('Browser checks passed: orbit, treemap and capability atlas; exact catalogs, geometry, keyboard drilldown, readers, filters, flow, reduced motion, themes, mobile and offline.');
} finally {
  if (socket?.readyState === WebSocket.OPEN) {
    socket.send(JSON.stringify({ id: ++nextId, method: 'Browser.close' }));
  }
  for (const waiter of pending.values()) clearTimeout(waiter.timer);
  if (browser.exitCode === null) {
    await new Promise(resolveExit => {
      browser.once('exit', resolveExit);
      setTimeout(() => { browser.kill(); resolveExit(); }, 3000).unref();
    });
  }
  if (socket) socket.close();
  rmSync(profile, { recursive: true, force: true, maxRetries: 10, retryDelay: 250 });
}
