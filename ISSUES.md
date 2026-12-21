# Issues

The issues are on GitHub: https://github.com/Shyam-Sangeeth/lpg-sensor-stand/issues. This file keeps the log from
before the repo existed, with each entry's issue number. New bugs and improvements go straight to GitHub.

## Clip the PCB and the lid into the box instead of screwing them (enhancement)

Why: screwing the board down and the lid on means six small self-tapping screws in printed plastic, which wear their
holes out each time the box is opened.

What: four pins on the posts locate the PCB through its corner holes, and two snap hooks at each short end hold it
down. Four tabs on the lid click into slots in the long walls; opening it needs a small screwdriver, because there is
mains inside. The bracket stays screwed to the MDF. Sizes are the `clip` and `lid_tab` parameters in `lpg-stand.scad`.

Done on 2026-12-22 (box_pcb, lid_pcb, box_perfboard and lid_perfboard STLs re-exported). Not printed or test-fitted yet.

Filed as #1 (closed).

## Report whether the cylinder is seated, for Home Assistant (enhancement)

Why: the user wants to see when the cylinder isn't sitting properly on the sensor. An LED on the box was the first
idea, but the ESP-01 has no free GPIO (two for the sensor's I2C, two for the HX711), so Home Assistant shows it instead.

What: the ESP-01 sketch counts the cylinder as seated while the sensor hears an echo through its bottom (one miss
allowed) and, with the load cells, 5 kg or more is on the platform. Its page shows it, and `/state` returns JSON
(`seated`, `level_mm`, `kg`, `gas_kg`) for a Home Assistant REST sensor; the page gives the YAML. An empty cylinder
shows as not seated.

Done on 2026-12-22. The sketch hasn't been compiled (no Arduino CLI on this PC).

Filed as #2 (closed).

## Show the PCB box in the 3D viewer and the box drawings (enhancement)

Why: the PCB is the build being made, but the viewer and the "Electronics box" drawings still showed the ESP32 on
perfboard.

What: the viewer loads KiCad's GLB of the board with KiCad's top view as its texture, adds the ESP-01 and HX711
modules, and routes the sensor, load-cell and mains wires to J1, J3 and J2. The top view and side section are redrawn
for the PCB box (`box-drawings-pcb.py`), and the section's text describes the PCB, with the perfboard as the
alternative.

Done on 2026-12-22.

Filed as #3 (closed).

## Redesign the stand for the IMPRINT 1.2 x 12 x 52 mm spring (enhancement)

Why: a light 25 mm spring wasn't on Robu, and Amazon.in's were expensive. The user picked an IMPRINT compression spring,
1.2 mm wire, 12 mm OD, 52 mm long, pack of 2.

What: one spring, in the centre, with the sensor's cable through its 9.6 mm middle. The spring housing gets a guide
tube (13 mm inside, 16.4 tall) so the thin spring can't bend sideways, and the cup's underside gets a recess the tube
slides into plus a 13.2 mm seat for the spring's top. The housing now prints floor down, with supports under its flange
only. `spring` in `lpg-stand.scad` sets the spring's size. Estimated push: about 0.9 kg with no cylinder, 2.9 kg under
the user's cylinder (assumes about 10 working coils).

Done on 2026-12-22 (cup.stl and spring_housing.stl re-exported). Still to check: the spring must squash flat to under
20.4 mm for the lowest cylinders (B = 5); count its coils when it arrives.

Filed as #4 (closed).

## The fitting steps don't fix the sensor into the cup (documentation)

What happens: the page had the sensor just drop into the cup's pocket (34.4 mm for a 33.8 mm sensor), held only by
gravity and its cable. When a cylinder is lifted off, the grease between the sensor's face and the steel can pull the
sensor out of the cup with it, leaving it hanging by its cable.

Found in a question from the user on 2026-12-22.

Fixed on 2026-12-22: a new fitting step puts 3 or 4 dots of hot glue or neutral-cure silicone between the sensor's side
and the pocket wall, off the face and out from under it.

Filed as #5 (closed).

## Weighing and wiring sections still describe the ESP32 on perfboard as the build (documentation)

What happens: after the PCB became the main build, "Another way: weigh the cylinder" still said the HX711 "fits on the
perfboard beside the ESP32 (marked in the box drawing above)", its wiring table only gave ESP32 pins, its drawing
labelled the box "HX711 + ESP32", calibration only described the ESP32's Serial Monitor, and the circuit diagram's
intro called the ESP32 drawing "everything in the box".

Found in a docs check on 2026-12-22.

Fixed on 2026-12-22: the HX711 plugs into the PCB's sockets, the load-cell wires go into J3 by its printed labels,
DT and SCK are noted as wired on the board, calibration points to the ESP-01's web page, the drawing says ESP-01, the
circuit intro names the ESP32 version, and the sensor wiring section says J1 does it on the PCB.

Filed as #6 (closed).

## Write the software side of the docs (enhancement)

Why: on 2026-12-22 the user asked for the page to cover only the hardware for now, and to come back to the software
later.

What was taken out of the page: the I2C reading example in "Wiring", the "Calibrate to percent" mounting tip, the
ESP-01's setup steps (first upload, Wi-Fi updates, its web page, the seated flag, Home Assistant, calibration), its
sketch and Home Assistant YAML, the firmware-upload sentence in the box's safety notes, and the weighing section's
"Reading it" sketch and two tips that describe what the sketch does. The page as it was is in
`web/archive/index-with-software.html`; the ESP-01 sketch is in `firmware/lpg_esp01/`. The generators
(`circuit-section.py`, `weigh-drawings.py`) no longer produce those parts.

Filed as #7.

## Put the fuse on the PCB (enhancement)

Why: the user chose robu.in's 5 x 20 mm fuse clips (R260424) and glass fuse kit instead of an in-line holder on the cord.

What: F1 sits in the live wire straight after J2, before the varistor and the HLK-5M03, at KiCad (20, 43) under the
HLK. The clips' spacing along the fuse isn't published, so each leg goes into a 5 mm plated slot (clips 13 to 20.5 mm
apart) and the clips are soldered with a fuse in them. The 8 mm mains rule and a 2.4 mm rule between L, fused L and N
cover the new net; DRC passes. Footprint and VRML model: `pcb/mk_fuse.py`, `pcb/lpg.pretty`. Rating: 1 A, slow-blow
preferred; the kit (out of stock on 2026-12-22) is probably fast-blow.

Done on 2026-12-22 (Gerbers, drill, check sheet, BOM, renders and the page updated). Not ordered or tested.

Filed as #8 (closed).

## Gerber download and an interactive 3D PCB on the page (enhancement)

Why: the user asked for the Gerber files and a 3D view of the PCB in the docs.

What: the PCB section now has a 3D view you can turn and zoom (KiCad's GLB, KiCad's top view as its texture, plus the
ESP-01, HX711 and fuse, which KiCad has no models for; `web/pcb-viewer.js`), and links to the Gerber zip, the 1:1
check sheet and the BOM.

Done on 2026-12-22.

Filed as #9 (closed).

## Gerber view on the page (enhancement)

Why: the user asked for a Gerber view in the PCB section's Files list.

What: a "Gerber view" link in the Files list jumps to a layer-by-layer view below the 3D board: copper, solder mask and
silkscreen for the top or the bottom (mirrored, as you'd hold it), the drill holes and slots read from the Excellon
files, and the board outline. Each layer can be turned off; drag to move, scroll or pinch to zoom. The layers come from
`kicad-cli pcb export svg` (`pcb/svg-layers`), built by `gerber-view.py` into `gerber_view.html`, which
`circuit-section.py` puts in the page; the controls are in `web/gerber-view.js`. Checked in headless Edge: top,
bottom, mask off, zoomed, light and dark.

Done on 2026-12-22.

Filed as #10 (closed).

## Shopping list on the page (enhancement)

Why: the user asked for a purchase list in the docs, each item's name linking to the shop where there's a link.

What: a "Shopping list" section at the end of the page (with a jump link under the intro): 35 items in five groups,
with quantities and notes. 13 names link to robu.in or amazon.in and are highlighted; the rest are parts he has or can
buy locally. The list lives in `shopping-list.csv`; `shopping-list.py` builds `shopping_list.html` and
`shopping-splice.py` puts it into `web/index.html`. Checked in headless Edge, light and dark.

Done on 2026-12-22.

Filed as #11 (closed).

## Page describes only the ESP-01 PCB build, with the load-cell feet as standard (documentation)

Why: the page still carried the ESP32-on-perfboard version, a glued-on sensor and ESP32/Arduino pin tables, and called
the weighing feet "another way", though the build is the ESP-01 PCB on the load-cell feet. The user asked to tidy the
docs and chose to remove the ESP32 material and make weighing part of the build.

What changed on the page:
- Intro: the caption and drawing no longer show a glued-on sensor (grease in the stand) or an ESP32/Arduino; the page's
  search summary was rewritten.
- Stand: the board stands on the load-cell feet (no plain feet); the extension cable points to how it's made.
- "Load-cell feet: weigh the cylinder too" moved up after the cross-sections, as a second reading; its wiring table and
  drawing go to the PCB's J3, not ESP32 pins.
- Electronics box: PCB only; the separate "Box for the PCB" text, photo and fitting steps were folded in; perfboard,
  USB-power and in-line-fuse lines removed.
- "Circuit and PCB": the ESP-01 circuit with a parts table for the PCB and notes; the ESP32 drawing, its parts table
  and the "ESP-01 version" subsection removed.
- "The sensor": J1 pin table and tips for the stand, replacing "Wiring" (ESP32/Arduino) and "Mounting tips" (glue).
- Shopping list lead shortened; section backgrounds alternate again.

The perfboard box STLs and `electronics = "perfboard"` stay in the project, just not on the page. Before the tidy:
`web/archive/index-before-tidy.html`. Checked in headless Edge: no script errors, every in-page link resolves,
each changed section looked at in light and dark.

Done on 2026-12-22.

Filed as #12 (closed).

## Remove files the ESP-01 PCB build no longer needs (enhancement)

Why: after the page went PCB-only, the project still held the ESP32/perfboard material, old renders and scratch files.
The user asked to delete what's no longer required and picked all four groups offered.

What (to the Recycle Bin, 22 Dec 2026): circuit.svg/.png (ESP32 circuit), circuit-esp01.png (old render), the three
perfboard box STLs, box-drawings.py and box-sections.py (old perfboard-box scripts), the preview/ PNGs (keeps
preview/section/svg), pcb/j2-*.png, pcb/render-bottom.png, pcb/pcb3d.stl, web/cup.stl, web/pcb-3d.png (also removed
from the artifact), the measure/ folder and web/archive/index-before-tidy.html. lpg-stand.scad lost its
electronics = "perfboard" option; the box, lid and bracket it exports are unchanged (same triangles as before the
edit). stl/PRINT-LIST.txt and lpg-stand-stl.zip now hold the PCB box only; circuit-drawing.py draws the ESP-01 circuit
by default. weigh-drawings.py now rebuilds the page's current weighing section exactly (its old copy still had ESP32 text).

Done on 2026-12-22.

Filed as #13 (closed).

## robu order settings, part previews and PETG colours on the page (enhancement)

Why: the user orders the printed parts and the PCB from robu's online services and asked for their settings in the docs,
with a preview of each part, and for nicer print colours, chosen by me.

What: a new "Ordering from robu" section after the shopping list. Printed parts: a table with a preview of each part as
it prints (web/parts/*.png, rendered by part-render.html and part-previews.js), file, quantity, PETG colour, infill,
robu's quote of 22 Dec 2026 (Rs 2,062 in all) and how it prints, plus the settings for every part (0.2 mm standard
quality, PETG, mm, no rotation) and what to tell robu about supports and walls. PCB: every option on robu's PCB form
with its setting and why, the slot remark and the quote (Rs 1,553 for 5). Colours, from robu's PETG range: white box,
lid and bracket; blue sleeve, spring housing and load-cell holders; orange cup and guide blocks; black feet. The 3D
model and the drawings use them (the guide blocks were green, which robu doesn't offer in PETG). The shopping list
links both robu services. Built by order-settings.py. Checked in headless Edge.

Done on 2026-12-22.

Filed as #14 (closed).

## Publish the project on GitHub and serve the build guide with GitHub Pages (enhancement)

Repo: Shyam-Sangeeth/lpg-sensor-stand. `publish-pages.sh` builds the `gh-pages` branch from `web/` and the downloads;
GitHub Pages serves it at https://shyam-sangeeth.github.io/lpg-sensor-stand/. Done on 2026-12-22.

Filed as #15 (closed).
