# Malayalam translation

The build guide has an English / മലയാളം switch at the top. The page itself stays in English; `web/ml.json` holds
the Malayalam, keyed by the English it replaces: a heading's or paragraph's inner HTML, a drawing label, a loose piece
of text, or an attribute such as `aria-label`. Text with no entry stays in English, so new text never breaks the
page; it just isn't translated yet.

Part numbers, pin names, units and file names stay in English (ESP-01, J3, E+, mm, `cup.stl`), as they're printed on
the parts and in the shops. The email text for robu stays in English too.

## After changing the page

Serve `web/` and run the scripts from the repo's root:

```
python -m http.server 8766 --bind 127.0.0.1 --directory web
node translate/extract.js units.json
python translate/check.py units.json web/ml.json web/ml.json
```

`check.py` lists the text that has no Malayalam yet as `missing`, and drops entries the page no longer uses. Add
the new translations as a JSON object `{"English": "Malayalam"}` and pass it as a last source:

```
python translate/check.py units.json web/ml.json web/ml.json new.json
```

It also reports translations whose HTML tags, `<code>`, numbers or part names differ from the English. Some of
those are on purpose (a label split over several lines can move a number to the next line); read each one.

Then check that drawing labels still fit, in Malayalam, against the English:

```
node translate/overflow.js en
node translate/overflow.js ml
node translate/overlap.js en overlap-en.json
node translate/overlap.js ml overlap-ml.json
```

A label that spills out of its drawing or onto another label only in Malayalam needs a shorter translation. The
scripts use Microsoft Edge in headless mode.
