// node translate/extract.js units.json : loads the page (served on port 8766) headless and writes the text units
// the language switch translates, as [{kind, key}], key being the English
const { spawn } = require('child_process'); const fs = require('fs'); const os = require('os'); const path = require('path');
const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', PORT = 9381;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
(async () => {
  const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'lpg-i18n-'));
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
    await send('Page.navigate', { url: 'http://127.0.0.1:8766/index.html' });
    await sleep(8000);
    const r = await send('Runtime.evaluate', { returnByValue: true, expression: `(() => {
      const seen = new Map();
      for (const u of window.lpgLang.collect()) if (!seen.has(u.key)) seen.set(u.key, u.kind);
      return [...seen].map(([key, kind]) => ({ kind, key }));
    })()` });
    const units = r.result.result.value;
    for (const k of ["lifted off", "set down", "touching", "lowering", "The 3D model couldn't load. Reload the page to try again.",
      "The 3D board couldn't load. Reload the page to try again.", "Couldn't save"]) units.push({ kind: 'js', key: k });
    fs.writeFileSync(process.argv[2], JSON.stringify(units, null, 1));
    console.log(units.length, 'units,', units.reduce((n, u) => n + u.key.length, 0), 'chars');
  } finally { e.kill(); await sleep(500); try { fs.rmSync(prof, { recursive: true, force: true }); } catch {} }
})();
