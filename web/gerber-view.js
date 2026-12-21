(() => {
  const svg = document.getElementById("gvsvg"); if (!svg) return;
  const flip = document.getElementById("gvflip"), top = document.getElementById("gvtop"), bot = document.getElementById("gvbot");
  const HOME = [-2, -2, 124, 54]; let vb = HOME.slice();
  const set = () => svg.setAttribute("viewBox", vb.map(v => v.toFixed(3)).join(" "));
  const side = (b) => {
    flip.setAttribute("transform", b ? "translate(120 0) scale(-1 1)" : "");
    for (const g of svg.querySelectorAll(".gside")) g.style.display = (g.dataset.side === "B") === b ? "" : "none";
    top.setAttribute("aria-pressed", String(!b)); bot.setAttribute("aria-pressed", String(b));
    top.classList.toggle("on", !b); bot.classList.toggle("on", b);
  };
  top.onclick = () => side(false); bot.onclick = () => side(true); side(false);
  for (const c of document.querySelectorAll("input[data-gv]"))
    c.onchange = () => { for (const el of svg.querySelectorAll(`[data-layer="${c.dataset.gv}"]`)) el.style.display = c.checked ? "" : "none"; };
  document.getElementById("gvreset").onclick = () => { vb = HOME.slice(); set(); };
  const pt = (e) => { const r = svg.getBoundingClientRect(); return [vb[0] + (e.clientX - r.left) / r.width * vb[2], vb[1] + (e.clientY - r.top) / r.height * vb[3]]; };
  const zoom = (f, p) => { const w = Math.min(HOME[2] * 1.2, Math.max(6, vb[2] * f)), k = w / vb[2];
    vb = [p[0] - (p[0] - vb[0]) * k, p[1] - (p[1] - vb[1]) * k, w, vb[3] * k]; set(); };
  svg.addEventListener("wheel", (e) => { e.preventDefault(); zoom(Math.exp(e.deltaY * 0.0015), pt(e)); }, { passive: false });
  const ptrs = new Map(); let pinch = 0;
  svg.addEventListener("pointerdown", (e) => { svg.setPointerCapture(e.pointerId); ptrs.set(e.pointerId, e); svg.style.cursor = "grabbing"; });
  svg.addEventListener("pointermove", (e) => {
    const old = ptrs.get(e.pointerId); if (!old) return;
    const r = svg.getBoundingClientRect();
    if (ptrs.size === 1) { vb[0] -= (e.clientX - old.clientX) / r.width * vb[2]; vb[1] -= (e.clientY - old.clientY) / r.height * vb[3]; set(); }
    ptrs.set(e.pointerId, e);
    if (ptrs.size === 2) { const [a, b] = [...ptrs.values()], d = Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY);
      if (pinch) zoom(pinch / d, pt({ clientX: (a.clientX + b.clientX) / 2, clientY: (a.clientY + b.clientY) / 2 })); pinch = d; }
  });
  const up = (e) => { ptrs.delete(e.pointerId); pinch = 0; if (!ptrs.size) svg.style.cursor = "grab"; };
  svg.addEventListener("pointerup", up); svg.addEventListener("pointercancel", up);
})();
