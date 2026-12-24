// Ubah html/P*.html menjadi svg/P*.svg (layer vektor dan teks, bisa diimpor ke Figma).
// Pakai Microsoft Edge headless lewat Chrome DevTools Protocol. Jalankan: node build_figma_svg.mjs
import { spawn } from 'node:child_process';
import { readdirSync, writeFileSync, mkdirSync } from 'node:fs';
import { resolve, join, dirname } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const PORT = 9333;
const outDir = join(here, 'svg');
mkdirSync(outDir, { recursive: true });

const proc = spawn(EDGE, ['--headless=new', `--remote-debugging-port=${PORT}`, '--no-first-run',
  '--user-data-dir=' + join(process.env.TEMP || '.', 'edge-figma-svg'), '--allow-file-access-from-files', 'about:blank'],
  { stdio: 'ignore' });

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function targets() {
  for (let i = 0; i < 50; i++) {
    try { return await (await fetch(`http://127.0.0.1:${PORT}/json`)).json(); } catch { await sleep(200); }
  }
  throw new Error('Edge tidak merespons');
}

// Dijalankan di dalam halaman: telusuri DOM, hasilkan string SVG.
const WALK = `(() => {
  const esc = (s) => s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
  const out = []; const defs = []; let uid = 0;
  const W = 360, H = 760;
  const clear = (c) => !c || c === 'transparent' || /rgba\\(\\s*\\d+,\\s*\\d+,\\s*\\d+,\\s*0\\s*\\)/.test(c);
  const num = (v) => parseFloat(v) || 0;
  function rrect(x,y,w,h,tl,tr,br,bl){
    const m = Math.min(w/2,h/2);
    [tl,tr,br,bl] = [tl,tr,br,bl].map(r => Math.min(r,m));
    return 'M'+(x+tl)+' '+y+'H'+(x+w-tr)+'A'+tr+' '+tr+' 0 0 1 '+(x+w)+' '+(y+tr)+'V'+(y+h-br)+
      'A'+br+' '+br+' 0 0 1 '+(x+w-br)+' '+(y+h)+'H'+(x+bl)+'A'+bl+' '+bl+' 0 0 1 '+x+' '+(y+h-bl)+
      'V'+(y+tl)+'A'+tl+' '+tl+' 0 0 1 '+(x+tl)+' '+y+'Z';
  }
  function visit(el, name) {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden') return;
    const r = el.getBoundingClientRect();
    if (el instanceof SVGElement && el.tagName.toLowerCase() === 'svg') {
      const c = el.cloneNode(true);
      c.querySelectorAll('*').forEach(n => { if (n.getAttribute('fill') === 'currentColor') n.setAttribute('fill', cs.color);
        if (n.getAttribute('stroke') === 'currentColor') n.setAttribute('stroke', cs.color); });
      if (c.getAttribute('fill') === 'currentColor') c.setAttribute('fill', cs.color);
      if (c.getAttribute('stroke') === 'currentColor') c.setAttribute('stroke', cs.color);
      c.style.color = cs.color;
      c.setAttribute('x', r.left); c.setAttribute('y', r.top);
      c.setAttribute('width', r.width); c.setAttribute('height', r.height);
      c.setAttribute('style','color:'+cs.color);
      out.push(c.outerHTML.replace(/xmlns="[^"]*"/,'')); return;
    }
    const op = num(cs.opacity);
    const g = [];
    const tl = num(cs.borderTopLeftRadius), tr = num(cs.borderTopRightRadius), br = num(cs.borderBottomRightRadius), bl = num(cs.borderBottomLeftRadius);
    let filt = '';
    if (cs.boxShadow && cs.boxShadow !== 'none') {
      const m = cs.boxShadow.match(/(rgba?\\([^)]*\\))\\s+(-?[\\d.]+)px\\s+(-?[\\d.]+)px\\s+([\\d.]+)px/);
      if (m) { const id = 'sh'+(uid++);
        const cm = m[1].match(/[\\d.]+/g); const a = cm.length > 3 ? cm[3] : 1;
        defs.push('<filter id="'+id+'" x="-20%" y="-20%" width="140%" height="160%"><feDropShadow dx="'+m[2]+'" dy="'+m[3]+'" stdDeviation="'+(num(m[4])/2)+'" flood-color="rgb('+cm[0]+','+cm[1]+','+cm[2]+')" flood-opacity="'+a+'"/></filter>');
        filt = ' filter="url(#'+id+')"'; }
    }
    const bg = cs.backgroundColor;
    const hasGrad = cs.backgroundImage && cs.backgroundImage.includes('gradient');
    if (r.width > 0 && r.height > 0) {
      const d = rrect(r.left, r.top, r.width, r.height, tl, tr, br, bl);
      if (!clear(bg)) g.push('<path d="'+d+'" fill="'+bg+'"'+filt+'/>');
      else if (hasGrad && el.classList.contains('sig')) g.push('<path d="M'+(r.left+r.width)+' '+r.top+'V'+(r.top+r.height)+'H'+r.left+'Z" fill="'+cs.color+'"/>');
      else if (hasGrad) g.push('<path d="'+d+'" fill="'+cs.color+'" fill-opacity="0.5"/>');
      if (el.classList.contains('bat')) g.push('<rect x="'+(r.left+1.5+1)+'" y="'+(r.top+1.5+1)+'" width="11" height="4" fill="'+cs.color+'"/>');
      const bw = [num(cs.borderTopWidth), num(cs.borderRightWidth), num(cs.borderBottomWidth), num(cs.borderLeftWidth)];
      const bc = [cs.borderTopColor, cs.borderRightColor, cs.borderBottomColor, cs.borderLeftColor];
      const bs = [cs.borderTopStyle, cs.borderRightStyle, cs.borderBottomStyle, cs.borderLeftStyle];
      if (bw[0] && bw.every((v,i) => v === bw[0] && bc[i] === bc[0] && bs[i] !== 'none')) {
        const w = bw[0];
        const dd = rrect(r.left+w/2, r.top+w/2, r.width-w, r.height-w, Math.max(0,tl-w/2), Math.max(0,tr-w/2), Math.max(0,br-w/2), Math.max(0,bl-w/2));
        g.push('<path d="'+dd+'" fill="none" stroke="'+bc[0]+'" stroke-width="'+w+'"'+(bs[0]==='dashed'?' stroke-dasharray="'+(3*w)+' '+(2*w)+'"':bs[0]==='dotted'?' stroke-dasharray="'+w+' '+w+'"':'')+'/>');
      } else {
        const sides = [[r.left,r.top,r.left+r.width,r.top],[r.left+r.width,r.top,r.left+r.width,r.top+r.height],[r.left,r.top+r.height,r.left+r.width,r.top+r.height],[r.left,r.top,r.left,r.top+r.height]];
        const off = [[0,bw[0]/2],[-bw[1]/2,0],[0,-bw[2]/2],[bw[3]/2,0]];
        for (let i=0;i<4;i++) if (bw[i] && bs[i] !== 'none' && !clear(bc[i])) {
          const s = sides[i]; g.push('<line x1="'+(s[0]+off[i][0])+'" y1="'+(s[1]+off[i][1])+'" x2="'+(s[2]+off[i][0])+'" y2="'+(s[3]+off[i][1])+'" stroke="'+bc[i]+'" stroke-width="'+bw[i]+'"/>');
        }
      }
    }
    // klip jika overflow hidden
    let clipOpen = '', clipClose = '';
    if ((cs.overflow === 'hidden' || cs.overflowX === 'hidden') && r.width > 0 && el !== document.body && el !== document.documentElement) {
      const id = 'cp'+(uid++);
      defs.push('<clipPath id="'+id+'"><path d="'+rrect(r.left,r.top,r.width,r.height,tl,tr,br,bl)+'"/></clipPath>');
      clipOpen = '<g clip-path="url(#'+id+')">'; clipClose = '</g>';
    }
    const label = name || (el.className && typeof el.className === 'string' && el.className.trim() ? el.className.trim().split(/\\s+/).join('.') : el.tagName.toLowerCase());
    out.push('<g id="'+esc(label)+'"'+(op < 1 ? ' opacity="'+op+'"' : '')+'>');
    g.forEach(s => out.push(s));
    out.push(clipOpen);
    for (const n of el.childNodes) {
      if (n.nodeType === 1) visit(n);
      else if (n.nodeType === 3 && n.textContent.trim()) text(n, cs);
    }
    out.push(clipClose);
    out.push('</g>');
  }
  function text(n, cs) {
    const rg = document.createRange(); const t = n.textContent;
    // pecah per baris visual
    let line = '', top = null, lx = 0, ly = 0, lh = 0;
    const flush = () => { if (line.trim()) {
      const fs = num(cs.fontSize); const tt = cs.textTransform === 'uppercase' ? line.toUpperCase() : line;
      out.push('<text x="'+lx+'" y="'+(ly+lh*0.5)+'" dominant-baseline="central" font-family="Roboto, sans-serif" font-size="'+fs+'" font-weight="'+cs.fontWeight+'" fill="'+cs.color+'"'+
        (cs.fontStyle==='italic'?' font-style="italic"':'')+(cs.letterSpacing!=='normal'?' letter-spacing="'+num(cs.letterSpacing)+'"':'')+' xml:space="preserve">'+esc(tt.replace(/\\s+$/,''))+'</text>'); }
      line=''; top=null; };
    for (let i = 0; i < t.length; i++) {
      rg.setStart(n, i); rg.setEnd(n, i+1);
      const rs = rg.getClientRects(); if (!rs.length) { if (/\\s/.test(t[i]) && line) line += ' '; continue; }
      const q = rs[0];
      if (top !== null && Math.abs(q.top - top) > 3) flush();
      if (top === null) { top = q.top; lx = q.left; ly = q.top; lh = q.height; }
      line += /\\s/.test(t[i]) ? ' ' : t[i];
    }
    flush();
  }
  visit(document.body, 'Layar');
  return '<svg xmlns="http://www.w3.org/2000/svg" width="'+W+'" height="'+H+'" viewBox="0 0 '+W+' '+H+'"><defs>'+defs.join('')+'</defs>'+out.join('')+'</svg>';
})()`;

const tg = (await targets()).find((t) => t.type === 'page');
const ws = new WebSocket(tg.webSocketDebuggerUrl);
await new Promise((r) => (ws.onopen = r));
let id = 0; const pend = new Map();
ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); } };
const send = (method, params = {}) => new Promise((r) => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });

await send('Page.enable');
await send('Emulation.setDeviceMetricsOverride', { width: 360, height: 760, deviceScaleFactor: 1, mobile: false });
const files = readdirSync(join(here, 'html')).filter((f) => f.endsWith('.html')).sort();
for (const f of files) {
  await send('Page.navigate', { url: pathToFileURL(join(here, 'html', f)).href });
  await sleep(700);
  await send('Runtime.evaluate', { expression: 'document.fonts.ready.then(()=>1)', awaitPromise: true });
  const res = await send('Runtime.evaluate', { expression: WALK, returnByValue: true });
  if (res.result.exceptionDetails) { console.log('ERR', f, JSON.stringify(res.result.exceptionDetails).slice(0, 300)); continue; }
  const svg = res.result.result.value;
  writeFileSync(join(outDir, f.replace('.html', '.svg')), svg, 'utf8');
  console.log('OK', f, svg.length);
}
ws.close(); proc.kill();
process.exit(0);
