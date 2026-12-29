"""Total Value / RAP of the whole limited inventory above the inventory grid. Run from the repo root."""
import json


def rep(path, old, new):
    text = open(path, encoding="utf-8").read()
    assert old in text, "not found: " + old[:80]
    open(path, "w", encoding="utf-8").write(text.replace(old, new, 1))


rep("extension/popup.html", '<input id="invq" data-ph="invPh" hidden>',
    '<div id="worth" class="worth" hidden><span><small data-i18n="worthValue"></small><b id="wv"></b></span>'
    '<span><small data-i18n="worthRap"></small><b id="wr"></b></span><span><small data-i18n="worthCount"></small><b id="wc"></b></span></div>\n'
    '    <input id="invq" data-ph="invPh" hidden>')
rep("extension/popup.html", ".btn.alt{",
    ".worth{display:flex;gap:6px;margin-bottom:8px}\n"
    ".worth span{flex:1;padding:6px 10px;border-radius:10px;background:var(--ink);color:#fff}\n"
    ".worth span:last-child{flex:0 0 auto}\n"
    ".worth small{display:block;font-size:10px;opacity:.7}\n"
    ".worth b{color:var(--sun);font:800 13px var(--disp);font-variant-numeric:tabular-nums}\n"
    ".btn.alt{")

rep("extension/popup.js", '  $("#reqTotal").textContent = fmt(sum(S.request));\n',
    '  $("#reqTotal").textContent = fmt(sum(S.request));\n'
    '  // whole inventory, every copy counted; items without a Value count with their RAP\n'
    '  $("#worth").hidden = !S.inv.length;\n'
    '  $("#wv").textContent = fmt(S.inv.reduce((a, [id, n]) => a + price(id).v * n, 0));\n'
    '  $("#wr").textContent = fmt(S.inv.reduce((a, [id, n]) => a + Math.max(items[id] ? items[id][1] : 0, 0) * n, 0));\n'
    '  $("#wc").textContent = fmt(S.inv.reduce((a, [, n]) => a + n, 0));\n')

NEW = [  # en, tr, es, pt, de, fr, id
    ("Total Value", "Total RAP", "Limiteds"),
    ("Toplam Value", "Toplam RAP", "Limited adedi"),
    ("Valor total", "RAP total", "Limiteds"),
    ("Valor total", "RAP total", "Limiteds"),
    ("Gesamtwert", "Gesamt-RAP", "Limiteds"),
    ("Valeur totale", "RAP total", "Limiteds"),
    ("Total Value", "Total RAP", "Limited"),
]
lines = open("extension/i18n.js", encoding="utf-8").read().split("\n")
out, n = [], 0
for line in lines:
    out.append(line)
    if line.lstrip().startswith("tipAddOffer:"):
        out.append('    worthValue: "%s", worthRap: "%s", worthCount: "%s",' % NEW[n])
        n += 1
assert n == 7, "languages: %d" % n
open("extension/i18n.js", "w", encoding="utf-8").write("\n".join(out))

rep("README.md", "- **Ad preview ticket.**",
    "- **Inventory worth.** Total Value (RAP for items without a Value), total RAP and number of limiteds.\n- **Ad preview ticket.**")

m = json.load(open("extension/manifest.json", encoding="utf-8"))
m["version"] = "5.1.0"
with open("extension/manifest.json", "w", encoding="utf-8") as f:
    f.write(json.dumps(m, ensure_ascii=False, indent=2) + "\n")
print("patch applied")
