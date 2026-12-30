"""Smaller logo buttons on the item cards. Run from the repo root."""
import json


def rep(path, old, new):
    text = open(path, encoding="utf-8").read()
    assert old in text, "not found: " + old[:80]
    open(path, "w", encoding="utf-8").write(text.replace(old, new, 1))


rep("extension/popup.html", "width:26px;height:26px;border-radius:50%;background:#fff", "width:18px;height:18px;border-radius:50%;background:#fff")
rep("extension/popup.html", ".lk a img{width:16px;height:16px;", ".lk a img{width:11px;height:11px;")
rep("extension/popup.html", "gap:8px;padding:6px 2px;opacity:0", "gap:5px;padding:4px 2px;opacity:0")

m = json.load(open("extension/manifest.json", encoding="utf-8"))
m["version"] = "5.1.2"
with open("extension/manifest.json", "w", encoding="utf-8") as f:
    f.write(json.dumps(m, ensure_ascii=False, indent=2) + "\n")
print("patch applied")
