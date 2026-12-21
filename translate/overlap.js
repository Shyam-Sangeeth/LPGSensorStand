// node translate/overlap.js ml|en out.json : drawing labels whose boxes overlap another label in the same drawing
const { spawn } = require('child_process'); const fs = require('fs'); const os = require('os'); const path = require('path');
const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', PORT = 9387;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
(async () => {
  const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'lpg-ovl-'));
  const e = spawn(EDGE, ['--headless=new', `--remote-debugging-port=${PORT}`, `--user-data-dir=${prof}`, '--no-first-run', '--disable-sync',
    '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--window-size=1280,900', 'about:blank'], { stdio: 'ignore' });
  try {
    let t; for (let i = 0; i < 50 && !t; i++) { await sleep(200); try { t = (await (await fetch(`http://127.0.0.1:${PORT}/json`)).json()).find((x) => x.type === 'page'); } catch {} }
    const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise((r) => (ws.onopen = r));
    let id = 0; const pend = new Map();
    ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); } };
    const send = (method, params = {}) => new Promise((r) => { const n = ++id; pend.set(n, r); ws.send(JSON.stringify({ id: n, method, params })); });
    await send('Runtime.enable'); await send('Page.enable');
    await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 900, deviceScaleFactor: 1, mobile: false });
    await send('Page.navigate', { url: 'http://127.0.0.1:8766/index.html?lang=' + process.argv[2] });
    await sleep(7000);
    const r = await send('Runtime.evaluate', { returnByValue: true, expression: `(() => {
      const out = []; let si = 0;
      for (const svg of document.querySelectorAll('svg[viewBox]')) {
        si++;
        const boxes = [];
        for (const t of svg.querySelectorAll('text')) {
          if (t.parentElement.closest('text')) continue;
          let b; try { b = t.getBBox(); } catch { continue; }
          if (!b.width) continue;
          const s = svg.getScreenCTM().inverse().multiply(t.getScreenCTM());
          const pts = [[b.x, b.y], [b.x + b.width, b.y], [b.x, b.y + b.height], [b.x + b.width, b.y + b.height]].map(([x, y]) => new DOMPoint(x, y).matrixTransform(s));
          // shrink the box a little vertically: glyph boxes include line gap
          const y0 = Math.min(...pts.map((p) => p.y)), y1 = Math.max(...pts.map((p) => p.y)), pad = (y1 - y0) * 0.18;
          boxes.push({ i: boxes.length, txt: t.textContent.replace(/\s+/g, ' ').trim(), x0: Math.min(...pts.map((p) => p.x)), x1: Math.max(...pts.map((p) => p.x)), y0: y0 + pad, y1: y1 - pad });
        }
        for (let a = 0; a < boxes.length; a++) for (let c = a + 1; c < boxes.length; c++) {
          const A = boxes[a], C = boxes[c];
          const w = Math.min(A.x1, C.x1) - Math.max(A.x0, C.x0), h = Math.min(A.y1, C.y1) - Math.max(A.y0, C.y0);
          if (w > 0.5 && h > 0.5) out.push({ svg: si, a, c, ta: A.txt, tc: C.txt, sec: svg.closest('section')?.id || '?' });
        }
      }
      return out;
    })()` });
    fs.writeFileSync(process.argv[3], JSON.stringify(r.result.result.value));
    // labels for reporting, in English and Malayalam
    console.log(r.result.result.value.length, 'overlapping pairs');
  } finally { e.kill(); await sleep(500); try { fs.rmSync(prof, { recursive: true, force: true }); } catch {} }
})();
