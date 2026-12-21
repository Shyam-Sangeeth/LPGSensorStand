// node translate/overflow.js ml [out.json] : loads the page in Malayalam and lists drawing labels that spill outside their SVG's viewBox
const { spawn } = require('child_process'); const fs = require('fs'); const os = require('os'); const path = require('path');
const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', PORT = 9385;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
(async () => {
  const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'lpg-ovf-'));
  const e = spawn(EDGE, ['--headless=new', `--remote-debugging-port=${PORT}`, `--user-data-dir=${prof}`, '--no-first-run', '--disable-sync',
    '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--window-size=1280,900', 'about:blank'], { stdio: 'ignore' });
  try {
    let t; for (let i = 0; i < 50 && !t; i++) { await sleep(200); try { t = (await (await fetch(`http://127.0.0.1:${PORT}/json`)).json()).find((x) => x.type === 'page'); } catch {} }
    const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise((r) => (ws.onopen = r));
    let id = 0; const pend = new Map();
    ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); }
      if (d.method === 'Runtime.exceptionThrown') console.log('EXCEPTION:', d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text); };
    const send = (method, params = {}) => new Promise((r) => { const n = ++id; pend.set(n, r); ws.send(JSON.stringify({ id: n, method, params })); });
    await send('Runtime.enable'); await send('Page.enable');
    await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 900, deviceScaleFactor: 1, mobile: false });
    await send('Page.navigate', { url: 'http://127.0.0.1:8766/index.html?lang=' + (process.argv[2] || 'ml') });
    await sleep(7000);
    const r = await send('Runtime.evaluate', { returnByValue: true, expression: `(() => {
      const out = [];
      for (const svg of document.querySelectorAll('svg[viewBox]')) {
        if (svg.closest('#gerber-view, .gv')) continue;
        const [vx, vy, vw, vh] = svg.getAttribute('viewBox').split(/[ ,]+/).map(Number);
        const sec = svg.closest('section')?.id || '?';
        for (const t of svg.querySelectorAll('text')) {
          if (t.parentElement.closest('text')) continue;
          let b; try { b = t.getBBox(); } catch { continue; }
          if (!b.width) continue;
          // the text's box in the SVG's own units, through any transforms on the way up
          const m = t.getCTM(), root = svg.getCTM ? svg.getScreenCTM() : null;
          const s = svg.getScreenCTM().inverse().multiply(t.getScreenCTM());
          const pts = [[b.x, b.y], [b.x + b.width, b.y], [b.x, b.y + b.height], [b.x + b.width, b.y + b.height]].map(([x, y]) => new DOMPoint(x, y).matrixTransform(s));
          const x0 = Math.min(...pts.map((p) => p.x)), x1 = Math.max(...pts.map((p) => p.x)), y0 = Math.min(...pts.map((p) => p.y)), y1 = Math.max(...pts.map((p) => p.y));
          const over = Math.max(vx - x0, x1 - (vx + vw), vy - y0, y1 - (vy + vh));
          if (over > 0.5) { (window.__ovf ||= []).push(t); out.push({ sec, over: +over.toFixed(1), w: +(x1 - x0).toFixed(1), ml: t.innerHTML.replace(/\s+/g, ' ').trim() }); }
        }
      }
      return out;
    })()` });
    if (process.argv[3]) { await send('Runtime.evaluate', { awaitPromise: true, expression: 'window.lpgLang.setLang("en")' }); await sleep(500);
      const en = (await send('Runtime.evaluate', { returnByValue: true, expression: '(window.__ovf||[]).map((t) => t.innerHTML.replace(/\\s+/g, " ").trim())' })).result.result.value;
      r.result.result.value.forEach((o, i) => (o.en = en[i]));
      fs.writeFileSync(process.argv[3], JSON.stringify(r.result.result.value, null, 1)); }
    const v = r.result.result.value; console.log(v.length, 'labels outside their drawing');
    for (const o of v) console.log(o.sec, o.over, '/', o.w, (o.ml || '').slice(0, 50));
  } finally { e.kill(); await sleep(500); try { fs.rmSync(prof, { recursive: true, force: true }); } catch {} }
})();
