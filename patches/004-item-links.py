"""Open items on Rolimons or Roblox from the item cards and the ticket slots. Run from the repo root."""
import json


def rep(s, old, new):
    assert old in s, "not found: " + old[:80]
    return s.replace(old, new, 1)


def read(path):
    return open(path, encoding="utf-8").read()


def write(path, text):
    open(path, "w", encoding="utf-8").write(text)


p = read("extension/popup.js")
p = rep(p, "function card(id, attr, sel, count, held = 0) {",
        '''// "open on Rolimons / Roblox" links shown when hovering an item card
const links = (id) => `<span class="lk"><a href="https://www.rolimons.com/item/${id}" target="_blank" rel="noreferrer">Rolimons</a><a href="https://www.roblox.com/catalog/${id}" target="_blank" rel="noreferrer">Roblox</a></span>`;

function card(id, attr, sel, count, held = 0) {''')
p = rep(p, '<div class="art">${thumb(id)}', '<div class="art">${links(id)}${thumb(id)}')
p = rep(p, '${thumb(id)}<span class="pr">',
        '${thumb(id)}<a class="ext" href="https://www.rolimons.com/item/${id}" target="_blank" rel="noreferrer" title="Rolimons">↗</a><span class="pr">')
p = rep(p, 'document.addEventListener("click", async (e) => {\n  const b = e.target.closest(',
        'document.addEventListener("click", async (e) => {\n  if (e.target.closest("a")) return; // links open a new tab and must not change the selection\n  const b = e.target.closest(')
write("extension/popup.js", p)

h = read("extension/popup.html")
h = rep(h, "@media (prefers-reduced-motion:reduce){",
        ".lk{position:absolute;left:0;right:0;bottom:0;z-index:3;display:flex;justify-content:center;gap:4px;padding:5px 2px;opacity:0;transition:opacity .15s}\n"
        ".card:hover .lk,.lk:focus-within{opacity:1}\n"
        ".lk a{padding:2px 6px;border-radius:99px;background:var(--ink);color:var(--sun);font:700 8.5px var(--disp);text-decoration:none;cursor:pointer}\n"
        ".lk a:hover,.slot .ext:hover{background:var(--blue);color:#fff}\n"
        ".slot .ext{position:absolute;top:-5px;right:-5px;z-index:3;display:grid;place-items:center;width:18px;height:18px;border-radius:50%;background:var(--ink);color:var(--sun);font:700 11px system-ui;text-decoration:none;opacity:0}\n"
        ".slot:hover .ext,.slot .ext:focus{opacity:1}\n"
        "@media (prefers-reduced-motion:reduce){")
write("extension/popup.html", h)

r = read("README.md")
r = rep(r, "- **Ad preview ticket.**",
        "- **Open items on the web.** Hover an item card to open it on Rolimons or Roblox; hover a slot in your ad and click the arrow.\n- **Ad preview ticket.**")
write("README.md", r)

m = json.loads(read("extension/manifest.json"))
m["version"] = "4.5.0"
write("extension/manifest.json", json.dumps(m, ensure_ascii=False, indent=2) + "\n")
print("patch applied")
