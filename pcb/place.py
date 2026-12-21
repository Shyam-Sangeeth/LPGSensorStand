"""Shared placement for the LPG sensor PCB: board outline, parts and nets. Imported by build.py; run alone to print pad positions."""
import os
import pcbnew

FP = os.path.join(os.environ["KICAD_SHARE"], "footprints")
mm = pcbnew.FromMM
def P(x, y): return pcbnew.VECTOR2I(mm(x), mm(y))

W, H = 120.0, 50.0                 # fits the box's 125 x 54 inside, 2.5 / 2 mm all round
NOTCH = (58.0, 68.0, 8.0)          # x from, x to, depth: the sensor and load-cell wires come up through the box floor here
HX_ROWS = 30.48                    # HX711 module: centre-to-centre distance between its 6-pin and 4-pin rows. MEASURE YOURS.

# (ref, library, footprint, x, y, rotation, value)
PARTS = [
    ("J2", "TerminalBlock_Phoenix", "TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal", 6.5, 22.46, 270, "230 V AC in"),   # wire openings face the board edge
    ("F1", "lpg", "Fuseholder_Clip-5x20mm_Generic_Slotted", 20.0, 43.0, 0, "1 A 5x20 glass"),   # two clips; the fuse sets their spacing
    ("RV1", "Varistor", "RV_Disc_D12mm_W4.2mm_P7.5mm", 15.0, 22.0, 270, "10D561K"),
    ("U1", "Converter_ACDC", "Converter_ACDC_Hi-Link_HLK-5Mxx", 22.0, 22.0, 0, "HLK-5M03"),
    ("C1", "Capacitor_THT", "CP_Radial_D6.3mm_P2.50mm", 64.0, 30.0, 90, "220uF 10V"),
    ("C2", "Capacitor_THT", "C_Disc_D5.0mm_W2.5mm_P5.00mm", 69.0, 31.0, 90, "100nF"),
    ("J1", "Connector_JST", "JST_XH_B4B-XH-A_1x04_P2.50mm_Vertical", 64.0, 12.0, 270, "DYP L06 (JST XH)"),
    ("J3", "TerminalBlock_Phoenix", "TerminalBlock_Phoenix_PT-1,5-4-3.5-H_1x04_P3.50mm_Horizontal", 74.0, 4.0, 270, "Load cells"),
    ("U2", "RF_Module", "ESP-01", 95.0, 15.0, 270, "ESP-01 socket"),
    ("R1", "Resistor_THT", "R_Axial_DIN0207_L6.3mm_D2.5mm_P2.54mm_Vertical", 84.0, 11.0, 270, "4.7k"),
    ("R2", "Resistor_THT", "R_Axial_DIN0207_L6.3mm_D2.5mm_P2.54mm_Vertical", 84.0, 4.0, 270, "4.7k"),
    ("R3", "Resistor_THT", "R_Axial_DIN0207_L6.3mm_D2.5mm_P2.54mm_Vertical", 86.8, 20.0, 0, "10k"),
    ("U3A", "Connector_PinSocket_2.54mm", "PinSocket_1x06_P2.54mm_Vertical", 80.0, 31.0, 0, "HX711 E/A/B"),
    ("U3B", "Connector_PinSocket_2.54mm", "PinSocket_1x04_P2.54mm_Vertical", 80.0 + HX_ROWS, 31.0, 0, "HX711 GND DT SCK VCC"),
    ("H1", "MountingHole", "MountingHole_3.2mm_M3", 3.5, 3.5, 0, ""),
    ("H2", "MountingHole", "MountingHole_3.2mm_M3", W - 3.5, 3.5, 0, ""),
    ("H3", "MountingHole", "MountingHole_3.2mm_M3", 3.5, H - 3.5, 0, ""),
    ("H4", "MountingHole", "MountingHole_3.2mm_M3", W - 3.5, H - 3.5, 0, ""),
]

# net: [(ref, pad), ...]
NETS = {
    "AC_L": [("J2", "2"), ("F1", "1")],                     # live in, to the fuse
    "AC_LF": [("F1", "2"), ("RV1", "2"), ("U1", "2")],     # fused live; the HLK's two AC pins are interchangeable
    "AC_N": [("J2", "1"), ("RV1", "1"), ("U1", "1")],
    "GND": [("U1", "3"), ("C1", "2"), ("C2", "2"), ("U2", "1"), ("J1", "2"), ("U3B", "1")],
    "+3V3": [("U1", "4"), ("C1", "1"), ("C2", "1"), ("U2", "8"), ("U2", "6"), ("R1", "1"), ("R2", "1"), ("R3", "1"),
             ("J1", "1"), ("U3B", "4")],
    "SDA": [("U2", "3"), ("R1", "2"), ("J1", "4")],          # GPIO 0
    "SCL": [("U2", "2"), ("R2", "2"), ("J1", "3")],          # GPIO 2
    "RST": [("U2", "7"), ("R3", "2")],
    "HX_DT": [("U2", "4"), ("U3B", "2")],                    # GPIO 3 (RX)
    "HX_SCK": [("U2", "5"), ("U3B", "3")],                   # GPIO 1 (TX)
    "E+": [("J3", "1"), ("U3A", "1")],
    "E-": [("J3", "2"), ("U3A", "2")],
    "A-": [("J3", "3"), ("U3A", "3")],
    "A+": [("J3", "4"), ("U3A", "4")],
}
MAINS = {"AC_L", "AC_LF", "AC_N"}


def build_board():
    b = pcbnew.BOARD()
    # outline with the notch at the top edge
    x0, x1, d = NOTCH
    pts = [(0, 0), (x0, 0), (x0, d), (x1, d), (x1, 0), (W, 0), (W, H), (0, H), (0, 0)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(P(ax, ay)); s.SetEnd(P(bx, by)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); b.Add(s)
    fps = {}
    for ref, lib, name, x, y, rot, val in PARTS:
        lib_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lpg.pretty") if lib == "lpg" else os.path.join(FP, lib + ".pretty")
        fp = pcbnew.FootprintLoad(lib_dir, name)
        assert fp is not None, name
        fp.SetReference(ref); fp.SetValue(val)
        fp.SetPosition(P(x, y)); fp.SetOrientationDegrees(rot)
        if ref == "U2":                      # ESP-01 plugs into a 2x4 socket: socket-sized holes
            for p in fp.Pads():
                p.SetDrillSize(P(1.0, 1.0)); p.SetSize(P(1.7, 1.7))
        b.Add(fp); fps[ref] = fp
    nets = {}
    for name, members in NETS.items():
        n = pcbnew.NETINFO_ITEM(b, name); b.Add(n); nets[name] = n
        for ref, pad in members:
            for p in fps[ref].Pads():           # every pad with that number (the fuse clips have two legs each)
                if p.GetNumber() == pad: p.SetNet(n)
    return b, fps, nets


def pad_xy(fps, ref, num):
    p = fps[ref].FindPadByNumber(num).GetPosition()
    return round(pcbnew.ToMM(p.x), 3), round(pcbnew.ToMM(p.y), 3)


if __name__ == "__main__":
    b, fps, nets = build_board()
    for ref, fp in fps.items():
        cy = fp.GetCourtyard(pcbnew.F_CrtYd)
        bb = cy.BBox() if cy.OutlineCount() else fp.GetBoundingBox()
        print(f"{ref:4s} crtyd x {pcbnew.ToMM(bb.GetX()):6.2f}..{pcbnew.ToMM(bb.GetRight()):6.2f}  y {pcbnew.ToMM(bb.GetY()):6.2f}..{pcbnew.ToMM(bb.GetBottom()):6.2f}  "
              + " ".join(f"{p.GetNumber()}:{pad_xy(fps, ref, p.GetNumber())}" + (f"[{p.GetNetname()}]" if p.GetNetname() else "") for p in fp.Pads() if p.GetNumber()))
