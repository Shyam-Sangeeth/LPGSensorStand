# Builds the page's Gerber view: one SVG with each board layer as a group.
# Layers come from kicad-cli's per-layer SVG plots (pcb/out/gv), the drill holes
# from the Excellon files in pcb/out/gerbers. Writes gerber_view.html.
import re, pathlib

GV = pathlib.Path("pcb/svg-layers")  # kicad-cli pcb export svg --mode-multi --black-and-white --page-size-mode 2 --exclude-drawing-sheet --drill-shape-opt 0
GB = pathlib.Path("pcb/gerbers")
W, Hh = 120.0, 50.0

def body(name):
    s = (GV / f"lpg-sensor-{name}.svg").read_text(encoding="utf-8")
    s = s[s.index("</desc>") + 7: s.rindex("</svg>")]
    s = s.replace("#000000", "currentColor")
    s = re.sub(r"(\d+\.\d{2})\d+", r"\1", s)          # 2 decimals is 10 µm
    s = re.sub(r"\s*\n\s*", "\n", s).strip()
    s = re.sub(r'<g style="[^"]*"\s*transform="translate\(0 0\) scale\(1 1\)">\s*</g>', "", s)
    return s

def drills():
    out = []
    for f, plated in (("lpg-sensor-PTH.drl", True), ("lpg-sensor-NPTH.drl", False)):
        tools, t, head = {}, None, True
        for line in (GB / f).read_text().splitlines():
            line = line.strip()
            if head:
                m = re.match(r"T(\d+)C([\d.]+)", line)
                if m: tools[m[1]] = float(m[2])
                if line == "%": head = False
                continue
            m = re.fullmatch(r"T(\d+)", line)
            if m: t = tools[m[1]]; continue
            m = re.fullmatch(r"X([-\d.]+)Y([-\d.]+)(?:G85X([-\d.]+)Y([-\d.]+))?", line)
            if not m: continue
            x, y = float(m[1]) - 40, -float(m[2]) - 40
            if m[3]:
                x2, y2 = float(m[3]) - 40, -float(m[4]) - 40
                out.append(f'<path d="M{x:.2f} {y:.2f}L{x2:.2f} {y2:.2f}" stroke-width="{t:.2f}" stroke-linecap="round" fill="none" stroke="currentColor"/>')
            else:
                out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{t/2:.3f}"/>')
    return "\n".join(out)

def outline():
    s = (GV / "lpg-sensor-Edge_Cuts.svg").read_text(encoding="utf-8")
    segs = [((float(a), float(b)), (float(c), float(d))) for a, b, c, d in
            re.findall(r"M([\d.]+) ([\d.]+)\s*L([\d.]+) ([\d.]+)", s)]
    pts = [segs[0][0], segs[0][1]]; segs = segs[1:]
    while segs:
        for i, (p, q) in enumerate(segs):
            if p == pts[-1]: pts.append(q); break
            if q == pts[-1]: pts.append(p); break
        else: raise SystemExit("outline not closed")
        segs.pop(i)
    return "M" + "L".join(f"{x:g} {y:g}" for x, y in pts[:-1]) + "Z"

edge = outline()
L = {n: body(n) for n in ("F_Cu", "B_Cu", "F_Mask", "B_Mask", "F_Silkscreen", "B_Silkscreen")}
holes = drills()

side = lambda s: f'''<g class="gside" data-side="{s}"{' style="display:none"' if s == "B" else ''}>
<mask id="gvm{s}" maskUnits="userSpaceOnUse" x="-1" y="-1" width="122" height="52"><path d="{edge}" fill="#fff"/><g style="color:#000">{L[s + "_Mask"]}</g></mask>
<g data-layer="cu" style="color:var(--gv-cu)">{L[s + "_Cu"]}</g>
<path data-layer="mask" d="{edge}" fill="var(--gv-mask)" mask="url(#gvm{s})"/>
<g data-layer="silk" style="color:var(--gv-silk)">{L[s + "_Silkscreen"]}</g>
</g>'''

svg = f'''<svg id="gvsvg" viewBox="-2 -2 124 54" style="width:100%;height:100%;display:block;cursor:grab" role="img" aria-label="Gerber view of the PCB, layer by layer">
<g id="gvflip">
<path d="{edge}" fill="var(--gv-fr4)"/>
{side("F")}
{side("B")}
<g id="gvholes" data-layer="drill" style="color:var(--gv-hole)">{holes}</g>
<path data-layer="edge" d="{edge}" fill="none" stroke="var(--gv-edge)" stroke-width="0.25" vector-effect="non-scaling-stroke"/>
</g>
</svg>'''

html = f'''  <h4 id="gerberview" style="font:600 17px Inter,sans-serif;margin:28px 0 4px">Gerber view</h4>
  <p class="note" style="margin-top:0">The layers in the Gerber zip, drawn from the same board: copper, solder mask, silkscreen and the drill holes. Flip it to see the bottom as you&rsquo;d hold it.</p>
  <div id="gvwrap" style="--gv-fr4:#c9b27c;--gv-cu:#d9a441;--gv-mask:rgba(18,92,52,.86);--gv-silk:#f4f4ee;--gv-hole:#1b1f23;--gv-edge:#e8c24a;position:relative;aspect-ratio:124/54;max-width:900px;margin-top:12px;border-radius:12px;overflow:hidden;background:#101418;touch-action:none">
{svg}
  </div>
  <div class="vctl" style="max-width:900px">
    <span role="group" aria-label="Side" style="display:flex;gap:8px"><button type="button" id="gvtop" aria-pressed="true">Top</button><button type="button" id="gvbot" aria-pressed="false">Bottom</button></span>
    <label><input type="checkbox" data-gv="cu" checked> Copper</label>
    <label><input type="checkbox" data-gv="mask" checked> Solder mask</label>
    <label><input type="checkbox" data-gv="silk" checked> Silkscreen</label>
    <label><input type="checkbox" data-gv="drill" checked> Drill holes</label>
    <button type="button" id="gvreset">Reset view</button>
  </div>
  <p class="note">Drag to move it, scroll or pinch to zoom. Files: <code>F_Cu.gtl</code> and <code>B_Cu.gbl</code> copper, <code>F_Mask.gts</code> and <code>B_Mask.gbs</code> mask, <code>F_Silkscreen.gto</code> and <code>B_Silkscreen.gbo</code> silkscreen, <code>Edge_Cuts.gm1</code> outline, <code>PTH.drl</code> and <code>NPTH.drl</code> holes (the fuse clips&rsquo; four are slots).</p>
'''
pathlib.Path("gerber_view.html").write_text(html, encoding="utf-8")
print(len(html), "chars;", holes.count("<"), "holes")

# controls script, kept in gerber_view.js
pathlib.Path("gerber_view.html").write_text(html + "  <script>\n" + pathlib.Path("web/gerber-view.js").read_text(encoding="utf-8") + "  </script>\n", encoding="utf-8")
