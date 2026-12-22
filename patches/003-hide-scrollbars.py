"""Hide the scrollbars of the popup's scrollable panels (wheel scrolling still works). Run from the repo root."""
import json

path = "extension/popup.html"
html = open(path, encoding="utf-8").read()
anchor = "[hidden]{display:none!important}"
assert anchor in html
html = html.replace(anchor, anchor + "\n*{scrollbar-width:none}\n::-webkit-scrollbar{display:none}", 1)
open(path, "w", encoding="utf-8").write(html)

manifest = json.load(open("extension/manifest.json", encoding="utf-8"))
manifest["version"] = "4.4.1"
with open("extension/manifest.json", "w", encoding="utf-8") as f:
    f.write(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
print("patch applied")
