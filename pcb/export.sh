#!/bin/sh
# Builds and checks the board (drc.sh), then makes everything that comes from it: the Gerbers and their zip, the 1:1
# check sheet, the layer SVGs for the page's Gerber view, and the renders.
set -e
cd "$(dirname "$0")"
sh drc.sh
K="/c/Users/shyam/AppData/Local/Programs/KiCad/10.0/bin/kicad-cli.exe"
B=lpg-sensor.kicad_pcb
L=F.Cu,B.Cu,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts
rm -f gerbers/* svg-layers/* lpg-sensor-gerbers.zip
"$K" pcb export gerbers --layers $L -o gerbers/ $B >/dev/null
"$K" pcb export drill --format excellon --excellon-separate-th --generate-map --map-format gerberx2 -o gerbers/ $B >/dev/null
for f in gerbers/lpg-sensor-F_Cu.gtl gerbers/lpg-sensor-B_Cu.gbl; do
  grep -q G36 "$f" || { echo "$f has no copper pour"; exit 1; }
done
python -c "import shutil; shutil.make_archive('lpg-sensor-gerbers', 'zip', 'gerbers')"
"$K" pcb export pdf --mode-single --layers Edge.Cuts,F.SilkS,F.Fab --sp --black-and-white -o check-1to1.pdf $B >/dev/null
"$K" pcb export svg --mode-multi --black-and-white --page-size-mode 2 --exclude-drawing-sheet --drill-shape-opt 0 --layers $L -o svg-layers/ $B >/dev/null
"$K" pcb render --side top --width 1600 --height 800 --quality high --background opaque -o render-top.png $B >/dev/null 2>&1
"$K" pcb render --width 1600 --height 1000 --quality high --background opaque --rotate "-45,0,30" --zoom 0.9 -o render-3d.png $B >/dev/null 2>&1
echo "exported"
