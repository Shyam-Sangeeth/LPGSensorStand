"""Builds the page's "Circuit and PCB" section (circuit_section.html) from circuit-esp01.svg and gerber_view.html."""
gerber = open("gerber_view.html", encoding="utf-8").read()  # from gen_gerber_view.py
svg01 = open("circuit-esp01.svg", encoding="utf-8").read()    # python gen_circuit.py esp01

parts = [
    ("J2", "Screw terminal, 2-pin, 5.08 mm", "the mains cord: live to pin 2, neutral to pin 1"),
    ("F1", "Glass fuse 5 &times; 20 mm, 1 A, in two clips", "in the live wire, straight after J2"),
    ("RV1", "Varistor 10D561K", "across the AC input; Hi-Link lists it as required"),
    ("U1", "HLK-5M03, 230 V AC to 3.3 V, 5 W", "powers everything else"),
    ("C1", "220 &micro;F electrolytic, 10 V or more", "smooths the 3.3 V; stripe (&minus;) to GND. Hi-Link recommends 100&ndash;220 &micro;F"),
    ("C2", "100 nF ceramic", "beside C1"),
    ("U2", "ESP-01 (ESP8266), in a 2 &times; 4 socket", "reads the sensor and the HX711, and connects to Wi-Fi"),
    ("R1, R2", "4.7 k&Omega;", "pull-ups on the sensor's SDA and SCL (GPIO 0 and 2)"),
    ("R3", "10 k&Omega;", "pull-up on the ESP-01's RST"),
    ("J1", "JST XH 4-pin socket", "the sensor's extension cable"),
    ("J3", "Screw terminal, 4-pin, 3.5 mm", "the four load cells' joined wires"),
    ("U3", "HX711 module, in a 1 &times; 6 and a 1 &times; 4 socket", "reads the load cells"),
]
rows = "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in parts)
h3 = 'style="font:600 18px Inter,sans-serif;margin:0 0 8px"'

html = f'''<section class="band" id="circuit">
<div class="wrap">
  <h2>Circuit and PCB</h2>
  <p>An ESP-01 (ESP8266) on a PCB in the <a href="#box">electronics box</a> reads the sensor and the load cells. The HLK-5M03 turns 230 V AC into 3.3 V for everything: the ESP-01, the sensor and the HX711, which reads the four load cells. All grounds are joined.</p>
  <figure style="margin-top:20px;max-width:1100px">{svg01}<figcaption>Wire colours are the sensor&rsquo;s and the cells&rsquo; own. The PCB below is this circuit.</figcaption></figure>
  <div class="two" style="margin-top:24px">
    <div>
      <h3 {h3}>Parts</h3>
      <div class="scroll"><table><thead><tr><th>Ref</th><th>Part</th><th>Job</th></tr></thead><tbody>{rows}</tbody></table></div>
    </div>
    <div>
      <h3 {h3}>Notes</h3>
      <ul class="tips">
        <li><b>Four pins, all used.</b> The ESP-01 has exactly four free pins: GPIO 0 and 2 for the sensor, whose pull-ups R1 and R2 also hold both pins high at power-on, as the ESP-01 needs to start up, and RX and TX for the HX711.</li>
        <li><b>ESP-01 or ESP-01S:</b> either works. The board ties EN to 3.3 V and pulls RST up through R3, which the plain ESP-01 needs and the ESP-01S already has on the module.</li>
        <li><b>The ESP-01S&rsquo;s blue LED may flicker.</b> On the ESP-01S it sits on GPIO 2, the sensor&rsquo;s SCL, so it can flicker faintly whenever the sensor is read. That&rsquo;s normal, not a fault. Some ESP-01S modules also have their own pull-ups on GPIO 0 and 2; together with R1 and R2 that makes about 3.4 k&Omega;, still inside the sensor&rsquo;s 3&ndash;10 k&Omega;.</li>
        <li><b>C1 and C2 smooth the 3.3 V.</b> The ESP-01 draws short bursts of a few hundred milliamps when Wi-Fi transmits.</li>
        <li><b>3.3 V only.</b> The sensor, the pull-ups and the HX711 all run on the same 3.3 V, so no signal goes above what the ESP-01&rsquo;s pins take.</li>
      </ul>
    </div>
  </div>

  <h3 id="pcb" style="font:600 20px Inter,sans-serif;margin:36px 0 8px">PCB</h3>
  <p>Everything on one board, 120 &times; 50 mm, two layers: the mains terminal, the fuse, the varistor and the HLK-5M03 on the left; the ESP-01 and the HX711 module in sockets on the right; screw terminals for the load cells and a socket for the sensor by a notch in the edge, where the wires come up through the box floor. Designed in KiCad, and KiCad's design rule check passes.</p>
  <div id="pcbview" style="position:relative;height:min(60vh,480px);margin-top:16px;max-width:900px;border-radius:12px;overflow:hidden;background:var(--panel);touch-action:none" role="img" aria-label="3D view of the PCB, which you can turn and zoom: the black HLK-5M03 power module with the mains terminal, the varistor and the glass fuse in its two clips beside it, the sensor's JST socket and the load-cell terminal by the notch, and the ESP-01 and HX711 modules plugged into their sockets">
    <p id="pcbmsg" style="position:absolute;inset:0;display:grid;place-items:center;margin:0;color:var(--mute)">Loading the 3D board&hellip;</p>
  </div>
  <div class="vctl" style="max-width:900px"><span class="note" style="margin:0">Drag to turn it, scroll or pinch to zoom.</span><button id="pcbreset" type="button">Reset view</button></div>
  <p style="margin-top:14px"><b>Files:</b> <a href="lpg-sensor-gerbers.zip" data-file="lpg-sensor-gerbers.zip" download>Gerber and drill files</a> (zip, for the PCB maker) &middot; <a href="#gerberview">Gerber view</a> (below, layer by layer) &middot; <a href="check-1to1.pdf" data-file="check-1to1.pdf" download>1:1 check sheet</a> (PDF) &middot; <a href="BOM.csv" data-file="BOM.csv" download>parts list</a> (CSV)</p>
{gerber}  <div class="two" style="margin-top:24px">
    <div>
      <h3 {h3}>Before you order</h3>
      <ul class="tips">
        <li><b>Print the 1:1 check sheet</b> (<code>check-1to1.pdf</code>) at 100 %, with no "fit to page". Its 50 mm bar must measure 50 mm. Then lay your HLK-5M03, ESP-01, HX711 module and fuse clips on it and check the pins land on the pads.</li>
        <li><b>HX711 module size: checked.</b> Its listed size, 34.3 × 20 mm, matches the outline the board is drawn for (34.3 × 20.7 mm, sockets 30.48 mm apart, E+ and GND at the same end), checked on 22 Dec 2026. When yours arrives, lay it on the check sheet to confirm its pin rows land on the sockets: if they don't, the drawing gets one new number.</li>
      </ul>
    </div>
    <div>
      <h3 id="pcb-build" {h3}>Ordering and building</h3>
      <ul class="tips">
        <li><b>Order</b> by uploading <code>lpg-sensor-gerbers.zip</code> to JLCPCB or PCBWay: 2 layers, 1.6 mm, the default options. If the maker asks about slots, it has four plated ones, for the fuse clips.</li>
        <li><b>Mains is kept apart:</b> 8 mm or more from every 230 V track and pad to anything on the 3.3 V side, a rule KiCad checks, and no copper pour in the mains corner.</li>
        <li><b>The fuse is on the board:</b> F1, a 5 &times; 20 mm glass fuse in two clips, in the live wire straight after J2, so it also protects against a failed varistor. Its clips&rsquo; legs go into slots, so solder them with a fuse clipped in: it sets their spacing (the slots take clips 13 to 20.5 mm apart). Use 1 A. A slow-blow (T1A) is best; a fast 1 A from a glass-fuse kit should still survive the HLK switching on, and if it blows the moment you plug in with nothing wrong, fit 2 A, never more.</li>
        <li><b>Sensor cable:</b> the board takes a 4-pin JST XH plug (2.5 mm, often sold as 2.54 mm), wired from the top 1 3V3, 2 GND, 3 SCL, 4 SDA, as printed on the board. The sensor&rsquo;s own lead ends in a 1.25 mm plug, so join the XH kit&rsquo;s cable to it: to a 1.25 mm 4-pin pigtail that takes the sensor&rsquo;s plug, or to the sensor&rsquo;s wires with the plug cut off. Match the wires by job, not colour, since the kit&rsquo;s colours are its own: the sensor&rsquo;s red to pin 1, black to 2, yellow to 3 and green to 4. Solder and heat-shrink each joint, and check the joined cable reaches the box with the slack loop.</li>
        <li><b>Solder the low parts first:</b> resistors, C2, the sockets, then C1, the terminals, the fuse clips, the varistor and the HLK last. The ESP-01 and HX711 plug in afterwards.</li>
        <li><b>Test before the ESP-01 goes in:</b> with the board powered, measure 3.3 V between the socket's VCC and GND pins.</li>
      </ul>
    </div>
  </div>

</div>
</section>
'''
open("circuit_section.html", "w", encoding="utf-8").write(html)
print("ok")
