"""Builds lpg-sensor.kicad_pcb: placement from place.py, then tracks, copper pours, silkscreen and the mains clearance rule."""
import json
import os
import pcbnew
import place
from place import P, mm, W, H, NOTCH

# small placement fix before building
place.PARTS = [(r, l, n, (15.6 if r == "RV1" else x), y, rot, v) for r, l, n, x, y, rot, v in place.PARTS]
b, fps, nets = place.build_board()
pad = lambda ref, num: place.pad_xy(fps, ref, num)

ds = b.GetDesignSettings()
ds.SetCopperLayerCount(2)
ds.m_TrackMinWidth = mm(0.2)
ds.m_MinClearance = mm(0.2)
ds.m_ViasMinSize = mm(0.6)
ds.m_MinThroughDrill = mm(0.3)
ds.m_CopperEdgeClearance = mm(0.5)

F, B = pcbnew.F_Cu, pcbnew.B_Cu
SIG, PWR, AC = 0.3, 0.6, 1.5


def track(net, pts, w=SIG, layer=F):
    for a, c in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(P(*a)); t.SetEnd(P(*c)); t.SetWidth(mm(w)); t.SetLayer(layer); t.SetNet(nets[net]); b.Add(t)


def via(net, xy):
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(P(*xy)); v.SetDrill(mm(0.3)); v.SetWidth(mm(0.6)); v.SetNet(nets[net]); b.Add(v)


# ---- mains: terminal -> fuse (live only) -> varistor and HLK ----
track("AC_N", [pad("J2", "1"), pad("RV1", "1"), pad("U1", "1")], AC)
track("AC_L", [pad("J2", "2"), (6.5, 40.35), (11.6, 40.35)], AC)                      # down the edge to the fuse's first clip
track("AC_LF", [(28.4, 40.35), (22.0, 33.95), pad("U1", "2"), pad("RV1", "2")], AC)   # second clip, under the HLK to its AC pin
track("AC_L", [(11.6, 40.35), (11.6, 45.65)], AC)                                     # join each clip's two legs
track("AC_LF", [(28.4, 40.35), (28.4, 45.65)], AC)

# ---- load cells: J3 -> HX711 6-pin row, one column each, top layer ----
for net, col in (("E+", 78.5), ("E-", 77.5), ("A-", 76.5), ("A+", 75.5)):
    j = {"E+": "1", "E-": "2", "A-": "3", "A+": "4"}[net]
    (jx, jy), (ux, uy) = pad("J3", j), pad("U3A", j)
    track(net, [(jx, jy), (col, jy), (col, uy), (ux, uy)])

# ---- sensor: J1 -> pull-ups on the bottom layer (crossing the load-cell tracks), then to the ESP-01 on top ----
(scl_x, scl_y), (sda_x, sda_y) = pad("J1", "3"), pad("J1", "4")
# J1 stands upright (pin 1 at the top), so each line steps right before turning up to its own row
track("SCL", [(scl_x, scl_y), (67.0, scl_y), (67.0, 9.25), (82.5, 9.25), pad("R2", "2")], SIG, B)
track("SDA", [(sda_x, sda_y), (68.0, sda_y), (68.0, 12.75), (82.5, 12.75), pad("R1", "2")], SIG, B)
# to the ESP-01's right-hand column, threading between its left-hand pads
track("SCL", [pad("R2", "2"), (88.0, 6.54), (88.0, 16.27), (93.73, 16.27), pad("U2", "2")])
track("SDA", [pad("R1", "2"), (86.5, 13.54), (86.5, 18.81), (93.73, 18.81), pad("U2", "3")])
track("RST", [pad("R3", "2"), pad("U2", "7")])
# the ESP-01's EN pad is fenced in by SCL and SDA on top: join it to VCC underneath, beside the left-hand column
track("+3V3", [pad("U2", "6"), (91.2, 18.81), (91.2, 21.35), pad("U2", "8")], SIG, B)

# ---- HX711 data: DT on top; SCK over the top of the ESP-01, then down and onto the bottom layer ----
track("HX_DT", [pad("U2", "4"), (104.0, 22.62), (104.0, 33.54), pad("U3B", "2")])
track("HX_SCK", [pad("U2", "5"), (92.46, 10.0), (106.0, 10.0), (106.0, 29.5)])
via("HX_SCK", (106.0, 29.5))
track("HX_SCK", [(106.0, 29.5), (106.0, 36.08), pad("U3B", "3")], SIG, B)


# ---- copper pours: +3V3 on top, GND underneath, only on the 3.3 V side ----
# The pour starts at x = 40 so that its outline alone is over 8 mm from the fuse's second clip (pads end at x = 31.5):
# the filler here doesn't read the mains rule in lpg-sensor.kicad_dru.
POUR_X = 40
def zone(net, layer, prio):
    z = pcbnew.ZONE(b)
    z.SetLayer(layer); z.SetNet(nets[net]); z.SetAssignedPriority(prio)
    z.SetMinThickness(mm(0.25)); z.SetLocalClearance(mm(0.3))
    z.SetThermalReliefGap(mm(0.4)); z.SetThermalReliefSpokeWidth(mm(0.5))
    o = z.Outline(); o.NewOutline()
    x0, x1, d = NOTCH
    for x, y in [(POUR_X, 0.5), (x0 - 0.5, 0.5), (x0 - 0.5, d + 0.5), (x1 + 0.5, d + 0.5), (x1 + 0.5, 0.5),
                 (W - 0.5, 0.5), (W - 0.5, H - 0.5), (POUR_X, H - 0.5)]:
        o.Append(mm(x), mm(y))
    b.Add(z)
zone("+3V3", F, 0)
zone("GND", B, 0)

# ---- silkscreen ----
def text(s, x, y, size=1.0, layer=pcbnew.F_SilkS, bold=False, angle=0):
    t = pcbnew.PCB_TEXT(b)
    t.SetText(s); t.SetPosition(P(x, y)); t.SetLayer(layer)
    t.SetTextSize(P(size, size)); t.SetTextThickness(mm(size * (0.2 if bold else 0.15)))
    t.SetTextAngleDegrees(angle)
    b.Add(t)
def line(pts, layer=pcbnew.F_SilkS, w=0.2):
    for (ax, ay), (cx, cy) in zip(pts, pts[1:]):
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(P(ax, ay)); s.SetEnd(P(cx, cy)); s.SetLayer(layer); s.SetWidth(mm(w)); b.Add(s)

text("230 V AC: DANGER", 16, 6.5, 1.5, bold=True)
text("keep fingers off while plugged in", 16, 9.0, 0.9)
line([(28.5, 11), (28.5, 2), (8.5, 2)])                       # marks the mains corner
line([(34.5, 39), (34.5, 48)])
text("AC in", 7.0, 17.0, 1.0, bold=True)
text("LPG sensor board v1", 47, 45.5, 1.3, bold=True)
text("1 A, 5x20 mm", 20, 48.6, 0.9)
text("ESP-01 (antenna this way >)", 104, 9.0, 0.9)
text("Sensor J1 (JST XH), pin 1 at top:", 44.5, 7.0, 0.9)
text("1 3V3   2 GND   3 SCL   4 SDA", 44.5, 9.2, 0.9)
for i, s in enumerate(("E+", "E-", "A-", "A+")):
    text(s, 80.6, 4.0 + 3.5 * i, 0.9)
for i, s in enumerate(("E+", "E-", "A-", "A+", "B-", "B+")):
    text(s, 82.6, 31.0 + 2.54 * i, 0.8)
for i, s in enumerate(("GND", "DT", "SCK", "VCC")):
    text(s, 106.8, 31.0 + 2.54 * i, 0.8)
text("HX711 module", 95.3, 44.5, 1.0)
text("+", 61.7, 30.0, 1.2, bold=True)
text("wires up here", 63.0, 1.6, 0.8)

# HX711 module and ESP-01 outlines on the fabrication layer (for the 1:1 check sheet)
mx0, mx1 = 80.0 - 1.9, 80.0 + place.HX_ROWS + 1.9
line([(mx0, 27.0), (mx1, 27.0), (mx1, 47.7), (mx0, 47.7), (mx0, 27.0)], pcbnew.F_Fab, 0.15)
text("HX711 module (rows " + f"{place.HX_ROWS:.2f}" + " mm apart)", 95.2, 46.3, 0.9, pcbnew.F_Fab)

# reference designators where they don't overlap other parts' outlines
for ref, (x, y) in {"RV1": (15.6, 34.0), "C1": (61.3, 34.0), "C2": (69.0, 34.5), "J1": (68.2, 21.0), "J2": (6.5, 33.0),
                    "J3": (71.5, 17.8), "R1": (86.3, 11.5), "R2": (86.3, 3.0), "R3": (84.6, 22.5), "U1": (38.0, 25.0),
                    "U3A": (80.0, 47.7), "U3B": (110.5, 42.5), "U2": (100.0, 27.8)}.items():
    f = fps[ref].Reference(); f.SetPosition(P(x, y)); f.SetTextAngleDegrees(0)
for ref in ("H1", "H2", "H3", "H4"):
    fps[ref].Reference().SetVisible(False)

# a 50 mm scale bar on the fabrication layer, to check the 1:1 print
line([(2, 53), (52, 53)], pcbnew.F_Fab, 0.3)
line([(2, 52), (2, 54)], pcbnew.F_Fab, 0.3); line([(52, 52), (52, 54)], pcbnew.F_Fab, 0.3)
text("50 mm: measure this to check the print is 100 %", 27, 56, 1.5, pcbnew.F_Fab)

# move the whole board onto the middle of an A4 sheet, so the 1:1 check print isn't cut off
shift = P(40, 40)
for item in list(b.GetDrawings()) + list(b.GetFootprints()) + list(b.GetTracks()) + list(b.Zones()):
    item.Move(shift)

out = "lpg-sensor.kicad_pcb"
b.BuildConnectivity()                                      # without this the filler drops the whole pour as unconnected islands
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(out)

# project file and the mains rule (8 mm from the AC nets to everything else)
if not os.path.exists("lpg-sensor.kicad_pro"):
    json.dump({"meta": {"filename": "lpg-sensor.kicad_pro", "version": 1}}, open("lpg-sensor.kicad_pro", "w"))
open("lpg-sensor.kicad_dru", "w").write('''(version 1)
(rule "mains to 3.3 V side"
  (constraint clearance (min 8mm))
  (condition "(A.NetName == 'AC_L' || A.NetName == 'AC_LF' || A.NetName == 'AC_N') && B.NetName != 'AC_L' && B.NetName != 'AC_LF' && B.NetName != 'AC_N'"))
(rule "between the mains nets (L, fused L, N)"
  (constraint clearance (min 2.4mm))
  (condition "(A.NetName == 'AC_L' || A.NetName == 'AC_LF' || A.NetName == 'AC_N') && (B.NetName == 'AC_L' || B.NetName == 'AC_LF' || B.NetName == 'AC_N') && A.NetName != B.NetName"))
''')
print("saved", out)
