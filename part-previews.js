// Renders web/parts/<part>.png: serve this folder (python -m http.server 8765), then
// node part-previews.js <abs path to web/parts> '[["box_pcb","f1f1ec"],...]' (colours as in order-settings.py)
const { spawn } = require('child_process'); const fs = require('fs'); const os = require('os'); const path = require('path');
const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', PORT = 9383, OUT = process.argv[2];
const PARTS = JSON.parse(process.argv[3]);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
(async () => {
  const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'lpg-parts-'));
  const e = spawn(EDGE, ['--headless=new', `--remote-debugging-port=${PORT}`, `--user-data-dir=${prof}`, '--no-first-run', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--window-size=480,360', 'about:blank'], { stdio: 'ignore' });
  try {
    let t; for (let i = 0; i < 50 && !t; i++) { await sleep(200); try { t = (await (await fetch(`http://127.0.0.1:${PORT}/json`)).json()).find((x) => x.type === 'page'); } catch {} }
    const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise((r) => (ws.onopen = r));
    let id = 0; const pend = new Map();
    ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); }
      if (d.method === 'Runtime.exceptionThrown') console.log('EXCEPTION:', d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text); };
    const send = (method, params = {}) => new Promise((r) => { const n = ++id; pend.set(n, r); ws.send(JSON.stringify({ id: n, method, params })); });
    const ev = async (x) => (await send('Runtime.evaluate', { expression: x, returnByValue: true })).result?.result?.value;
    await send('Runtime.enable'); await send('Page.enable');
    await send('Emulation.setDeviceMetricsOverride', { width: 480, height: 360, deviceScaleFactor: 2, mobile: false });
    await send('Emulation.setDefaultBackgroundColorOverride', { color: { r: 0, g: 0, b: 0, a: 0 } });
    for (const [part, color] of PARTS) {
      await send('Page.navigate', { url: `http://127.0.0.1:8765/part-render.html?part=${part}&color=${color}` });
      for (let i = 0; i < 60 && !(await ev('window.__done === true')); i++) await sleep(250);
      const s = await send('Page.captureScreenshot', { format: 'png', clip: { x: 0, y: 0, width: 480, height: 360, scale: 1 } });
      fs.writeFileSync(path.join(OUT, `${part}.png`), Buffer.from(s.result.data, 'base64')); console.log('ok', part);
    }
  } finally { e.kill(); await sleep(500); try { fs.rmSync(prof, { recursive: true, force: true }); } catch {} }
})();
