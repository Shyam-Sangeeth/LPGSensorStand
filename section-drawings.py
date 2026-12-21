# Builds dimensioned cross-section drawings from OpenSCAD's exact 2D cuts (preview/section/svg/*.svg).
# SVG coordinates are millimetres with y = -z (z = 0 at the board's top).
import re, sys, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "preview", "section", "svg")
def path(n):
    s = open(os.path.join(D, f"{n}.svg"), encoding="utf-8").read()
    return re.search(r'<path d="(.*?)"', s, re.S).group(1).replace("\n", " ")

# model values (lpg-stand.scad): A = 269.1, your B = 17; it takes B from 5 to 27
A, B, B_MIN, B_MAX = 300, 17, 5, 27   # A: the guide blocks are made for a 300 mm foot ring
FACE = B_MAX + 2                # the face with no cylinder
LIP = 3.0                       # the flange on the board, which is the lip
CUP_H = 31.0; CUP_LOW = -4.0    # the cup's height; its bottom with no cylinder
POCKET = 10.1; CUP_FLOOR = CUP_H - POCKET   # the sensor sits this far up the cup
SB = -32.0                      # the housing's floor, where the spring stands
BT = 17.0                       # board: 17 mm MDF
BORE = CUP_H - POCKET - 2.5     # the spring's end goes this far up into the cup

SW = 'vector-effect="non-scaling-stroke"'
def sec(n, fill="url(#hatch)"):
    return f'<path d="{path(n)}" fill="{fill}" stroke="currentColor" stroke-width="1.4" {SW} fill-rule="evenodd"/>'
def hdim(x1, x2, y, label, up=True):
    t = -y - (1.6 if up else -3.6)
    return (f'<line x1="{x1}" y1="{-y}" x2="{x2}" y2="{-y}" stroke="currentColor" stroke-width="1" {SW} marker-start="url(#a)" marker-end="url(#a)"/>'
            f'<text x="{(x1+x2)/2}" y="{t}" text-anchor="middle">{label}</text>')
def vdim(x, z1, z2, label, left=True):
    tx = x - 1.4 if left else x + 1.4
    return (f'<line x1="{x}" y1="{-z1}" x2="{x}" y2="{-z2}" stroke="currentColor" stroke-width="1" {SW} marker-start="url(#a)" marker-end="url(#a)"/>'
            f'<text x="{tx}" y="{-(z1+z2)/2 + 1}" text-anchor="{"end" if left else "start"}">{label}</text>')
def ext(x1, z1, x2, z2):
    return f'<line x1="{x1}" y1="{-z1}" x2="{x2}" y2="{-z2}" stroke="var(--line)" stroke-width="1" {SW}/>'
def note(x, z, text, anchor="start", cls="sm"):
    return f'<text x="{x}" y="{-z}" text-anchor="{anchor}" class="{cls}">{text}</text>'
def lead(x1, z1, x2, z2):
    return f'<line x1="{x1}" y1="{-z1}" x2="{x2}" y2="{-z2}" stroke="var(--mute)" stroke-width="1" {SW}/>'

DEFS = ('<defs><pattern id="hatch" width="1.6" height="1.6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        f'<rect width="1.6" height="1.6" fill="var(--panel)"/><line x1="0" y1="0" x2="0" y2="1.6" stroke="currentColor" stroke-width="0.35"/></pattern>'
        '<marker id="a" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>')

def svg(view, body, label, extra=""):
    return (f'<svg viewBox="{view}" role="img" aria-label="{label}" style="font:2.1px Inter,sans-serif;{extra}">{DEFS}{body}</svg>')

# the board in section, with its Ø54 hole, from z = 0 down to -17
BOARD = ('<rect x="-62" y="0" width="35" height="17" fill="#b8895a" opacity=".85"/>'
         '<rect x="27" y="0" width="35" height="17" fill="#b8895a" opacity=".85"/>')
GREASE = lambda top: (f'<rect x="-17.2" y="{-top}" width="8.45" height="2.2" fill="var(--gel)"/>'
                      f'<rect x="8.75" y="{-top}" width="8.45" height="2.2" fill="var(--gel)"/>')

# 1. cup, with the sensor and grease shown in place
sensor = f'<g transform="translate(0,{-CUP_FLOOR})">{sec("sensor", "#2b2f33")}</g>'
cup = svg("-62 -44 124 54", sec("cup") + sensor + GREASE(CUP_H) +
    f'<rect x="-8.75" y="{-(CUP_H+2.0+0.6)}" width="17.5" height="0.6" fill="var(--gel)"/>' +
    hdim(-23, 23, -3.5, "Ø46 collar", up=False) + hdim(-20, 20, CUP_H + 6.5, "Ø40") + ext(-20, CUP_H, -20, CUP_H + 7) + ext(20, CUP_H, 20, CUP_H + 7) +
    vdim(-27, 0, CUP_H, f"{CUP_H:g}") + ext(-23, 0, -28, 0) + ext(-20, CUP_H, -28, CUP_H) +
    vdim(26, 0, 4, "4", left=False) +
    lead(-10, CUP_H - 3, -38, CUP_H - 9) + note(-38.5, CUP_H - 10, "Pocket Ø34.4 × 10.1", "end") + note(-38.5, CUP_H - 12.5, "sensor sits on its floor", "end") +
    lead(14, CUP_H + 1, 30, CUP_H + 5) + note(30.5, CUP_H + 5, "Grease well 2.2 deep,") + note(30.5, CUP_H + 2.5, "rim 2 below the face") +
    lead(8, 8, 30, 6) + note(30.5, 6, "Recess Ø17.4 × 15: the housing's") + note(30.5, 3.6, "guide tube slides up into it") +
    lead(6.3, 17, 30, 11.5) + note(30.5, 11.5, "Spring seat Ø13.2 × 3.4") +
    lead(0, CUP_FLOOR - 1, 30, CUP_FLOOR - 5) + note(30.5, CUP_FLOOR - 5, "Cable hole Ø9 (the plug fits)") +
    lead(19, CUP_FLOOR + 1.5, 30, CUP_FLOOR + 1) + note(30.5, CUP_FLOOR + 1, "Cable notch 5 wide,") + note(30.5, CUP_FLOOR - 1.4, "channel 2.5 deep"),
    "Cup cross-section")

# 2. sleeve: the flange on the board, the tube through the hole (the board drawn faintly)
sleeve = svg("-62 -16 124 60", '<g opacity=".35">' + BOARD + '</g>' + sec("sleeve") +
    hdim(-43, 43, LIP + 9, "Ø86 flange") + ext(-43, LIP, -43, LIP + 9.6) + ext(43, LIP, 43, LIP + 9.6) +
    hdim(-26.3, 26.3, SB - 4, "Ø52.6 tube", up=False) +
    vdim(-48, SB, LIP, f"{LIP - SB:g}") + ext(-26.3, SB, -49, SB) + ext(-43, LIP, -49, LIP) +
    lead(21, LIP - 0.5, 30, LIP + 5) + note(30.5, LIP + 6.5, "Lip: hole Ø40.6, 3 thick;") + note(30.5, LIP + 4.1, "the only part above the board") +
    lead(0, -12, 30, -14) + note(30.5, -13.5, "Bore Ø46.6, open at the bottom:") + note(30.5, -16, "the cup collar slides here") +
    note(-60, -2.5, "board", "start", "wood") +
    lead(-37, LIP - 1, -54, -24) + note(-60, -26, "3 holes Ø4.2, countersunk") + note(-60, -28.4, "on top, for wood screws"),
    "Sleeve cross-section: a flange on the board's top and a tube hanging through its hole")

# 3. spring housing under the board
base = svg("-62 8 124 38", '<g opacity=".35">' + BOARD + '</g>' + sec("base") +
    hdim(-43, 43, -13, "Ø86 rim") +
    vdim(58, SB - 4.5, -BT, "19.5") + ext(32.3, SB - 4.5, 59, SB - 4.5) + ext(43, -BT, 59, -BT) +
    note(-60, -24, "3 wood screws up") + note(-60, -26.4, "into the board,") + note(-60, -28.8, "countersunk") +
    lead(-8.1, SB + 6, -42, SB - 1.5) + note(-60, SB - 1.5, "guide tube, Ø13 inside,") + note(-60, SB - 3.9, "16.4 tall: keeps the") + note(-60, SB - 6.3, "spring straight") +
    lead(20, SB - 1.5, 22, SB - 8) + note(8, SB - 8.5, "groove 7 × 3 and a slot in the wall:") + note(8, SB - 10.9, "the cable leaves here"),
    "Spring housing cross-section")

# 4. guide block (section through its middle, between the two screw holes)
gx = A / 2 + 2
gb = svg(f"{gx-80} -24 120 32", sec("guide_block") +
    hdim(gx, gx + 14, -3.5, "14", up=False) + vdim(gx + 17, 0, 16, "16", left=False) + ext(gx + 14, 16, gx + 18, 16) + ext(gx + 14, 0, gx + 18, 0) +
    lead(gx + 2, 13.5, gx - 6, 18) + note(gx - 6.5, 18.5, "5 × 5 slope", "end") + note(gx - 6.5, 16, "lets the foot ring in", "end") +
    note(gx - 1, 4, "← cylinder side", "end") +
    note(gx - 1, 1, f"inner radius {gx:g}", "end"),
    "Guide block cross-section")

# 5. assembly, no cylinder on it, with the range of cylinders it takes
def spring_pts(top):
    return " ".join(f"{(-5.4 if i % 2 else 5.4)},{-(SB + i * (top - SB) / 22)}" for i in range(23))   # 12 mm OD spring
cupg = lambda z: (f'<g transform="translate(0,{-z})">{sec("cup")}<g transform="translate(0,{-CUP_FLOOR})">{sec("sensor", "#2b2f33")}</g>'
                  f'{GREASE(CUP_H)}</g>')
asm = svg("-62 -44 124 88",
    BOARD + sec("sleeve") + sec("base") +
    f'<polyline points="{spring_pts(CUP_LOW + BORE)}" fill="none" stroke="currentColor" stroke-width="1.6" {SW}/>' +
    cupg(CUP_LOW) +
    f'<rect x="-60" y="{-B_MAX}" width="120" height="{B_MAX - B_MIN}" fill="var(--red)" opacity=".08"/>' +
    f'<line x1="-60" y1="{-B}" x2="60" y2="{-B}" stroke="var(--red)" stroke-width="1.2" stroke-dasharray="4 3" {SW}/>' +
    note(60, B + 1, "your cylinder's bottom (B = 17)", "end") +
    note(60, B_MAX - 2.6, f"cylinders it takes: B = {B_MIN} to {B_MAX}", "end") +
    vdim(-44, B_MIN, B_MAX, "") + vdim(-52, 0, FACE, f"{FACE:g}") + ext(-9, FACE, -54, FACE) +
    note(-58, -8.5, "Board, 17 mm", "start", "wood") + note(29, -8.5, "Ø54 hole", "start", "wood") +
    note(-60, 42, "Face stands at 29 with no cylinder; at the lowest it's level with the flange", "start") +
    note(-60, -41, "The housing reaches 19.5 mm under the board", "start"),
    "Assembly cross-section with no cylinder on the stand")

# 6. cable route: the assembly with the cable drawn in, plus a top view of the cup
CAB = 'stroke="#d24b3e" stroke-width="2.6" fill="none" stroke-linecap="round" stroke-linejoin="round" ' + SW
def num(x, z, n):
    return (f'<circle cx="{x}" cy="{-z}" r="2.1" fill="#d24b3e"/>'
            f'<text x="{x}" y="{-z + 0.75}" text-anchor="middle" style="font-size:2.1px;font-weight:600;fill:#fff">{n}</text>')
fz = CUP_LOW + CUP_FLOOR          # pocket floor, no cylinder
gz = SB - 1.5                     # in the housing's groove
route = (f'<path d="M 15 {-(fz+1.2)} L 17.6 {-(fz+1.2)} Q 18.8 {-(fz+1.2)} 18.8 {-(fz-0.2)} L 18.8 {-(fz-1.2)} '
         f'Q 18.8 {-(fz-1.3)} 17 {-(fz-1.3)} L 3 {-(fz-1.3)} Q 0 {-(fz-1.3)} 0 {-(fz-4)} L 0 {-(gz + 3)} '
         f'Q 0 {-gz} 4 {-gz} L 36 {-gz} Q 46 {-gz} 48 {-(-BT - 6)} Q 50 {-(-BT - 2)} 56 {-(-BT - 2)} L 61 {-(-BT - 2)}" {CAB}/>')
cable = svg("-62 -48 124 96",
    BOARD + sec("sleeve") + sec("base") +
    f'<polyline points="{spring_pts(CUP_LOW + BORE)}" fill="none" stroke="currentColor" stroke-width="1.2" opacity=".45" {SW}/>' +
    f'<g transform="translate(0,{-CUP_LOW})">{sec("cup")}<g transform="translate(0,{-CUP_FLOOR})">{sec("sensor", "#2b2f33")}</g></g>' +
    route +
    num(24, fz + 5, 1) + num(24, fz - 3.5, 2) + num(-56, -6, 3) + num(-56, -40, 4) + num(28, -12, 5) +
    note(27, fz + 4.3, "out of the sensor, into the notch") +
    note(27, fz - 4.2, "along the channel to the centre") +
    note(-53.5, -6.7, "down the hole and the spring", "start", "wood") +
    note(-53.5, -40.7, "along the groove in the housing's floor") +
    note(31, -12.7, "out under the board to the box", "start", "wood") +
    note(-60, 44, "With no cylinder on it. The cable moves up to 26 mm with the cup, so leave slack under the board.", "start"),
    "Cable route through the stand")
top = svg("-30 -26 60 52",
    '<circle cx="0" cy="0" r="23" fill="none" stroke="currentColor" stroke-width="1" stroke-dasharray="3 2" ' + SW + '/>' +
    '<circle cx="0" cy="0" r="20" fill="#e8742c" opacity=".9" stroke="currentColor" stroke-width="1.4" ' + SW + '/>' +
    '<circle cx="0" cy="0" r="17.2" fill="var(--bg)" stroke="currentColor" stroke-width="1.4" ' + SW + '/>' +
    '<rect x="0" y="-2.5" width="20.5" height="5" fill="var(--panel)" stroke="currentColor" stroke-width="1" ' + SW + '/>' +
    '<circle cx="0" cy="0" r="4.5" fill="var(--panel)" stroke="currentColor" stroke-width="1.4" ' + SW + '/>' +
    '<circle cx="0" cy="0" r="16.9" fill="none" stroke="var(--mute)" stroke-width="1" stroke-dasharray="2 1.5" ' + SW + '/>' +
    '<circle cx="0" cy="0" r="8.75" fill="none" stroke="var(--mute)" stroke-width="1" stroke-dasharray="2 1.5" ' + SW + '/>' +
    f'<path d="M 17.4 0 L 3 0 Q 0 0 0 0" {CAB} stroke-dasharray="3 2"/>' +
    '<text x="0" y="-11.5" text-anchor="middle" class="sm">sensor (dashed)</text>' +
    '<text x="12" y="6.8" text-anchor="middle" class="sm">channel</text>' +
    '<text x="0" y="24.6" text-anchor="middle" class="sm">notch 5 wide</text>' +
    '<line x1="20" y1="2.5" x2="12" y2="22" stroke="var(--mute)" stroke-width="1" ' + SW + '/>' +
    '<text x="-6" y="1" text-anchor="end" class="sm">Ø9 hole</text>',
    "Top view of the cup", "max-width:440px;margin:0 auto")

html = f'''<div class="secgrid">
<figure><div class="cap"><b>Assembly</b>, no cylinder on it: the spring, standing in the housing under the board, holds the cup up against the flange. Shaded: the cylinders it takes.</div>{asm}</figure>
<figure><div class="cap"><b>Cable route</b>, numbered in order. The cut runs through the notch, which faces the same way as the sensor's cable.</div>{cable}</figure>
<figure><div class="cap"><b>Cup from above</b>: the notch and channel lead the cable from the sensor's side to the centre hole.</div>{top}</figure>
<figure><div class="cap"><b>Cup</b>, with the sensor and grease in place. The cut runs through the cable notch, so the right-hand wall is open there.</div>{cup}</figure>
<figure><div class="cap"><b>Sleeve</b>: a flange on the board's top, which is also the lip, and a tube through the board's Ø54 hole</div>{sleeve}</figure>
<figure><div class="cap"><b>Spring housing</b>, screwed under the board: it holds the tube's end and the spring, and leads the cable out sideways</div>{base}</figure>
<figure><div class="cap"><b>Guide block</b> (print 4)</div>{gb}</figure>
</div>'''
open(sys.argv[1], "w", encoding="utf-8").write(html)
print("ok")
