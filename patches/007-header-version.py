"""Show the version number next to the title (small visible change to test auto-updates). Run from the repo root."""
import json


def rep(path, old, new):
    text = open(path, encoding="utf-8").read()
    assert old in text, "not found: " + old[:80]
    open(path, "w", encoding="utf-8").write(text.replace(old, new, 1))


rep("extension/popup.html", '<span data-i18n="appSub"></span></h1>', '<span data-i18n="appSub"></span><small id="hv"></small></h1>')
rep("extension/popup.html", "letter-spacing:-.02em}", "letter-spacing:-.02em}\nh1 small{margin-left:6px;font:600 10px system-ui;letter-spacing:0;opacity:.75}")
rep("extension/popup.js", '  $("#ver").textContent = tx("ver", { v: chrome.runtime.getManifest().version });',
    '  $("#ver").textContent = tx("ver", { v: chrome.runtime.getManifest().version });\n  $("#hv").textContent = "v" + chrome.runtime.getManifest().version;')

m = json.load(open("extension/manifest.json", encoding="utf-8"))
m["version"] = "5.0.2"
with open("extension/manifest.json", "w", encoding="utf-8") as f:
    f.write(json.dumps(m, ensure_ascii=False, indent=2) + "\n")
print("patch applied")
