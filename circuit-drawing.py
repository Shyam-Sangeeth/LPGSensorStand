"""Circuit diagram for the LPG sensor stand: mains -> HLK-5M03 -> 3.3 V -> ESP-01, DYP L06 sensor (I2C), HX711 + 4 load cells.
Usage: python circuit-drawing.py. Writes circuit-esp01.svg, standalone (colours fall back when the page's CSS variables are
absent); circuit-section.py puts it in the page. "esp32" as an argument still draws the old perfboard circuit, circuit.svg."""
import sys
V = sys.argv[1] if len(sys.argv) > 1 else "esp01"
ESP01 = V == "esp01"

INK = "currentColor"
RED = "var(--red,#c8102e)"
MUTE = "var(--mute,#5a6570)"
PANEL = "var(--panel,#f3f6f8)"
GREEN, YELLOW, WIRE_RED = "#2e9b45", "#c99a00", "#d24b3e"
o = []


def T(x, y, s, anchor="start", cls="cd-t", style=""):
    st = f' style="{style}"' if style else ""
    o.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{cls}"{st}>{s}</text>')


def L(pts, col=INK, w=2, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    o.append('<polyline points="' + " ".join(f"{a},{b}" for a, b in pts) +
             f'" fill="none" stroke="{col}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"{d}/>')


def dot(x, y, col=INK):
    o.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{col}"/>')


def pin(x, y):
    o.append(f'<circle cx="{x}" cy="{y}" r="3.5" fill="var(--bg,#fff)" stroke="{INK}" stroke-width="1.6"/>')


def box(x, y, w, h, fill=PANEL):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{INK}" stroke-width="2"/>')


def res_h(cx, cy, col=INK):   # resistor body, horizontal
    o.append(f'<rect x="{cx-18}" y="{cy-7}" width="36" height="14" rx="2" fill="var(--bg,#fff)" stroke="{col}" stroke-width="2"/>')


def res_v(cx, cy, col=INK):
    o.append(f'<rect x="{cx-7}" y="{cy-18}" width="14" height="36" rx="2" fill="var(--bg,#fff)" stroke="{col}" stroke-width="2"/>')


def vcc(x, y, label="3.3 V"):   # power flag above (x, y)
    L([(x, y), (x, y - 14)], RED)
    L([(x - 10, y - 14), (x + 10, y - 14)], RED, 2.5)
    T(x, y - 20, label, "middle", "cd-s", f"fill:{RED}")


def gnd(x, y):                  # ground symbol below (x, y)
    L([(x, y), (x, y + 12)])
    for i, w in enumerate((12, 8, 4)):
        L([(x - w, y + 12 + i * 4), (x + w, y + 12 + i * 4)], INK, 2)


# ---------------- mains bay ----------------
o.append(f'<rect x="16" y="56" width="300" height="262" rx="8" fill="{RED}" fill-opacity=".06" stroke="{RED}" stroke-width="1.5" stroke-dasharray="6 4"/>')
T(28, 80, "Mains side: 230 V AC, dangerous", cls="cd-b", style=f"fill:{RED}")
for y, n in ((140, "L"), (260, "N")):
    pin(52, y); T(40, y + 5, n, "end", "cd-b")
L([(56, 140), (92, 140)]); L([(148, 140), (190, 140)])
o.append(f'<rect x="92" y="131" width="56" height="18" rx="3" fill="var(--bg,#fff)" stroke="{INK}" stroke-width="2"/>')
L([(92, 140), (148, 140)], INK, 1.2)
T(120, 122, "F1", "middle", "cd-b"); T(120, 168, "1 A slow-blow", "middle", "cd-s")
# RV1: varistor across the AC input, as Hi-Link requires
dot(170, 140); dot(170, 260)
L([(170, 140), (170, 180)]); L([(170, 220), (170, 260)])
o.append(f'<rect x="162" y="180" width="16" height="40" rx="2" fill="var(--bg,#fff)" stroke="{INK}" stroke-width="2"/>')
L([(156, 216), (184, 184)], INK, 1.6); L([(156, 216), (150, 216)], INK, 1.6)
T(150, 196, "RV1", "end", "cd-b"); T(150, 212, "10D561K", "end", "cd-s")
L([(56, 260), (190, 260)])
box(190, 108, 112, 184)
T(246, 190, "U1", "middle", "cd-b"); T(246, 208, "HLK-5M03", "middle", "cd-b"); T(246, 226, "3.3 V, 5 W", "middle", "cd-s")
for y, a, b in ((140, "AC", "+Vo"), (260, "AC", "−Vo")):
    T(198, y + 4, a, "start", "cd-s"); T(294, y + 4, b, "end", "cd-s")
T(28, 308, "mains cord, in through the PG7 gland", cls="cd-s", style=f"fill:{MUTE}")

# ---------------- 3.3 V supply, capacitors ----------------
L([(302, 140), (560, 140)], RED, 2.5)
L([(302, 260), (560, 260)], INK, 2.5)
T(340, 132, "+3.3 V", "start", "cd-b", f"fill:{RED}"); T(340, 284, "GND", "start", "cd-b")
for x, name, val, polar in ((400, "C1", "220 µF", True), (490, "C2", "100 nF", False)):
    dot(x, 140, RED); dot(x, 260)
    L([(x, 140), (x, 194)]); L([(x, 206), (x, 260)])
    L([(x - 14, 194), (x + 14, 194)], INK, 3)
    if polar:
        o.append(f'<path d="M{x-14} 208 Q{x} 200 {x+14} 208" fill="none" stroke="{INK}" stroke-width="3"/>')
        T(x - 18, 188, "+", "end", "cd-s")
    else:
        L([(x - 14, 206), (x + 14, 206)], INK, 3)
    T(x + 18, 196, name, "start", "cd-b"); T(x + 18, 212, val, "start", "cd-s")

# ---------------- the microcontroller ----------------
box(560, 100, 200, 220)
if ESP01:
    T(660, 236, "U2", "middle", "cd-b"); T(660, 254, "ESP-01(S)", "middle", "cd-b"); T(660, 272, "ESP8266", "middle", "cd-s")
    pin(560, 140); T(570, 144, "VCC", "start", "cd-s")
    pin(560, 260); T(570, 264, "GND", "start", "cd-s")
    pin(760, 170); T(750, 174, "GPIO 0 (SDA)", "end", "cd-s")
    pin(760, 210); T(750, 214, "GPIO 2 (SCL)", "end", "cd-s")
    pin(620, 320); T(620, 292, "RX", "middle", "cd-s"); T(620, 308, "GPIO 3", "middle", "cd-s")
    pin(700, 320); T(700, 292, "TX", "middle", "cd-s"); T(700, 308, "GPIO 1", "middle", "cd-s")
    # EN tied high; RST pulled up through R3 (both already on an ESP-01S)
    pin(620, 100); T(620, 120, "EN", "middle", "cd-s"); vcc(620, 96)
    pin(700, 100); T(700, 120, "RST", "middle", "cd-s")
    L([(700, 96), (700, 30)]); res_v(700, 62); vcc(700, 30)
    T(714, 58, "R3", "start", "cd-b"); T(714, 74, "10 k", "start", "cd-s")
    T(800, 390, "ESP-01S: R3 and the EN link are", "start", "cd-s", f"fill:{MUTE}")
    T(800, 406, "already on the module", "start", "cd-s", f"fill:{MUTE}")
else:
    T(660, 242, "U2", "middle", "cd-b"); T(660, 260, "ESP32", "middle", "cd-b"); T(660, 278, "dev board", "middle", "cd-s")
    pin(560, 140); T(570, 144, "3V3", "start", "cd-s")
    pin(560, 260); T(570, 264, "GND", "start", "cd-s")
    pin(760, 170); T(750, 174, "GPIO 21 (SDA)", "end", "cd-s")
    pin(760, 210); T(750, 214, "GPIO 22 (SCL)", "end", "cd-s")
    pin(620, 320); T(620, 308, "GPIO 16", "middle", "cd-s")
    pin(700, 320); T(700, 308, "GPIO 17", "middle", "cd-s")

# ---------------- sensor: pull-ups and J1 ----------------
L([(764, 170), (940, 170)], GREEN, 2.5)
L([(764, 210), (940, 210)], YELLOW, 2.5)
for x, y in ((812, 170), (862, 210)):
    dot(x, y, GREEN if y == 170 else YELLOW)
    L([(x, y), (x, 70)]); res_v(x, 112)
L([(812, 70), (920, 70), (920, 130), (936, 130)], RED, 2.5); dot(837, 70, RED); dot(862, 70, RED); vcc(837, 70)
T(800, 112, "R1", "end", "cd-b"); T(800, 128, "4.7 k", "end", "cd-s")
T(876, 112, "R2", "start", "cd-b"); T(876, 128, "4.7 k", "start", "cd-s")
L([(940, 260), (905, 260), (905, 266)], INK, 2.5); gnd(905, 266)
box(940, 100, 140, 190)
for y, n, c in ((130, "VCC", "red"), (170, "SDA", "green"), (210, "SCL", "yellow"), (260, "GND", "black")):
    pin(940, y); T(950, y + 4, n, "start", "cd-s"); T(1000, y + 4, c, "start", "cd-s", f"fill:{MUTE}")
T(1072, 290 - 10, "J1", "end", "cd-b")
T(1010, 318, "DYP L06 sensor (MCW)", "middle", "cd-b")
T(1010, 336, "on J1 (JST XH), I²C 0x74", "middle", "cd-s")

# ---------------- HX711 ----------------
L([(620, 324), (620, 440)]); L([(700, 324), (700, 440)])
box(580, 440, 200, 200)
T(680, 530, "U3", "middle", "cd-b"); T(680, 548, "HX711", "middle", "cd-b"); T(680, 566, "load-cell amplifier", "middle", "cd-s")
pin(620, 440); T(620, 458, "DT", "middle", "cd-s")
pin(700, 440); T(700, 458, "SCK", "middle", "cd-s")
for y, n in ((480, "E+"), (520, "E−"), (560, "A−"), (600, "A+")):
    pin(580, y); T(590, y + 4, n, "start", "cd-s")
for y, n in ((480, "VCC"), (520, "GND"), (560, "B−"), (600, "B+")):
    pin(780, y); T(770, y + 4, n, "end", "cd-s")
L([(784, 480), (840, 480)], RED, 2.5); vcc(840, 480)
L([(784, 520), (840, 520), (840, 526)], INK, 2.5); gnd(840, 526)
T(792, 584, "B± not used", "start", "cd-s", f"fill:{MUTE}")

# ---------------- load-cell bridge ----------------
T(20, 392, "Load cells: four 50 kg half bridges", cls="cd-b")
T(20, 410, "joined into one full bridge", cls="cd-s", style=f"fill:{MUTE}")
x0, x1, y0, y1 = 150, 370, 440, 660
xm, ym = (x0 + x1) // 2, (y0 + y1) // 2
corners = {1: (x0, y0), 2: (x1, y0), 3: (x1, y1), 4: (x0, y1)}
# each cell: the two gauges beside its corner, shaded
for n, (cx, cy) in corners.items():
    hx = cx + (55 if cx == x0 else -55); vy = cy + (55 if cy == y0 else -55)
    L([(hx, cy), (cx, cy), (cx, vy)], MUTE, 30)
o[-4:] = [s.replace('stroke-width="30"', 'stroke-width="30" stroke-opacity=".14"') for s in o[-4:]]
L([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)])
for cx, cy in ((x0 + 55, y0), (x1 - 55, y0), (x0 + 55, y1), (x1 - 55, y1)): res_h(cx, cy)
for cx, cy in ((x0, y0 + 55), (x0, y1 - 55), (x1, y0 + 55), (x1, y1 - 55)): res_v(cx, cy)
for x, y in ((xm, y0), (xm, y1), (x0, ym), (x1, ym)): dot(x, y)
T(xm, y0 + 22, "white + white", "middle", "cd-s")
T(xm, y1 - 12, "white + white", "middle", "cd-s")
T(x0 + 12, ym + 4, "black + black", "start", "cd-s")
T(x1 - 12, ym + 4, "black + black", "end", "cd-s")
for n, (cx, cy) in corners.items():
    dot(cx, cy, WIRE_RED)
    a = "start" if cx == x0 else "end"; dx = 16 if cx == x0 else -16; dy = 40 if cy == y0 else -46
    T(cx + dx, cy + dy, f"Cell {n}", a, "cd-b"); T(cx + dx, cy + dy + 16, ("front left", "front right", "back right", "back left")[n - 1], a, "cd-s")
# centre (red) wires to the HX711
L([(x0, y0), (x0, 424), (470, 424), (470, 480), (576, 480)], WIRE_RED, 2.5)   # cell 1 -> E+
L([(x1, y0), (x1, 432), (440, 432), (440, 600), (576, 600)], WIRE_RED, 2.5)   # cell 2 -> A+
L([(x1, y1), (500, y1), (500, 520), (576, 520)], WIRE_RED, 2.5)                # cell 3 -> E-
L([(x0, y1), (x0, 684), (540, 684), (540, 560), (576, 560)], WIRE_RED, 2.5)   # cell 4 -> A-
T(20, 712, "Red: each cell's centre wire. The twelve wires are soldered together under the stand; four go on to J3, then the HX711.", cls="cd-s", style=f"fill:{MUTE}")

style = ("<style>.cd-t,.cd-s,.cd-b{font-family:Inter,system-ui,'Segoe UI',sans-serif;fill:currentColor}"
         ".cd-s{font-size:12.5px}.cd-b{font-size:14px;font-weight:600}</style>")
if ESP01:
    mcu = ("an ESP-01 (ESP8266). The sensor connects to GPIO 0 (SDA, green) and GPIO 2 (SCL, yellow), each pulled up to 3.3 V "
           "through 4.7 kilohms, plus 3.3 V (red) and ground (black). The HX711 connects DT to GPIO 3 (RX) and SCK to GPIO 1 (TX) "
           "and runs on 3.3 V. EN is tied to 3.3 V and RST pulled up through 10 kilohms.")
else:
    mcu = ("an ESP32 on its 3V3 pin. The DYP sensor connects to GPIO 21 (SDA, green) and GPIO 22 (SCL, yellow), each pulled up "
           "to 3.3 V through 4.7 kilohms, plus 3.3 V (red) and ground (black). The HX711 connects DT to GPIO 16 and SCK to GPIO 17 "
           "and runs on 3.3 V.")
svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 724" role="img" aria-label="Circuit diagram. Mains live goes '
       'through a 1 A slow-blow fuse to the HLK-5M03, which makes 3.3 V. A varistor across the AC input protects it from surges. Capacitors C1, 220 microfarads, and C2, 100 nanofarads, '
       'sit across 3.3 V and ground. The 3.3 V feeds ' + mcu + ' Four half-bridge load cells form one bridge: white wires '
       'joined between cells 1 and 2 and between 3 and 4, black wires between 2 and 3 and between 4 and 1. Centre wires go to the '
       'HX711: cell 1 to E+, cell 3 to E minus, cell 2 to A+, cell 4 to A minus." style="color:var(--ink,#10161c)">'
       + style + "".join(o) + "</svg>")
open("circuit-esp01.svg" if ESP01 else "circuit.svg", "w", encoding="utf-8").write(svg)
print("ok", V)
