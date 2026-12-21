"""Draws the electronics box for the PCB (top view, lid off, and a side section through the cable hole) from the sizes
in lpg-stand.scad (electronics = "pcb") and the part outlines in pcb/lpg-sensor.kicad_pcb. Writes <!--TOP-->svg<!--SIDE-->svg."""
import sys

K = 3.6                       # px per mm in the top view
L, D, H = 149.8, 58.8, 35.0   # box outside, without the lid
X0, Y0 = 129.4, 4.4           # a KiCad point (x, y) is at box (X0 - x, Y0 + y): the board is turned 180 degrees

def kb(x, y):
    return X0 - x, Y0 + y

def T(x, y, text, anchor="start", cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}"{c}>{text}</text>'

def lead(x1, y1, x2, y2):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="var(--mute)" stroke-width="1"/>'

wall = "fill:var(--steel);stroke:currentColor;stroke-width:1.5"

# ---------- top view ----------
ox, oy = 150, 190
P = lambda x, y: (ox + K * x, oy + K * y)

def R(x, y, w, h, style):
    X, Y = P(x, y)
    return f'<rect x="{X:.1f}" y="{Y:.1f}" width="{K*w:.1f}" height="{K*h:.1f}" style="{style}"/>'

def RK(x0, x1, y0, y1, style):         # a KiCad box (x0..x1, y0..y1) in box coordinates
    bx0, by0 = kb(x1, y0)
    return R(bx0, by0, x1 - x0, y1 - y0, style)

top = []
top.append(R(-40, -34, L + 80, 34, "fill:#b8895a;opacity:.85"))                     # the board (MDF)
top.append(R(0, 0, L, D, wall))                                                     # box
top.append(R(2.4, 2.4, L - 4.8, D - 4.8, "fill:var(--bg)"))                         # inside
# slots for the lid's catches, in both long walls
for f in (0.25, 0.75):
    for y in (0, D - 2.4):
        top.append(R(f * L - 5.2, y + 0.6, 10.4, 1.2, "fill:var(--bg);stroke:currentColor;stroke-width:1"))
# the PCB, with its notch over the cable hole
pts = [kb(x, y) for x, y in [(0, 0), (58, 0), (58, 8), (68, 8), (68, 0), (120, 0), (120, 50), (0, 50)]]
top.append('<polygon points="' + " ".join("%.1f,%.1f" % P(x, y) for x, y in pts) + '" style="fill:#2f7d4f;stroke:#1f5236;stroke-width:1"/>')
# parts (outlines of their bodies from KiCad)
top.append(RK(19.3, 58.3, 13.2, 36.8, "fill:#24272b"))                              # HLK-5M03
top.append(RK(1.9, 12.8, 19.2, 30.2, "fill:#3aa05a;stroke:#1f5236;stroke-width:1"))  # J2 mains
top.append(RK(12.7, 16.9, 19.8, 31.8, "fill:#2a5bd7"))                              # varistor
top.append(RK(10.0, 30.0, 40.5, 45.5, "fill:#dfe9f2;stroke:#6a7680;stroke-width:1"))  # F1, the glass fuse
for x0 in (6.4, 29.6):
    top.append(RK(x0, x0 + 4, 39.6, 46.4, "fill:#b9bec4;stroke:#6a7680;stroke-width:1"))  # its two clips
top.append(RK(60.6, 66.3, 9.6, 21.9, "fill:#f1efe6;stroke:#6a6a6a;stroke-width:1"))  # J1, sensor
top.append(RK(69.5, 77.0, 2.2, 16.8, "fill:#3aa05a;stroke:#1f5236;stroke-width:1"))  # J3, load cells
top.append(RK(60.9, 67.9, 25.6, 31.9, "fill:#1f4f9b"))                              # C1
top.append(RK(78.0, 112.5, 27.35, 47.35, "fill:#2a7a3b;stroke:#c9e7c9;stroke-width:1"))  # HX711 module
top.append(RK(90.7, 116.0, 11.2, 26.2, "fill:#14233f;stroke:#8aa0c8;stroke-width:1"))    # ESP-01
# posts' pins through the board's holes
for x, y in [(3.5, 3.5), (116.5, 3.5), (3.5, 46.5), (116.5, 46.5)]:
    a, b = P(*kb(x, y))
    top.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{K*1.4:.1f}" style="{wall}"/>')
# the board's clips: two at each end
for y in (12.5, 37.5):
    for x in (9.4 - 1.8, 129.4 + 0.2):
        top.append(R(x, Y0 + y - 4, 1.6, 8, wall))
# cable gland in the far end wall, and the cord
top.append(R(L - 2.4 - 5, 19.4, 5, 20, "fill:#5a6570"))
top.append(R(L, 23.15, 11, 12.5, "fill:#5a6570;stroke:currentColor;stroke-width:1"))
a, b = P(L + 11, 29.4)
top.append(f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{a + 40:.1f}" y2="{b:.1f}" stroke="currentColor" stroke-width="6" stroke-linecap="round"/>')
for yk, col in ((27.54, "#7a4a24"), (22.46, "#2a5bd7")):           # live (brown) to pin 2, neutral (blue) to pin 1
    ex, ey = kb(1.9, yk)
    q = [P(L - 7.4, 29.4 + (0.8 if col == "#7a4a24" else -0.8)), P(ex + 4, ey), P(ex, ey)]
    top.append('<polyline points="' + " ".join("%.1f,%.1f" % c for c in q) + f'" fill="none" stroke="{col}" stroke-width="2.4" stroke-linecap="round"/>')
# the cable hole in the floor, under the notch
X, Y = P(62.4, 3)
top.append(f'<rect x="{X:.1f}" y="{Y:.1f}" width="{K*8:.1f}" height="{K*5:.1f}" fill="none" stroke="var(--red)" stroke-width="2" stroke-dasharray="5 3"/>')
# the bracket under the board (dashed), its 4 wood screws (+) and 2 M3 screws (o)
top.append(R(0, -30, L, 40, "fill:none;stroke:#10161c;stroke-width:1.4;stroke-dasharray:5 3"))
for x in (16, 45, 100, L - 16):
    a, b = P(x, -15)
    top.append(f'<path d="M{a-6:.1f} {b:.1f} h12 M{a:.1f} {b-6:.1f} v12" stroke="#10161c" stroke-width="2"/>')
for x in (28, L - 28):
    a, b = P(x, 5)
    top.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="4" fill="none" stroke="currentColor" stroke-width="1.6"/>')

lab = []
lab.append(T(ox - 136, oy - 90, "Board: the", "start", "wood")); lab.append(T(ox - 136, oy - 74, "cylinder is", "start", "wood")); lab.append(T(ox - 136, oy - 58, "on this side", "start", "wood"))
lab.append(T(ox, oy - K * 34 - 12, "Dashed: the bracket under the board. + 4 wood screws up into the board, o 2 M3 screws up into the box's plate", "start", "sm"))
a, b = P(L + 11, 29.4); lab.append(T(a + 4, b - 14, "230 V cord", "start", "b")); lab.append(T(a + 4, b + 24, "PG7 gland", "start", "sm"))
a, b = P(66.4, 3); lab.append(lead(a, b, a - 40, oy - 66)); lab.append(T(a - 42, oy - 70, "wires come up here, through the notch", "end", "wood"))
below = oy + K * D
r1, r2, r3 = below + 30, below + 66, below + 102
labels = [  # (part point in box coordinates, text x, row y, lines)
    (kb(110.0, 26.2), 215, r1, ["ESP-01: antenna end", "away from the mains"]),
    (kb(98.0, 47.35), 300, r2, ["HX711 module", "on two sockets"]),
    (kb(73.25, 16.8), 365, r1, ["J3: load cells"]),
    (kb(63.45, 21.9), 430, r2, ["J1: sensor"]),
    (kb(38.8, 36.8), 520, r1, ["HLK-5M03", "power module"]),
    (kb(7.35, 30.2), 650, r1, ["J2: 230 V in,", "openings to the gland"]),
    (kb(20.0, 45.5), 760, r2, ["F1: 1 A fuse"]),
]
for (x, y), tx, ty, lines in labels:
    a, b = P(x, y)
    lab.append(lead(a, b, tx, ty - 13))
    for n, t in enumerate(lines):
        lab.append(T(tx, ty + 16 * n, t, "middle", "sm"))
a, b = P(7.6, Y0 + 37.5 + 4); lab.append(lead(a, b, ox - 26, r3 - 13)); lab.append(T(ox - 30, r3, "clips hold the board's ends; pins locate it", "start", "sm"))
a, b = P(0.75 * L, D); lab.append(lead(a, b, 560, r3 - 13)); lab.append(T(560, r3, "slots for the lid's 4 catches", "middle", "sm"))
# dimensions
y0 = below + 130
lab.append(f'<line x1="{ox}" y1="{y0}" x2="{ox + K*L:.1f}" y2="{y0}" stroke="currentColor" marker-start="url(#bxa)" marker-end="url(#bxa)"/>')
lab.append(T(ox + K * L / 2, y0 - 6, "150", "middle"))
x0 = ox - 20
lab.append(f'<line x1="{x0:.1f}" y1="{oy}" x2="{x0:.1f}" y2="{below:.1f}" stroke="currentColor" marker-start="url(#bxa)" marker-end="url(#bxa)"/>')
lab.append(T(x0 - 8, oy + K * D / 2 + 4, "59", "end"))

defs = '<defs><marker id="bxa" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>'
svg_top = ('<svg viewBox="0 0 900 570" role="img" aria-label="Top view of the electronics box for the PCB, with its lid off. '
           'The board is along its back, and a bracket under the board, shown dashed, screws up into the board and into the box\'s plate. '
           'The PCB lies inside on four pins, held by two clips at each end. At the right-hand end, the 230 V cord comes in through a gland '
           'in the end wall, and its two wires go into the mains terminal J2, next to the fuse F1, the varistor and the HLK-5M03 power module. Towards '
           'the left are the sensor socket J1 and the load-cell terminal J3 beside a notch in the board over the hole the wires come up '
           'through, then the ESP-01 and the HX711 module. Slots in both long walls take the lid\'s catches.">'
           + defs + "".join(top) + "".join(lab) + "</svg>")

# ---------- side section through the cable hole (box x = 66.4, KiCad x = 63) ----------
K2 = 4.0
ox2, oy2 = 330, 200
Q = lambda y, z: (ox2 + K2 * y, oy2 - K2 * z)

def S(y, z, w, h, style):
    X, Y = Q(y, z + h)
    return f'<rect x="{X:.1f}" y="{Y:.1f}" width="{K2*w:.1f}" height="{K2*h:.1f}" style="{style}"/>'

side = []
side.append(S(-70, -17, 70, 17, "fill:#b8895a;opacity:.85"))                 # board, 17 mm MDF
side.append(S(-66, -34, 16, 17, "fill:#b8895a;opacity:.85"))                # MDF spacer
side.append(S(-66, -58.3, 16, 24.3, "fill:#3a3f45"))                         # a load-cell foot
X, Y = Q(-75, -58.3); X2, _ = Q(70, -58.3)
side.append(f'<line x1="{X:.1f}" y1="{Y:.1f}" x2="{X2:.1f}" y2="{Y:.1f}" stroke="var(--mute)" stroke-width="1.5"/>')  # floor
side.append(S(0, -17, 10, 17 + 3, wall))                                    # plate + floor root
side.append(S(-30, -23, 40, 3, wall))                                       # bracket, below the groove
side.append(S(8, -20, 2, 3, wall))                                          # bracket past the groove's end
side.append(S(0, 0, D, 3, wall))                                            # floor
side.append(S(0, 0, 2.4, H, wall))                                          # back wall
side.append(S(D - 2.4, 0, 2.4, H, wall))                                    # front wall
side.append(S(0, H, D, 2.4, "fill:var(--steel);opacity:.75;stroke:currentColor;stroke-width:1.5"))  # lid
side.append(S(3, -17, 5, 20, "fill:var(--bg)"))                              # cable hole
side.append(S(Y0 + 8, 9, 42, 1.6, "fill:#2f7d4f"))                           # the PCB, from the notch's end
side.append(S(Y0 - 0.0, 9, 8, 1.6, "fill:none;stroke:#2f7d4f;stroke-width:1;stroke-dasharray:3 2"))  # notch (no board here)
side.append(S(Y0 + 9.6, 10.6, 12.3, 7, "fill:#f1efe6;stroke:#6a6a6a;stroke-width:1"))   # J1 header
side.append(S(Y0 + 9.9, 17.6, 11.7, 3.5, "fill:#e4e0d4;stroke:#6a6a6a;stroke-width:1"))  # its plug
side.append(S(Y0 + 25.6, 10.6, 6.3, 6.3, "fill:#1f4f9b"))                    # C1, behind the cut
# lid catches (beside this cut, dashed) in the walls' slots
for y in (2.7, D - 2.7 - 1.6):
    side.append(S(y, H - 12, 1.6, 12, "fill:none;stroke:currentColor;stroke-width:1;stroke-dasharray:3 2"))
# a wood screw up through the bracket into the board (beside this cut, so dashed)
a, b = Q(-15, -23); _, c = Q(-15, -7)
side.append(f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{a:.1f}" y2="{c:.1f}" stroke="#10161c" stroke-width="3" stroke-dasharray="4 3"/>')
side.append(f'<path d="M{a-8:.1f} {b:.1f} L{a+8:.1f} {b:.1f} L{a+2:.1f} {b-7:.1f} L{a-2:.1f} {b-7:.1f} Z" fill="#10161c"/>')
# the sensor cable: under the board, along the groove, up the hole and the notch, into the plug from the top
pts = [Q(-50, -18.5), Q(3, -18.5), Q(5.5, -16), Q(5.5, 9), Q(7, 20), Q(12, 25), Q(17, 24.5), Q(19, 21.1)]
side.append('<polyline points="' + " ".join(f"{a:.1f},{b:.1f}" for a, b in pts) + '" fill="none" stroke="#d24b3e" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"/>')
sl = []
a, b = Q(-42, -8.5); sl.append(T(a, b + 5, "Board, 17 mm MDF", "middle", "wood"))
a, b = Q(-66, -26); sl.append(T(a - 6, b + 4, "spacer", "end", "sm"))
a, b = Q(-66, -47); sl.append(T(a - 6, b + 4, "foot", "end", "sm"))
a, b = Q(-70, -58.3); sl.append(T(a, b + 22, "wires: under the board from the centre hole and the load cells, then along a groove in the bracket", "start", "sm"))
a, b = Q(10, -8); sl.append(lead(a, b, 430, 244)); sl.append(T(434, 248, "plate: rests against the board's edge,", "start", "sm")); sl.append(T(434, 264, "with an 8 × 5 hole for the wires", "start", "sm"))
a, b = Q(-8, -23); sl.append(lead(a, b, 430, 300)); sl.append(T(434, 304, "bracket: 4 wood screws (4 × 16) up into the board,", "start", "sm")); sl.append(T(434, 320, "2 M3 × 12 up into the plate", "start", "sm"))
a, b = Q(16, 21.1); sl.append(lead(a, b, Q(-4, 28)[0], Q(-4, 28)[1])); sl.append(T(Q(-4, 28)[0] - 4, Q(-4, 28)[1] + 4, "JST XH plug in J1", "end", "sm"))
a, b = Q(6, 10); sl.append(lead(a, b, Q(-4, 12)[0], Q(-4, 12)[1])); sl.append(T(Q(-4, 12)[0] - 4, Q(-4, 12)[1] + 4, "notch in the PCB", "end", "sm"))
a, b = Q(48, 10); sl.append(lead(a, b, 636, b)); sl.append(T(640, b + 4, "PCB, 6 mm up on pinned posts,", "start", "sm")); sl.append(T(640, b + 20, "clipped at its ends", "start", "sm"))
a, b = Q(D - 4, H + 1.2); sl.append(lead(a, b, 636, b)); sl.append(T(640, b + 4, "lid: 4 catches click into", "start", "sm")); sl.append(T(640, b + 20, "slots in the long walls", "start", "sm"))
x0, _ = Q(D + 8, 0)
_, y1 = Q(0, 0); _, y2 = Q(0, H + 2.4)
sl.append(f'<line x1="{x0:.1f}" y1="{y1:.1f}" x2="{x0:.1f}" y2="{y2:.1f}" stroke="currentColor" marker-start="url(#bxa)" marker-end="url(#bxa)"/>')
sl.append(T(x0 + 8, (y1 + y2) / 2 + 4, "38", "start"))
sl.append(T(30, 30, "Side section through the cable hole", "start", "b"))
sl.append(T(30, 48, "The cylinder stands to the left of this", "start", "sm"))
svg_side = ('<svg viewBox="0 0 900 480" role="img" aria-label="Side section of the box on the board, through the cable hole. A plate under the box '
            'rests against the board\'s edge, and a printed bracket under the board is screwed up into the board and into the plate, '
            'so the box sits at the height of the board\'s top. The wires run under the board, along a groove in the bracket, up '
            'through a hole in the plate and through the notch in the PCB, into the JST XH plug in the sensor socket J1. The PCB stands '
            '6 mm above the floor, and the lid\'s catches click into slots in the walls.">'
            + defs.replace('id="bxa"', 'id="bxa2"') + "".join(side) + "".join(sl).replace("url(#bxa)", "url(#bxa2)") + "</svg>")

open(sys.argv[1], "w", encoding="utf-8").write("<!--TOP-->" + svg_top + "<!--SIDE-->" + svg_side)
