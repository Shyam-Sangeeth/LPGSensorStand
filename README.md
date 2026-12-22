# LPG cylinder level sensor stand

A stand that measures how much gas is left in a domestic LPG cylinder, two ways: an ultrasonic sensor
(DYP-L062MCW) pressed against the outside of the cylinder's bottom measures the height of the liquid, and four load
cells under the stand's corners weigh the cylinder. An ESP-01 on a small PCB reads both. Nothing goes inside the
cylinder, and cylinders can be swapped: a spring holds the sensor against whichever one is set on the stand.

**Build guide:** https://shyam-sangeeth.github.io/LPGSensorStand/

The guide has an interactive 3D model of the stand, a cross-section of every printed part, the circuit, a 3D view
and a layer-by-layer Gerber view of the PCB, a shopping list, and the settings for ordering the printed parts and the
PCB from robu.in. It's in English and Malayalam: the switch at the top of the page changes all of it, drawings
included, and `?lang=ml` opens it in Malayalam.

## What's here

| Path | What it is |
|---|---|
| `lpg-stand.scad` | The whole mechanical design in OpenSCAD: stand, electronics box, load-cell feet. Set `part` to export one. |
| `stl/` | Every printed part, already turned the way it prints, and `PRINT-LIST.txt`. Also zipped as `lpg-stand-stl.zip`. |
| `pcb/` | The KiCad 10 board (`lpg-sensor.kicad_pcb`), its Gerber zip, the 1:1 check sheet and the parts list (`BOM.csv`). |
| `pcb/place.py`, `pcb/build.py` | Scripts that place the parts and route the board in KiCad's Python. |
| `pcb/export.sh` | Builds the board, checks it (`drc.sh`) and exports the Gerber zip, check sheet, layer drawings and renders. It stops if the check fails or the Gerbers have no copper pour. |
| `web/` | The build guide page and the files it loads (3D models, part previews, `ml.json` with the Malayalam). `publish-pages.sh` copies it, with the downloads, to the `gh-pages` branch that GitHub Pages serves. |
| `translate/` | Scripts that list the page's text for translating, check `ml.json` against it, and check that Malayalam drawing labels still fit. See its README. |
| `*.py` in the root | Scripts that draw the page's diagrams and sections from the design's numbers. |
| `firmware/` | A first ESP-01 sketch. The software side of the guide isn't written yet ([#7](https://github.com/Shyam-Sangeeth/LPGSensorStand/issues/7)). |

## Status

Designed and checked on screen: the PCB passes KiCad's design rule check, and the parts' fits are checked in the
3D model. Nothing has been printed, ordered or built yet.

## Safety

The electronics box contains 230 V mains. Build it only if you're comfortable working with mains, keep the lid on
while it's plugged in, and read the safety notes in the guide.
