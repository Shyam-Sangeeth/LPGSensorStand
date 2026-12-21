"""Writes the 5x20 mm fuse-clip footprint (lpg.pretty) and its VRML model (fuse_5x20_clips.wrl).
Generic clips (robu.in R260424): two legs about 5.3 mm apart across the fuse. Their spacing along the fuse isn't given,
so each leg goes into a 5 mm slot: the clips can sit 13 to 20.5 mm apart, and the fuse sets it while they're soldered."""
import math, uuid
CX, LEG, SLOT = 8.4, 2.65, 5.0          # clip centres at +-CX along the fuse, legs at +-LEG across it
u = lambda: str(uuid.uuid4())
def line(x1, y1, x2, y2, layer, w):
    return f'\t(fp_line (start {x1} {y1}) (end {x2} {y2}) (stroke (width {w}) (type solid)) (layer "{layer}") (uuid "{u()}"))\n'
def rect(x1, y1, x2, y2, layer, w):
    return "".join(line(*a, layer, w) for a in [(x1, y1, x2, y1), (x2, y1, x2, y2), (x2, y2, x1, y2), (x1, y2, x1, y1)])
pads = ""
for num, x in (("1", -CX), ("2", CX)):
    for y in (-LEG, LEG):
        pads += (f'\t(pad "{num}" thru_hole oval (at {x} {y}) (size {SLOT + 1.2} 2.5) (drill oval {SLOT} 1.3) '
                 f'(layers "*.Cu" "*.Mask") (remove_unused_layers no) (uuid "{u()}"))\n')
silk = line(-4.9, -2.5, 4.9, -2.5, "F.SilkS", 0.12) + line(-4.9, 2.5, 4.9, 2.5, "F.SilkS", 0.12)
fab = rect(-10, -2.5, 10, 2.5, "F.Fab", 0.1) + rect(-CX - 2, -3.4, -CX + 2, 3.4, "F.Fab", 0.1) + rect(CX - 2, -3.4, CX + 2, 3.4, "F.Fab", 0.1)
crt = rect(-12.1, -4.4, 12.1, 4.4, "F.CrtYd", 0.05)
name = "Fuseholder_Clip-5x20mm_Generic_Slotted"
fp = f'''(footprint "{name}"
\t(version 20260206)
\t(generator "pcbnew")
\t(generator_version "10.0")
\t(layer "F.Cu")
\t(descr "Two generic 5x20 mm fuse clips, legs 5.3 mm apart across the fuse, in 5 mm slots so the fuse sets the clips' spacing (13 to 20.5 mm)")
\t(tags "fuse clip 5x20")
\t(property "Reference" "F1" (at -6.6 5.9 0) (layer "F.SilkS") (uuid "{u()}") (effects (font (size 1 1) (thickness 0.15))))
\t(property "Value" "{name}" (at 0 0 0) (layer "F.Fab") (uuid "{u()}") (effects (font (size 0.8 0.8) (thickness 0.12))))
\t(attr through_hole)
{silk}{fab}{crt}{pads}\t(model "${{KIPRJMOD}}/fuse_5x20_clips.wrl" (offset (xyz 0 0 0)) (scale (xyz {1/2.54:.6f} {1/2.54:.6f} {1/2.54:.6f})) (rotate (xyz 0 0 0)))
)
'''
open(f"lpg.pretty/{name}.kicad_mod", "w", encoding="utf-8").write(fp)

# ---- VRML model, in mm (the footprint scales it to KiCad's 0.1 inch units); z = 0 is the board's top ----
shapes = []
def cyl_x(cx, r, x0, x1, n=28):
    pts, faces = [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        pts += [(x0, r * math.cos(a), cx + r * math.sin(a)), (x1, r * math.cos(a), cx + r * math.sin(a))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
    pts += [(x0, 0, cx), (x1, 0, cx)]
    for i in range(n):
        j = (i + 1) % n
        faces.append((2 * n, 2 * j, 2 * i)); faces.append((2 * n + 1, 2 * i + 1, 2 * j + 1))
    return pts, faces
def box(x0, x1, y0, y1, z0, z1):
    pts = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    faces = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return pts, faces
def shape(geo, rgb, transp=0.0, spec=0.3):
    pts, faces = geo
    c = ", ".join(f"{x:.3f} {y:.3f} {z:.3f}" for x, y, z in pts)
    f = ", ".join(", ".join(str(i) for i in fc) + ", -1" for fc in faces)
    shapes.append(f'''Shape {{ appearance Appearance {{ material Material {{ diffuseColor {rgb} specularColor {spec} {spec} {spec} shininess 0.4 transparency {transp} }} }}
  geometry IndexedFaceSet {{ solid FALSE creaseAngle 0.6 coord Coordinate {{ point [ {c} ] }} coordIndex [ {f} ] }} }}''')
ZC, R = 7.0, 2.5                               # the fuse's axis height and radius
tin = "0.80 0.80 0.78"
for s in (-1, 1):
    x = s * CX
    shape(box(x - 2, x + 2, -3.0, -2.7, 0, ZC + 1.5), tin, spec=0.6)        # the clip's two cheeks
    shape(box(x - 2, x + 2, 2.7, 3.0, 0, ZC + 1.5), tin, spec=0.6)
    shape(box(x - 2, x + 2, -3.0, 3.0, ZC - R - 0.3, ZC - R), tin, spec=0.6)  # its cradle under the fuse
    shape(box(x - 0.5, x + 0.5, -3.0, -2.7, -3.0, 0), tin, spec=0.6)         # legs through the board
    shape(box(x - 0.5, x + 0.5, 2.7, 3.0, -3.0, 0), tin, spec=0.6)
    shape(box(s * 10, s * 10.4, -1.2, 1.2, ZC - R, ZC + 1.0), tin, spec=0.6)  # end stop
    shape(cyl_x(ZC, R + 0.05, min(s * 10, s * 4.6), max(s * 10, s * 4.6)), "0.78 0.79 0.82", spec=0.8)  # end caps
shape(cyl_x(ZC, R - 0.05, -4.6, 4.6), "0.86 0.91 0.96", transp=0.55, spec=0.9)  # glass
shape(cyl_x(ZC, 0.15, -4.6, 4.6), "0.35 0.35 0.35")                           # the element inside
open("fuse_5x20_clips.wrl", "w").write("#VRML V2.0 utf8\n" + "\n".join(shapes) + "\n")
print("ok")
