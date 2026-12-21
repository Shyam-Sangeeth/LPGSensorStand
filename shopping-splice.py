# Puts shopping_list.html into index.html after the weighing section (replacing an older copy), with its CSS
# and a jump link under the intro.
import pathlib, re
p = pathlib.Path("web/index.html"); s = p.read_text(encoding="utf-8")
frag = pathlib.Path("shopping_list.html").read_text(encoding="utf-8")
if 'id="shop"' in s:
    s = re.sub(r'<section class="band panel" id="shop">.*?</section>\n', frag, s, count=1, flags=re.S)
else:
    i = s.index('<section class="band" id="weigh">'); j = s.index("</section>\n", i) + len("</section>\n")
    s = s[:j] + "\n" + frag + s[j:]
css = ('.shopwrap{columns:2 420px;column-gap:56px;margin-top:8px}.shopg{font:600 17px Inter,sans-serif;margin:22px 0 4px;break-after:avoid}'
       '.shop{margin:0;padding-left:2.4em}.shop li{padding:9px 0;border-bottom:1px solid var(--line);break-inside:avoid}'
       '.shop li::marker{color:var(--mute);font-variant-numeric:tabular-nums}.shoprow{display:flex;gap:16px;justify-content:space-between;align-items:baseline}'
       '.shopi{flex:1;min-width:0}.shopq{flex:none;color:var(--mute);font-size:14px;white-space:nowrap;text-align:right}.shopnote{display:block;color:var(--mute);font-size:14px;margin-top:2px}'
       '.shop a{color:var(--wave);font-weight:600;text-decoration:underline;text-decoration-thickness:1.5px;text-underline-offset:3px}'
       '.shop a:hover,.shop a:focus-visible{text-decoration-thickness:2.5px}.shoph{font-size:12px;color:var(--mute);border:1px solid var(--line);border-radius:4px;padding:0 5px;margin-left:6px;white-space:nowrap}\n')
if ".shopwrap{" not in s:
    k = s.index("</style>"); s = s[:k] + css + s[k:]
jump = '    <p class="note"><a href="#shop">Shopping list</a>: everything to buy, with links to the shops.</p>\n'
if 'href="#shop"' not in s:
    k = s.index("    </ol>\n", s.index('<ol class="steps">')) + len("    </ol>\n"); s = s[:k] + jump + s[k:]
p.write_text(s, encoding="utf-8")
print(s.count('id="shop"'), s.count('href="#shop"'), s.count(".shopwrap{"))
