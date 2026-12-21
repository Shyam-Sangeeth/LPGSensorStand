"""Dimensioned top view and drilling list for the base plate (the stand's 16 in, 17 mm MDF board), into base_section.html."""
import math

A = 300                    # the guide blocks are made for a 300 mm foot ring
RING = 269.1               # yours: 84.5 cm round it / pi
GR = A / 2 + 2 + 9          # guide-block screw radius
S = 406.4                  # board side: 16 in
C = S / 2                  # centre, measured from the bottom-left corner
k = 1.27                   # px per mm
ox, oy = 150, 90           # board's top-left corner in px
X = lambda x: ox + k * x                    # x from the board's left edge
Y = lambda y: oy + k * (S - y)              # y from the board's bottom edge (up)

def T(x, y, text, anchor="start", cls="", style=""):
    c = f' class="{cls}"' if cls else ""
    st = f' style="{style}"' if style else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}"{c}{st}>{text}</text>'
def line(x1, y1, x2, y2, extra='stroke="var(--mute)" stroke-width="1"'):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" {extra}/>'
def dim(x1, y1, x2, y2, text, tx, ty, anchor="middle"):
    return (line(x1, y1, x2, y2, 'stroke="currentColor" stroke-width="1" marker-start="url(#bpa)" marker-end="url(#bpa)"')
            + T(tx, ty, text, anchor))
def hole(x, y, r_px, fill="var(--bg)"):
    return f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="{r_px}" fill="{fill}" stroke="currentColor" stroke-width="1.3"/>'

g = []
g.append('<defs><marker id="bpa" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>')
g.append(f'<rect x="{X(0)}" y="{Y(S)}" width="{k*S:.1f}" height="{k*S:.1f}" fill="#c99a62" fill-opacity=".55" stroke="currentColor" stroke-width="1.6"/>')
# where things go (light outlines)
g.append(f'<circle cx="{X(C)}" cy="{Y(C)}" r="{k*RING/2:.1f}" fill="none" stroke="var(--red)" stroke-width="1.4" stroke-dasharray="7 5"/>')
g.append(f'<circle cx="{X(C)}" cy="{Y(C)}" r="{k*43:.1f}" fill="none" stroke="#3b74c4" stroke-width="1.4" stroke-dasharray="4 3"/>')
for a in (0, 90, 180, 270):                                   # guide block outlines
    r0, r1 = A / 2 + 2, A / 2 + 16
    a0, a1 = math.radians(a - 15), math.radians(a + 15)
    p = lambda r, t: (X(C + r * math.cos(t)), Y(C + r * math.sin(t)))
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = p(r0, a0), p(r0, a1), p(r1, a1), p(r1, a0)
    g.append(f'<path d="M{x0:.1f} {y0:.1f} A{k*r0:.1f} {k*r0:.1f} 0 0 0 {x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f} A{k*r1:.1f} {k*r1:.1f} 0 0 1 {x3:.1f} {y3:.1f} Z" fill="#e8742c" fill-opacity=".35" stroke="#e8742c" stroke-width="1"/>')
for sx in (-1, 1):                                            # load-cell holders, underneath
    for sy in (-1, 1):
        cx, cy = C + sx * (C - 35), C + sy * (C - 35)
        g.append(f'<rect x="{X(cx - 30):.1f}" y="{Y(cy + 30):.1f}" width="{k*60:.1f}" height="{k*60:.1f}" fill="#c99a62" fill-opacity=".5" stroke="#7a5634" stroke-width="1" stroke-dasharray="2 2"/>')
        for dx, dy in ((22, -22), (-22, 22)):                 # the spacer's own screws, up into the board
            g.append(f'<circle cx="{X(cx + dx):.1f}" cy="{Y(cy + dy):.1f}" r="3.2" fill="var(--bg)" stroke="currentColor" stroke-width="1.3"/>')
        g.append(f'<rect x="{X(cx - 27):.1f}" y="{Y(cy + 27):.1f}" width="{k*54:.1f}" height="{k*54:.1f}" fill="none" stroke="#3b74c4" stroke-width="1.3" stroke-dasharray="5 3"/>')
        g.append(f'<path d="M{X(cx)-6:.1f} {Y(cy):.1f} h12 M{X(cx):.1f} {Y(cy)-6:.1f} v12" stroke="#3b74c4" stroke-width="1.5"/>')
g.append(f'<rect x="{X(S):.1f}" y="{Y(C + 64.9):.1f}" width="{k*58.8:.1f}" height="{k*129.8:.1f}" fill="var(--steel)" fill-opacity=".5" stroke="currentColor" stroke-dasharray="5 3"/>')
g.append(f'<rect x="{X(S - 30):.1f}" y="{Y(C + 64.9):.1f}" width="{k*30:.1f}" height="{k*129.8:.1f}" fill="var(--steel)" fill-opacity=".35" stroke="currentColor" stroke-dasharray="3 3"/>')
bracket = [(S - 15, C + 64.9 - lx) for lx in (16, 40, 90, 113.8)]
for x, y in bracket: g.append(f'<path d="M{X(x)-5:.1f} {Y(y):.1f} h10 M{X(x):.1f} {Y(y)-5:.1f} v10" stroke="currentColor" stroke-width="1.5"/>')
# holes
g.append(hole(C, C, k * 27))
sleeve = [(C + 37 * math.cos(math.radians(a)), C + 37 * math.sin(math.radians(a))) for a in (60, 180, 300)]
for x, y in sleeve: g.append(hole(x, y, 3.2))
housing = [(C + 37 * math.cos(math.radians(a)), C + 37 * math.sin(math.radians(a))) for a in (0, 120, 240)]
for x, y in housing: g.append(f'<path d="M{X(x)-5:.1f} {Y(y):.1f} h10 M{X(x):.1f} {Y(y)-5:.1f} v10" stroke="#3b74c4" stroke-width="1.5"/>')
guides = []
for a in (0, 90, 180, 270):
    for d in (-7.5, 7.5):
        t = math.radians(a + d); guides.append((C + GR * math.cos(t), C + GR * math.sin(t)))
for x, y in guides: g.append(hole(x, y, 3.2))

# dimensions
lab = []
lab.append(dim(X(0), Y(0) + 34, X(S), Y(0) + 34, f"{S:.0f}", X(C), Y(0) + 28))
lab.append(dim(X(0) - 34, Y(0), X(0) - 34, Y(S), "", 0, 0))
lab.append(T(X(0) - 40, Y(C) + 4, f"{S:.0f}", "end"))
lab.append(dim(X(0), Y(0) + 62, X(C), Y(0) + 62, f"{C:.0f} to the centre", X(C / 2), Y(0) + 56))
lab.append(dim(X(0), Y(S) - 18, X(35), Y(S) - 18, "35", X(17.5), Y(S) - 24))
lab.append(line(X(35), Y(S - 35), X(35), Y(S) - 24))
lab.append(dim(X(S) - k * 35, Y(S) - 18, X(S), Y(S) - 18, "35", X(S - 17.5), Y(S) - 24))
lab.append(line(X(S - 35), Y(S - 35), X(S - 35), Y(S) - 24))
lab.append(line(X(S - 35), Y(S - 35), X(S) + 18, Y(S - 35)))
lab.append(dim(X(S) + 14, Y(S), X(S) + 14, Y(S - 35), "", 0, 0))
lab.append(T(X(S) + 20, Y(S - 17.5) + 4, "35", "start"))
# leaders
def lead(px, py, tx, ty, text, anchor="start", cls="sm"):
    lab.append(line(px, py, tx, ty))
    lab.append(T(tx + (4 if anchor == "start" else -4), ty + 4, text, anchor, cls))
lead(X(C) - 10, Y(C) + 25, X(C) - 8, Y(C) + 104, "Ø54 hole through, for the sleeve", "end")
x, y = sleeve[1]; lead(X(x) - 2, Y(y) + 3, X(C) - 72, Y(C) + 80, "3 holes on a Ø74 circle: the sleeve's flange", "end")
x, y = guides[3]; lead(X(x) + 3, Y(y) - 3, X(x) + 40, Y(S) - 50, f"2 holes per guide block, {GR:.0f} from the centre, 15° apart")
lab.append(T(X(C + 70), Y(C - 112), f"your foot ring, Ø{RING:.0f}", "middle", "sm", "fill:var(--red)"))
lab.append(T(X(S) - 8, Y(35) - 76, "MDF spacer and", "end", "sm"))
lab.append(T(X(S) - 8, Y(35) - 62, "load-cell holder,", "end", "sm"))
lab.append(T(X(S) - 8, Y(35) - 48, "underneath (×4)", "end", "sm"))
lab.append(T(X(S) + k * 29.4, Y(C) - 6, "box", "middle", "b"))
lab.append(T(X(S) + k * 29.4, Y(C) + 12, "beside", "middle", "sm"))
lab.append(T(X(S) + k * 29.4, Y(C) + 26, "the edge", "middle", "sm"))
lab.append(T(X(S) + k * 58.8 + 12, Y(C) - 20, "bracket, under", "start", "sm"))
lab.append(T(X(S) + k * 58.8 + 12, Y(C) - 4, "the board: 4", "start", "sm"))
lab.append(T(X(S) + k * 58.8 + 12, Y(C) + 12, "screws, 15 in", "start", "sm"))
lab.append(T(X(S) + k * 58.8 + 12, Y(C) + 28, "from this edge", "start", "sm"))
W = X(S) + k * 58.8 + 120
H = Y(0) + 80
svg = (f'<svg viewBox="0 0 {W:.0f} {H:.0f}" role="img" aria-label="Top view of the base plate, {S:.0f} by {S:.0f} mm, with its holes: '
       f'a 54 mm hole in the centre, three sleeve screws on a 74 mm circle, two screws for each of the four guide blocks {GR:.0f} mm from '
       f'the centre, the four MDF spacers and load-cell holders underneath 35 mm in from each corner, two screws per spacer, and the box on the right-hand edge.">'
       + "".join(g) + "".join(lab) + "</svg>")

def p(x, y): return f"{x:.0f}, {y:.0f}"
rows = [
    ("Centre", p(C, C), "Ø54, right through (a 54 mm hole saw)"),
    ("Sleeve's flange (3), on top", " · ".join(p(x, y) for x, y in sleeve), "4 &times; 16 screws, Ø3 pilot 12 deep"),
    ("Spring housing (3), underneath", "on the same Ø74 circle, between the flange's: mark them through the housing", "4 &times; 16 screws, Ø3 pilot 12 deep"),
    ("Guide blocks (8)", " · ".join(p(x, y) for x, y in guides), "4 &times; 25 screws, Ø3 pilot 12 deep"),
    ("MDF spacers (8), underneath", " · ".join(p(cx + dx, cy + dy) for cx in (35, S - 35) for cy in (35, S - 35) for dx, dy in ((-22, 22), (22, -22))) + ": 2 per spacer, centres 35 in from each corner, as seen from the top", "4 &times; 30 screws, Ø3 pilot 12 deep, plus glue"),
    ("Load-cell holders (8), into the spacers", "mark the 2 screws through each holder, on the spacer's other diagonal", "4 &times; 16 screws, Ø3 pilot 12 deep"),
    ("Box bracket (4), underneath", f"{S - 15:.0f} across, at " + ", ".join(f"{y:.0f}" for _, y in sorted(bracket, key=lambda t: t[1])) + " up: easier to mark through the bracket", "4 &times; 16 screws, Ø3 pilot 12 deep"),
]
table = ('<div class="scroll"><table><thead><tr><th>Holes</th><th>Where: mm from the bottom-left corner (across, up), top face up</th><th>Size</th></tr></thead><tbody>'
         + "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows) + "</tbody></table></div>")

html = f'''<div id="baseplate" style="margin-top:24px">
  <h3 style="font:600 20px Inter,sans-serif;margin:0 0 8px">Base plate</h3>
  <p><b>Your board: 16 &times; 16 in (406 mm square) MDF, 17 mm thick.</b> Anything from 370 mm square up works. 16 in leaves {S/2 - A/2 - 16:.0f} mm of board outside the guide blocks, and room for the load-cell holders in the corners, clear of the foot ring. Cut the four 60 mm spacers that go under the holders from the offcuts. 17 mm MDF bends less than 0.5 mm under a full cylinder, and the load cells weigh correctly even if it bends.</p>
  <p><b>MDF has two weak points, so:</b></p>
  <ul class="tips">
    <li><b>Seal it before you fit anything.</b> Once water gets in, MDF swells and crumbles, starting at the edges and the screw holes, and kitchen floors get mopped. Give both faces and especially the four edges 2&ndash;3 coats of PU varnish or enamel paint, and put a drop of varnish in every drilled hole and let it dry before the screw goes in.</li>
    <li><b>Never screw into its edges.</b> Screws hold well in MDF's faces but split its edges. Everything here screws into a face: the box hangs on a bracket under the board.</li>
    <li><b>Use the screw lengths in the table.</b> The board is only 17 mm, so a screw longer than the part it holds plus about 13 mm comes out through the other face. Drill the Ø3 pilot holes first, or MDF bulges around the screw.</li>
  </ul>
  <figure style="margin-top:12px;max-width:940px;background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:14px">{svg}<figcaption>Top view, in millimetres: guide blocks for a 300 mm foot ring, on a 16 in board. Dashed: where the parts sit. The spacers, holders and box bracket go underneath: drill the spacers' screw holes (Ø4.5, countersunk on the holder's side) and mark through them.</figcaption></figure>
  {table}
  <p class="note">Mark the guide-block holes by standing the cylinder in the middle first: the blocks' inner faces should just touch its foot ring. The blocks are made for a 300 mm foot ring, so yours (269 mm) has about 15 mm of play each side.</p>
</div>
'''
open("base_section.html", "w", encoding="utf-8").write(html)
print("ok", S)
