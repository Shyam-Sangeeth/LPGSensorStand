"""Build ml.json for the page's language switch and check it.

python translate/check.py units.json web/ml.json [translation sources...]

units.json: the page's current English units (from translate/extract.js).
Sources, later ones winning: a folder of agy batches (en-N.json + ml-N.json, matched by id), or a JSON object
{english: malayalam} such as an earlier ml.json or a file of hand fixes.
Writes the translations for the page's current units and reports: missing, changed tags or attributes, changed
<code>, dropped numbers, dropped part names, no Malayalam.
"""
import json, re, sys, glob, collections, os

units = json.load(open(sys.argv[1], encoding="utf-8"))
tr = {}
for src in sys.argv[3:]:
    if os.path.isdir(src):
        for f in sorted(glob.glob(os.path.join(src, "en-*.json"))):
            g = f.replace("en-", "ml-")
            if not os.path.exists(g): print("no", g); continue
            en = {o["id"]: o["en"] for o in json.load(open(f, encoding="utf-8"))}
            for o in json.load(open(g, encoding="utf-8")):
                if o["id"] in en: tr[en[o["id"]]] = o["ml"].replace("\n", " ").strip()
    else:
        tr.update(json.load(open(src, encoding="utf-8")))

TAG = re.compile(r"<[^>]+>")
CODE = re.compile(r"<code>.*?</code>", re.S)
ENT = {"&rsquo;": "’", "&lsquo;": "‘", "&ldquo;": "“", "&rdquo;": "”", "&plusmn;": "±", "&deg;": "°", "&middot;": "·",
       "&times;": "×", "&minus;": "−", "&nbsp;": " ", "&amp;": "&", "&Omega;": "Ω", "&mdash;": "—", "&ndash;": "–", "&#8599;": "↗"}
def plain(s):
    for k, v in ENT.items(): s = s.replace(k, v)
    return s
NUM = re.compile(r"\d+(?:[.,]\d+)?")
# tokens that must survive: part numbers, designators, pins, all-caps abbreviations, file names
KEEP = re.compile(r"[A-Za-z0-9_.\-]+\.(?:stl|zip|csv|pdf|gbr|gtl|gbl|gts|gbs|gto|gbo|gm1|drl|kicad_pcb|scad|json|glb)"
                  r"|\b(?:[A-Z]{2,}[A-Z0-9\-²]*|[A-Z]+[0-9][A-Z0-9\-]*|[A-Z][0-9]+)\b")
MAL = re.compile(r"[\u0D00-\u0D7F]")
OK_LOST = {"I", "A", "OK", "DANGER"}   # words the translation may replace

problems = collections.defaultdict(list)
out = {}
for u in units:
    en = u["key"]
    m = tr.get(en)
    if m is None:
        # nothing to translate: only part numbers, pins, numbers, file names
        if re.search(r"[a-z]{3,}", TAG.sub(" ", CODE.sub(" ", plain(en)))): problems["missing"].append((en, ""))
        continue
    if m == en:   # kept in English on purpose: recorded, so it doesn't show as missing
        out[en] = m; continue
    if sorted(TAG.findall(en)) != sorted(TAG.findall(m)): problems["tags"].append((en, m))
    if sorted(CODE.findall(en)) != sorted(CODE.findall(m)): problems["code"].append((en, m))
    te, tm = TAG.sub(" ", plain(en)), TAG.sub(" ", plain(m))
    if collections.Counter(NUM.findall(te)) - collections.Counter(NUM.findall(tm)): problems["numbers"].append((en, m))
    lost = {k for k in KEEP.findall(te) if k not in tm} - OK_LOST
    if lost: problems["names " + ",".join(sorted(lost))].append((en, m))
    if not MAL.search(tm): problems["no Malayalam"].append((en, m))
    out[en] = m

for k, v in problems.items():
    print(f"{k}: {len(v)}")
    for en, m in v[:40]:
        print(f"     en: {en[:200]}\n     ml: {m[:200]}")
json.dump(out, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)
print(len(out), "translated;", len(units), "units on the page")
