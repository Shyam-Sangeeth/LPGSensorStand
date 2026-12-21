"""Builds the weighing-platform section (four half-bridge load cells + HX711) as HTML, into weigh_section.html."""

def T(x, y, text, anchor="start", cls="", style=""):
    c = f' class="{cls}"' if cls else ""
    st = f' style="{style}"' if style else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}"{c}{st}>{text}</text>'
def lead(x1, y1, x2, y2):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="var(--mute)" stroke-width="1"/>'

# ---------- side view: the stand on four load-cell feet ----------
k = 1.6
wx, wy = 40, 420          # board's left edge, and the floor
W = 406.4                 # 16 in board
BT = 17                   # 17 mm MDF
X = lambda x: wx + k * x
Y = lambda z: wy - k * z
def WR(x, z, w, h, style, rx=0):
    return f'<rect x="{X(x):.1f}" y="{Y(z + h):.1f}" width="{k*w:.1f}" height="{k*h:.1f}" rx="{rx}" style="{style}"/>'
def foot_path(c, X, Y):
    pts = [(c - 15, 0), (c + 15, 0), (c + 15, 3), (c + 6, 11), (c + 6, 14), (c - 6, 14), (c - 6, 11), (c - 15, 3)]   # 14 tall
    return '<polygon points="' + " ".join(f"{X(a):.1f},{Y(b):.1f}" for a, b in pts) + '" style="fill:#2b2f33;stroke:currentColor;stroke-width:1"/>'
def corner(c, X, Y, WR):
    out = [foot_path(c, X, Y)]
    out.append(WR(c - 4, 12.5, 8, 1.2, "fill:#c9ced4;stroke:currentColor;stroke-width:1"))     # bump
    out.append(WR(c - 17, 13.7, 34, 6.6, "fill:#c9ced4;stroke:currentColor;stroke-width:1"))   # cell
    out.append(WR(c - 27, 20.3, 54, 4, plastic))                                               # holder base
    out.append(WR(c - 13, 20.3, 26, 2, "fill:var(--bg);stroke:currentColor;stroke-width:0.8"))     # gap over the middle
    out.append(WR(c - 20.3, 16.3, 3, 4, plastic)); out.append(WR(c + 17.3, 16.3, 3, 4, plastic))  # walls
    out.append(WR(c - 30, 24.3, 60, SP, wood))                                                 # MDF spacer
    return out
wood = "fill:#b8895a;opacity:.9;stroke:#7a5634;stroke-width:1"
plastic = "fill:#3b74c4;stroke:currentColor;stroke-width:1"
SP = 17                                       # an MDF spacer, 60 mm square, between each holder and the board
bt = 24.3 + SP                                # board underside: 14 mm feet, cells, holders and the spacers
top = bt + BT
g, lab = [], []
g.append(f'<line x1="{wx-30}" y1="{Y(0):.1f}" x2="{X(W+70):.1f}" y2="{Y(0):.1f}" stroke="var(--mute)" stroke-width="1.5"/>')
for c in (35, W - 35):
    g += corner(c, X, Y, WR)
g.append(WR(0, bt, W, BT, wood))
cx = W / 2
A = 300                                       # the guide blocks are made for a 300 mm foot ring
RING = 269.1                                  # yours
g.append(WR(cx - 43, top, 86, 3, plastic))                                                     # the sleeve's flange
g.append(WR(cx - 43, bt - 3, 86, 3, plastic)); g.append(WR(cx - 29.6, bt - 19.5, 59.2, 16.5, plastic))   # spring housing
g.append(WR(cx - 20, top + 3, 40, 12, "fill:#e8742c"))                                       # the cup, pushed down
for x in (cx - A / 2 - 16, cx + A / 2 + 2):
    g.append(WR(x, top, 14, 16, "fill:#e8742c"))
fl, fr = cx - RING / 2, cx + RING / 2
g.append(f'<path d="M{X(fl):.1f} {Y(top):.1f} L{X(fl):.1f} {Y(top+60):.1f} M{X(fr):.1f} {Y(top):.1f} L{X(fr):.1f} {Y(top+60):.1f}" stroke="var(--red)" stroke-width="3" fill="none"/>')
g.append(f'<path d="M{X(cx-157):.1f} {Y(top+175):.1f} L{X(cx-157):.1f} {Y(top+85):.1f} Q{X(cx):.1f} {Y(top+2*17-85):.1f} {X(cx+157):.1f} {Y(top+85):.1f} L{X(cx+157):.1f} {Y(top+175):.1f}" stroke="var(--red)" stroke-width="3" fill="var(--red)" fill-opacity=".08"/>')
# the box on the board's right edge, and the load cells' wires under the board
g.append(WR(W, bt, 10, BT, "fill:var(--steel);stroke:currentColor;stroke-width:1.2"))
g.append(WR(W - 30, bt - 6, 40, 6, "fill:var(--steel);stroke:currentColor;stroke-width:1.2"))   # bracket under the board
g.append(WR(W, top, 59, 38, "fill:var(--steel);stroke:currentColor;stroke-width:1.5"))
g.append(f'<polyline points="{X(W-35+21):.1f},{Y(22):.1f} {X(W+5):.1f},{Y(22):.1f} {X(W+5):.1f},{Y(top+4):.1f}" fill="none" stroke="#d24b3e" stroke-width="3"/>')
g.append(f'<polyline points="{X(35+21):.1f},{Y(22):.1f} {X(67):.1f},{Y(22):.1f} {X(67):.1f},{Y(bt-1.5):.1f} {X(W-67):.1f},{Y(bt-1.5):.1f} {X(W-67):.1f},{Y(22):.1f} {X(W-35+21):.1f},{Y(22):.1f}" fill="none" stroke="#d24b3e" stroke-width="3" stroke-dasharray="6 4"/>')
lab.append(T(X(W + 29.5), Y(top + 38) - 10, "the box", "middle", "b"))
lab.append(T(X(W + 29.5), Y(top + 22), "HX711 +", "middle", "sm", "fill:#10161c"))
lab.append(T(X(W + 29.5), Y(top + 22) + 16, "ESP-01", "middle", "sm", "fill:#10161c"))
lab.append(T(X(cx), Y(top + 130), "cylinder", "middle", "b"))
lab.append(T(X(cx), Y(top + 130) + 18, "about 30 kg full, 16 kg empty", "middle", "sm"))
lab.append(T(X(cx), Y(bt + 9) + 5, "the stand's board", "middle", "wood"))
lab.append(lead(X(cx + 30), Y(top + 2), X(cx + 60), Y(top + 52))); lab.append(T(X(cx + 61), Y(top + 52) - 4, "ultrasonic stand", "start", "sm"))
lab.append(lead(X(35), Y(5), X(35) + 30, Y(0) + 22)); lab.append(T(X(35) + 34, Y(0) + 26, "a load-cell foot and MDF spacer at each corner (detail below)", "start", "sm"))
lab.append(T(X(W), Y(0) + 48, "dashed: the cells' wires, under the board to the box", "end", "sm"))
svg_side = ('<svg viewBox="0 0 860 480" role="img" aria-label="Side view of the stand on four load-cell feet. The board stands '
            'on a load cell near each corner, each in a printed holder screwed to an MDF spacer under the board, with a printed foot on its centre bump. '
            'The cylinder stands on the board, so its whole weight goes through the four cells. The ultrasonic stand can stay '
            'in the centre, and the cells\' wires run under the board to the HX711 in the box on the board\'s edge.">'
            + "".join(g) + "".join(lab) + "</svg>")

# ---------- corner detail ----------
k2 = 5.0
X2 = lambda x: 40 + k2 * x
Y2 = lambda z: 390 - k2 * z
def WR2(x, z, w, h, style, rx=0):
    return f'<rect x="{X2(x):.1f}" y="{Y2(z + h):.1f}" width="{k2*w:.1f}" height="{k2*h:.1f}" rx="{rx}" style="{style}"/>'
d, dl = [], []
d.append(f'<line x1="0" y1="{Y2(0):.1f}" x2="{X2(76):.1f}" y2="{Y2(0):.1f}" stroke="var(--mute)" stroke-width="1.5"/>')
d.append(WR2(0, bt, 72, BT, wood))
d += corner(35, X2, Y2, WR2)
d.append(WR2(13, 0, 44, 1, "fill:#555"))  # rubber pad
dl.append(T(X2(56), Y2(bt + 9) + 5, "board", "middle", "wood"))
dl.append(T(X2(35), 50, "One corner, from the side", "middle", "b"))
def L2(px, pz, tx, tz, text, anchor):
    dl.append(lead(X2(px), Y2(pz), X2(tx), Y2(tz)))
    dl.append(T(X2(tx) + (6 if anchor == "start" else -6), Y2(tz) + 4, text, anchor, "sm"))
L2(60, 34, 84, 37, "MDF spacer, 60 mm square: glued, and 2 screws (4 × 30) up into the board", "start")
L2(60, 22, 84, 29, "holder, 2 screws (4 × 16) into the spacer", "start")
L2(40, 21.3, 84, 23, "2 mm gap: the centre flexes up into it", "start")
L2(48, 16, 84, 16.5, "load cell, frame against the holder, bump down", "start")
L2(39, 10, 84, 9, "foot, 14 tall: its dimple holds the bump; only the bump touches it", "start")
L2(48, 0.5, 84, 0.5, "stick-on rubber pad", "start")
svg_corner = ('<svg viewBox="0 0 900 410" role="img" aria-label="Close-up of one corner. A 17 mm MDF spacer is glued and '
              'screwed under the board, and a printed holder is screwed under the spacer. The load cell sits in it with its centre bump facing down, its frame against the holder, and a 2 mm gap '
              'above its middle. A printed foot with a rubber pad stands on the floor; a dimple in its top holds the bump.">'
              + "".join(d) + "".join(dl) + "</svg>")

# ---------- wiring: four half bridges into one full bridge ----------
cells = {1: (150, 90), 2: (430, 90), 3: (430, 300), 4: (150, 300)}   # top view: 1 front-left, going round
names = {1: "front left", 2: "front right", 3: "back right", 4: "back left"}
taps = {1: "E+", 2: "A+", 3: "E−", 4: "A−"}
WHITE, BLACK, RED = "#e8e8e8", "#3a3f45", "#d24b3e"
s = []
s.append('<rect x="110" y="50" width="360" height="290" rx="8" fill="none" stroke="var(--line)" stroke-width="2" stroke-dasharray="6 5"/>')
s.append(T(290, 40, "platform, seen from above", "middle", "sm"))
# joins: 1-2 white, 2-3 black, 3-4 white, 4-1 black
def wire(pts, col, w=4):
    return '<polyline points="' + " ".join(f"{a},{b}" for a, b in pts) + f'" fill="none" stroke="{col}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'
outline = "stroke:var(--ink);stroke-width:1.2"
s.append(wire([(176, 78), (404, 78)], WHITE, 5)); s.append(wire([(176, 78), (404, 78)], "var(--ink)", 1))
s.append(wire([(442, 116), (442, 274)], BLACK, 5))
s.append(wire([(404, 312), (176, 312)], WHITE, 5))
s.append(wire([(138, 274), (138, 116)], BLACK, 5))
for n, (x, y) in cells.items():
    s.append(f'<rect x="{x-26}" y="{y-26}" width="52" height="52" rx="4" fill="#c9ced4" stroke="currentColor" stroke-width="1.5"/>')
    s.append(f'<circle cx="{x}" cy="{y}" r="7" fill="#9aa3ad" stroke="currentColor"/>')
    s.append(T(x, y + 4, str(n), "middle", "", "font-weight:600;fill:#10161c"))
# white/black stubs at the right corners
s.append(wire([(150, 64), (176, 78)], WHITE, 4)); s.append(wire([(430, 64), (404, 78)], WHITE, 4))
s.append(wire([(456, 90), (442, 116)], BLACK, 4)); s.append(wire([(456, 300), (442, 274)], BLACK, 4))
s.append(wire([(150, 326), (176, 312)], WHITE, 4)); s.append(wire([(430, 326), (404, 312)], WHITE, 4))
s.append(wire([(124, 300), (138, 274)], BLACK, 4)); s.append(wire([(124, 90), (138, 116)], BLACK, 4))
# centre taps to the HX711
hx = (620, 130)
pins = ["E+", "E−", "A−", "A+"]
py = {p: hx[1] + 34 + i * 30 for i, p in enumerate(pins)}
s.append(f'<rect x="{hx[0]}" y="{hx[1]}" width="120" height="150" rx="8" fill="#7a3f8f" stroke="currentColor" stroke-width="1.5"/>')
s.append(T(hx[0] + 60, hx[1] + 20, "J3 on the PCB", "middle", "b", "fill:#fff"))
for p, yy in py.items():
    s.append(f'<circle cx="{hx[0]}" cy="{yy}" r="4.5" fill="#fff"/>')
    s.append(T(hx[0] + 12, yy + 4, p, "start", "b", "fill:#fff"))
for n, (x, y) in cells.items():
    dx, dy = (1 if x < 290 else -1), (1 if y < 195 else -1)
    ex, ey = x + dx * 62, y + dy * 46
    s.append(wire([(x + dx * 8, y + dy * 6), (ex, ey)], RED, 4))
    s.append(f'<rect x="{ex-22}" y="{ey-13}" width="44" height="26" rx="13" fill="var(--bg)" stroke="{RED}" stroke-width="2"/>')
    s.append(T(ex, ey + 5, taps[n], "middle", "b"))
for p_, yy in py.items():
    s.append(wire([(hx[0] - 40, yy), (hx[0], yy)], RED, 4))
s.append(T(290, 375, "white joins white and black joins black, around the square; each red goes to the J3 pin named on it", "middle", "sm"))
s.append(T(hx[0] + 60, hx[1] + 172, "swap A+ and A− if the", "middle", "sm"))
s.append(T(hx[0] + 60, hx[1] + 188, "weight reads negative", "middle", "sm"))
svg_wire = ('<svg viewBox="0 0 780 390" role="img" aria-label="Wiring of four three-wire load cells into one bridge. Seen from '
            'above, cells 1 front left, 2 front right, 3 back right and 4 back left. Cells 1 and 2 have their white wires joined, '
            '2 and 3 their black wires, 3 and 4 their white wires, and 4 and 1 their black wires. The red centre wires go to the '
            'HX711: cell 1 to E+, cell 3 to E minus, cell 2 to A+, cell 4 to A minus.">' + "".join(s) + "</svg>")

h3 = 'style="font:600 18px Inter,sans-serif;margin:0 0 8px"'
h3b = 'style="font:600 18px Inter,sans-serif;margin:18px 0 8px"'
html = f'''<section class="band" id="weigh">
<div class="wrap">
  <h2>Load-cell feet: weigh the cylinder too</h2>
  <p>The stand&rsquo;s four feet are load cells, so it weighs the cylinder too: the gas left is what the cylinder weighs now minus what it weighed empty. This second reading works on steel and composite cylinders alike, needs no grease and doesn't care where the cylinder's bottom dome is, so it backs up the ultrasonic one.</p>
  <p>It works the way a bathroom scale does: a cell under each corner of the board, standing on a printed foot, so the board, the cylinder and everything on them rest on the four cells. The cells are the square 50 kg half-bridge kind; one alone is only half of a measuring bridge, so four are wired together into one, read by the HX711 on the <a href="#pcb">PCB</a>.</p>
  <figure style="margin-top:20px">{svg_side}<figcaption>To scale, drawn for your cylinder (foot ring 269 mm, B = 17 mm) in guide blocks made for 300 mm.</figcaption></figure>
  <figure style="margin-top:20px">{svg_corner}<figcaption>A corner, enlarged. The spacers lift the board 41 mm off the floor, which leaves about 22 mm under the spring housing.</figcaption></figure>
  <h3 style="font:600 18px Inter,sans-serif;margin:28px 0 8px">Wiring the four cells</h3>
  <figure style="max-width:900px">{svg_wire}</figure>
  <div class="two" style="margin-top:28px">
    <div>
      <h3 style="font:600 18px Inter,sans-serif;margin:0 0 8px">Parts</h3>
      <ul class="tips">
        <li><b>4 load cells,</b> 50 kg half-bridge, 3 wires each. Together they take 200 kg; a full domestic cylinder is about 30 kg.</li>
        <li><b>1 HX711 module.</b> It plugs into the two sockets on the <a href="#pcb">PCB</a>, which powers it from 3.3 V.</li>
        <li><b>4 holders and 4 feet,</b> printed (<code>cell_holder.stl</code>, <code>cell_foot.stl</code>). Drawn for 34 &times; 34 &times; 7.8 mm cells: check yours before printing.</li>
        <li><b>4 stick-on rubber bumpers,</b> 20 mm across, under the feet, so the stand doesn't slide.</li>
        <li><b>4 MDF spacers,</b> 60 &times; 60 mm, cut from the board's 17 mm offcuts, with 8 wood screws, 4 &times; 30 mm, and wood glue.</li>
              </ul>
      <h3 style="font:600 18px Inter,sans-serif;margin:18px 0 8px">Putting it together</h3>
      <ol class="steps" style="margin-top:8px">
        <li><span>Turn the board upside down. Glue a spacer with its centre 35 mm in from each corner, and screw it down with 2 countersunk 4 &times; 30 mm screws on one diagonal, 22 mm from its centre each way: they go 13 mm into the board, and anything longer than 34 mm comes out through its top. Paint or varnish the spacers' edges like the board.</span></li>
        <li><span>Screw a holder onto each spacer, centred, with its wire slot facing the edge where the box goes and its 2 screws (4 &times; 16 mm) on the other diagonal, so they miss the spacer's screws.</span></li>
        <li><span>Drop a cell into each holder, centre bump facing you (it will face the floor), all four the same way. Hold each one in with a dot of hot glue on two corners of its frame. Keep glue off the middle: it has to flex.</span></li>
        <li><span>Stick a rubber bumper under each foot, put a dab of silicone or hot glue in its dimple and press it onto the bump. Check that the foot touches only the bump, not the cell's frame.</span></li>
        <li><span>Run each cell's wires up the side of its spacer and along the board's underside to the box, stapled or taped down.</span></li>
        <li><span>Turn the board over. It should stand on the four feet and nothing else: no cable or the box may touch the floor.</span></li>
      </ol>
    </div>
    <div>
      <h3 style="font:600 18px Inter,sans-serif;margin:0 0 8px">Which wire is which</h3>
      <p class="note">Each cell has two ends and a centre wire. On most of these cells the centre is <b>red</b> and the ends are white and black, but sellers differ, so check with a multimeter: the two wires with the most resistance between them (about 2 k&Omega;) are the ends, and the third is the centre (about 1 k&Omega; to each end). Whichever colours yours use, join the same-colour ends around the square as drawn.</p>
      <div class="scroll"><table>
        <thead><tr><th>Cell wire</th><th>PCB terminal J3</th></tr></thead>
        <tbody>
          <tr><td>Cell 1 centre</td><td>E+</td></tr>
          <tr><td>Cell 3 centre</td><td>E&minus;</td></tr>
          <tr><td>Cell 2 centre</td><td>A+</td></tr>
          <tr><td>Cell 4 centre</td><td>A&minus;</td></tr>
        </tbody>
      </table></div>
      <p class="note">Number the corners as seen from above, with the board the right way up. Cells 1 and 3 (E+ and E&minus;) sit at opposite corners, and so do cells 2 and 4. Solder the joins and cover them with heat-shrink. J3&rsquo;s pins are printed E+, E&minus;, A&minus;, A+ on the board: match the labels, not this table&rsquo;s order. The board takes them on to the HX711, whose B&plusmn; pins stay unused, and powers and reads it.</p>
    </div>
  </div>
  <div style="margin-top:28px;max-width:760px">
      <h3 style="font:600 18px Inter,sans-serif;margin:0 0 8px">Good to know</h3>
      <ul class="tips">
        <li><b>Keep it free.</b> The cylinder must not lean on a wall or cabinet, and the regulator hose and the box's power cord should hang loose: anything that holds up or pulls on the stand changes the reading.</li>
        <li><b>Expect about &plusmn;100 g</b> from four bathroom-scale cells once they have settled, under 1% of a full cylinder's gas. Readings drift a little with temperature, so let it sit a minute after a cylinder goes on.</li>
        <li><b>Set cylinders down gently.</b> Each cell takes 50 kg, and a 30 kg cylinder dropped onto one edge can briefly put most of its weight on one or two of them. The gap over each cell's middle is only 2 mm, so a cell that's pushed too far bottoms out before it bends for good.</li>
      </ul>
  </div>
</div>
</section>
'''
open("weigh_section.html", "w", encoding="utf-8").write(html)
print("ok")
