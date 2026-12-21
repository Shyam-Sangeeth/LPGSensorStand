# Builds the page's shopping list from shopping-list.csv: an item with a link shows as a highlighted link
# that opens the shop's page; one without shows as plain text. Writes shopping_list.html.
import csv, html, pathlib
from urllib.parse import urlparse
rows = list(csv.DictReader(open("shopping-list.csv", encoding="utf-8")))
E = lambda s: html.escape(s, quote=True)
def shop(u):
    h = urlparse(u).netloc.removeprefix("www.")
    return "amazon.in" if h in ("amzn.in", "amazon.in") else h
groups, out = [], []
for r in rows:
    if r["group"] not in groups: groups.append(r["group"])
linked = sum(1 for r in rows if r["link"].strip())
for g in groups:
    out.append(f'    <h3 class="shopg">{E(g)}</h3>\n    <ol class="shop">')
    for r in (r for r in rows if r["group"] == g):
        u = r["link"].strip()
        name = (f'<a href="{E(u)}" target="_blank" rel="noopener noreferrer">{E(r["item"])}<span class="shopx" aria-hidden="true"> &#8599;</span></a>'
                f' <span class="shoph">{E(shop(u))}</span>') if u else f'<span class="shopn">{E(r["item"])}</span>'
        note = f'<span class="shopnote">{E(r["note"])}</span>' if r["note"].strip() else ""
        out.append(f'      <li value="{int(r["num"])}"><div class="shoprow"><span class="shopi">{name}{note}</span><span class="shopq">{E(r["qty"])}</span></div></li>')
    out.append("    </ol>")
html_out = f'''<section class="band panel" id="shop">
<div class="wrap">
  <h2>Shopping list</h2>
  <p class="lead">Everything to build it. A highlighted name opens the shop&rsquo;s page; the rest are common parts from any electronics or hardware shop.</p>
  <div class="shopwrap">
{chr(10).join(out)}
  </div>
</div>
</section>
'''
pathlib.Path("shopping_list.html").write_text(html_out, encoding="utf-8")
print(linked, "of", len(rows), "linked")
