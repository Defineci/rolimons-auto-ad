"""Item card links show only the site logos (from the browser's favicon cache). Run from the repo root."""
import json
import re


def read(path):
    return open(path, encoding="utf-8").read()


def write(path, text):
    open(path, "w", encoding="utf-8").write(text)


def rep(path, old, new):
    text = read(path)
    assert old in text, "not found: " + old[:80]
    write(path, text.replace(old, new, 1))


LINKS = '''// site logos come from the browser's own favicon cache (MV3 "favicon" permission)
const logo = (page) => chrome.runtime.getURL("/_favicon/?pageUrl=" + encodeURIComponent(page) + "&size=32");
const links = (id) => `<span class="lk"><a href="https://www.rolimons.com/item/${id}" target="_blank" rel="noreferrer" title="Rolimons"><img src="${logo("https://www.rolimons.com/")}" alt="Rolimons"></a><a href="https://www.roblox.com/catalog/${id}" target="_blank" rel="noreferrer" title="Roblox"><img src="${logo("https://www.roblox.com/home")}" alt="Roblox"></a></span>`;'''
src, n = re.subn(r"^const links = .*$", lambda _: LINKS, read("extension/popup.js"), count=1, flags=re.M)
assert n == 1, "links line not found"
write("extension/popup.js", src)

rep("extension/popup.html",
    ".lk a{padding:2px 6px;border-radius:99px;background:var(--ink);color:var(--sun);font:700 8.5px var(--disp);text-decoration:none;cursor:pointer}",
    ".lk a{display:grid;place-items:center;width:26px;height:26px;border-radius:50%;background:#fff;box-shadow:0 2px 6px rgba(13,17,54,.35);cursor:pointer;transition:transform .12s}\n"
    ".lk a img{width:16px;height:16px;aspect-ratio:auto;filter:none}")
rep("extension/popup.html", ".lk a:hover,.slot .ext:hover{background:var(--blue);color:#fff}",
    ".lk a:hover{transform:scale(1.15)}\n.slot .ext:hover{background:var(--blue);color:#fff}")
rep("extension/popup.html", "gap:4px;padding:5px 2px;opacity:0", "gap:8px;padding:6px 2px;opacity:0")

m = json.loads(read("extension/manifest.json"))
if "favicon" not in m["permissions"]:
    m["permissions"].append("favicon")
m["version"] = "5.1.1"
write("extension/manifest.json", json.dumps(m, ensure_ascii=False, indent=2) + "\n")

rep("README.md", "| `notifications` | Optional desktop notifications. |",
    "| `notifications` | Optional desktop notifications. |\n| `favicon` | Showing the Rolimons and Roblox logos on the item card links. |")
print("patch applied")
