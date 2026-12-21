K="/c/Users/shyam/AppData/Local/Programs/KiCad/10.0"
KICAD_SHARE="$(cygpath -w "$K/share/kicad")" "$K/bin/python.exe" build.py 2>&1 | tail -2 && "$K/bin/kicad-cli.exe" pcb drc --format json --refill-zones -o drc.json lpg-sensor.kicad_pcb >/dev/null 2>&1
python - <<'PY'
import json
from collections import Counter
d=json.load(open('drc.json'))
V=d.get('violations',[]); U=d.get('unconnected_items',[])
print('violations',len(V),'unconnected',len(U)); print(Counter((v['severity'],v['type']) for v in V))
for v in V:
    if v['type'] not in ('silk_overlap',) or len(V)<15:
        print(v['severity'][:4],v['type'],'|',v['description'][:80],'|',[(i['description'][:45], round(i['pos']['x'],2), round(i['pos']['y'],2)) for i in v['items']])
for v in U: print('UNCONN',[(i['description'][:50], round(i['pos']['x'],2), round(i['pos']['y'],2)) for i in v['items']])
PY
