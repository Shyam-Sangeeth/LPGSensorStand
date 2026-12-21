"""Builds the page's "Ordering from robu" section (order_section.html): settings for robu's 3D printing and PCB services,
with a preview of each printed part (parts/<file>.png, from part-render.html) and robu's quotes of 22 Dec 2026."""
import html

E = lambda s: html.escape(s, quote=True)
PRINT_URL = "https://robu.in/product/3d-printing-service1/"
PCB_URL = "https://robu.in/product/online-pcb-manufacturing-service/"

COLOURS = {"White": "#f1f1ec", "Blue": "#3b74c4", "Orange": "#e8742c", "Black": "#2b2f33"}
# file, name, qty, colour, infill %, quote each (Rs, incl. GST, 22 Dec 2026, quoted in black), how it prints
PARTS = [
    ("box_pcb", "Box", 1, "White", 20, 594, "Upright, standing on its plate; supports from the bed under the floor. If robu can&rsquo;t price it, upload it again or use the quote form it offers, which has a notes box."),
    ("lid_pcb", "Lid", 1, "White", 20, 98, "Top face down, tabs up."),
    ("bracket_pcb", "Bracket", 1, "White", 40, 94, "Flat, groove up."),
    ("sleeve", "Sleeve", 1, "Blue", 30, 117, "Flange down."),
    ("spring_housing", "Spring housing", 1, "Blue", 30, 231, "Floor down. Supports only under the flange, none inside the centre tube: tell robu (see below)."),
    ("cup", "Cup", 1, "Orange", 30, 92, "Collar down, no supports."),
    ("guide_block", "Guide block", 4, "Orange", 20, 76, "Made for a 300 mm foot ring."),
    ("cell_holder", "Load-cell holder", 4, "Blue", 60, 70, "Carries the cylinder. Drawn for 34 &times; 34 &times; 7.8 mm cells: check yours first."),
    ("cell_foot", "Load-cell foot", 4, "Black", 60, 63, "Carries the cylinder; black hides floor scuffs."),
]
total = sum(q * p for _, _, q, _, _, p, _ in PARTS)

def sw(c):
    return f'<span class="ordsw" style="background:{COLOURS[c]}"></span>PETG {c.lower()}'

rows = "\n".join(
    f'''      <tr><td class="ordimg"><img src="parts/{f}.png" alt="{E(n)}, as it prints" width="120" height="90"></td>
        <td><b>{n}</b><br><code>{f}.stl</code></td><td class="ordn">{q}</td><td>{sw(c)}</td><td class="ordn">{i} %</td>
        <td class="ordn">&#8377;{p}{f"<br><span class='ordm'>&#8377;{p * q} for {q}</span>" if q > 1 else ""}</td><td class="ordnote">{how}</td></tr>'''
    for f, n, q, c, i, p, how in PARTS)

PCB = [
    ("Gerber file", '<a href="lpg-sensor-gerbers.zip" data-file="lpg-sensor-gerbers.zip" download><code>lpg-sensor-gerbers.zip</code></a>', "robu reads it as a 2-layer, 120 &times; 50 mm board"),
    ("Base material", "FR-4", ""),
    ("Layers", "2", ""),
    ("Dimensions", "120 &times; 50 mm", "type them in if the form says it couldn&rsquo;t read them"),
    ("PCB Qty", "5", "the minimum"),
    ("Product type", "Industrial/Consumer electronics", ""),
    ("Deburring/Edge rounding", "No", ""),
    ("Different design", "1", ""),
    ("Delivery format", "Single PCB", ""),
    ("PCB thickness", "1.6 mm", "the box&rsquo;s posts and clips are drawn for it"),
    ("PCB colour", "Green", "any colour works"),
    ("Material type", "FR4 TG135", ""),
    ("Silkscreen", "White", ""),
    ("Surface finish", "HASL (with lead)", "easiest to hand-solder; lead-free HASL also works"),
    ("Outer copper weight", "1 oz", ""),
    ("Via covering", "Tented", ""),
    ("Min via hole size", "0.3 mm", "the board&rsquo;s via is 0.3 mm"),
    ("Board outline tolerance", "&plusmn;0.2 mm (regular)", ""),
    ("Remove order number", "No", "Yes keeps the maker&rsquo;s number off the board, at extra cost"),
    ("Electrical test", "Flying probe", ""),
    ("Gold fingers, castellated holes, edge plating", "No", ""),
    ("PCB Remark", "<i>4 plated slots, 5.0 &times; 1.3 mm, for the fuse clips (F1), in the PTH drill file.</i>", "so the fuse clips&rsquo; slots aren&rsquo;t drilled as round holes"),
]
pcb_rows = "\n".join(f'      <tr><th scope="row">{a}</th><td>{b}</td><td class="ordnote">{c}</td></tr>' for a, b, c in PCB)

out = f'''<section class="band panel" id="order">
<div class="wrap">
  <h2>Ordering from robu</h2>
  <p class="lead">Robu&rsquo;s online services make both the printed parts and the PCB. These are the settings to pick, and what robu quoted for them on 22 Dec 2026. Prices change, so check the quote when you order.</p>

  <h3 class="ordh">Printed parts: <a href="{PRINT_URL}" target="_blank" rel="noopener noreferrer">Robu Online FDM 3D Printing Service<span aria-hidden="true"> &#8599;</span></a></h3>
  <p>Upload one STL at a time: they&rsquo;re all in <a href="https://shyam-sangeeth.github.io/lpg-sensor-stand/lpg-stand-stl.zip" download><code>lpg-stand-stl.zip</code></a>, with a print list. For every part:</p>
  <ul class="ordchips"><li><b>Printer</b> 0.2 mm Standard Quality</li><li><b>Material</b> PETG, in the colour below</li><li><b>File unit</b> mm</li><li><b>Rotation</b> X 0, Y 0: each file is already turned the way it prints</li></ul>
  <div class="scroll">
    <table class="ordt">
      <thead><tr><th>Preview</th><th>Part</th><th>Qty</th><th>Colour</th><th>Infill</th><th>Quote</th><th>How it prints</th></tr></thead>
      <tbody>
{rows}
      </tbody>
      <tfoot><tr><td></td><td colspan="4"><b>All printed parts</b></td><td class="ordn"><b>&#8377;{total:,}</b></td><td class="ordnote">including GST; quoted in black PETG</td></tr></tfoot>
    </table>
  </div>
  <ul class="tips" style="margin-top:16px;max-width:820px">
    <li><b>Quantity:</b> robu&rsquo;s form has no quantity box. Set 4 for the guide blocks, holders and feet in the cart.</li>
    <li><b>Tell robu how to print two things.</b> Robu adds supports itself and the automatic quote has no notes box, so email them your order number with: &ldquo;Please print all parts in the orientation of the uploaded files. spring_housing: supports from the build plate under the flange only, none inside the centre tube. box_pcb and lid_pcb: 3&ndash;4 walls, for the snap clips.&rdquo;</li>
    <li><b>Why 0.2 mm:</b> the fits depend on robu&rsquo;s &plusmn;0.2 mm accuracy, which finer layers don&rsquo;t change, and the design leaves room for it (0.3 mm a side for the cup in the sleeve, 2.8 mm pins in 3.2 mm holes). Avoid the 0.6 mm nozzle: it prints the 1.6 mm clips less precisely.</li>
    <li><b>Small parts cost a minimum</b> of about &#8377;60&ndash;70 each, whatever their size or infill.</li>
  </ul>

  <h3 class="ordh">PCB: <a href="{PCB_URL}" target="_blank" rel="noopener noreferrer">Robu PCB Manufacturing Service<span aria-hidden="true"> &#8599;</span></a></h3>
  <div class="scroll">
    <table class="ordt ordpcb">
      <thead><tr><th>Option</th><th>Setting</th><th>Why</th></tr></thead>
      <tbody>
{pcb_rows}
      </tbody>
      <tfoot><tr><th scope="row">Quote</th><td><b>&#8377;1,553 for 5</b> (&#8377;310.60 each)</td><td class="ordnote">15&ndash;20 business days to make, plus shipping; the page doesn&rsquo;t say whether GST is included</td></tr></tfoot>
    </table>
  </div>
</div>
</section>
'''
open("order_section.html", "w", encoding="utf-8").write(out)
print("ok, printed parts", total)
