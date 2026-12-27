"""Updates are applied by the computer (git pull); the extension only reloads itself. Run from the repo root."""
import json
import os


def rep(s, old, new):
    assert old in s, "not found: " + old[:80]
    return s.replace(old, new, 1)


def read(path):
    return open(path, encoding="utf-8").read()


def write(path, text):
    open(path, "w", encoding="utf-8").write(text)


b = read("extension/background.js")
b = rep(b, 'importScripts("config.js", "i18n.js", "updater.js");', 'importScripts("config.js", "i18n.js");')
b = rep(b, '    if ((await getSettings()).update.auto) {\n'
           '      try { await installUpdate(j.tag_name, false); } catch (e) { /* needs a click: the announcement opens the update page */ }\n'
           '    }\n', "")
b = rep(b, 'url: chrome.runtime.getURL("update.html?tag=" + encodeURIComponent(j.tag_name)), glyph:', 'url: j.html_url, glyph:')
b = rep(b, "async function ensureWatchers() {", """// The computer-side updater (git pull) replaces the files on disk. Reload once the new version has
// been there for two checks in a row, so a half-written update is never loaded.
async function checkDisk() {
  try {
    const m = await (await fetch(chrome.runtime.getURL("manifest.json"), { cache: "no-store" })).json();
    if (m.version === chrome.runtime.getManifest().version) return set({ diskVer: "" });
    const { diskVer } = await get("diskVer");
    if (diskVer === m.version) return chrome.runtime.reload();
    await set({ diskVer: m.version });
  } catch (e) { /* the file is being written; try again next minute */ }
}

async function ensureWatchers() {""")
b = rep(b, '["update", 360]]', '["update", 360], ["disk", 1]]')
b = rep(b, 'if (a.name === "update") checkUpdate();', 'if (a.name === "update") checkUpdate();\n  if (a.name === "disk") checkDisk();')
write("extension/background.js", b)

p = read("extension/popup.js")
p = rep(p, '$("#updPage").onclick = () => chrome.tabs.create({ url: chrome.runtime.getURL("update.html") });\n', "")
write("extension/popup.js", p)

h = read("extension/popup.html")
h = rep(h, '<button id="updPage" class="btn alt" data-i18n="up.open"></button>', "")
write("extension/popup.html", h)

for path in ("extension/updater.js", "extension/update.js", "extension/update.html"):
    os.remove(path)

m = json.loads(read("extension/manifest.json"))
m["version"] = "5.0.0"
m["host_permissions"].remove("https://raw.githubusercontent.com/*")
write("extension/manifest.json", json.dumps(m, ensure_ascii=False, indent=2) + "\n")

r = read("README.md")
start, end = r.index("## Updating"), r.index("## Permissions and privacy")
UPDATING = r"""## Updating

The extension checks the [latest release](../../releases/latest) every few hours and announces new versions.

### Automatic updates on Windows (recommended)

A Windows scheduled task keeps the files on your computer up to date with `git pull`. The extension notices the new files and reloads itself. The extension itself downloads no code.

1. Install [Git for Windows](https://git-scm.com/download/win).
2. Open Command Prompt and run: `git clone https://github.com/Defineci/rolimons-auto-ad.git "%USERPROFILE%\rolimons-auto-ad"`
3. In `chrome://extensions` load the `extension` folder inside it. If you installed the extension from a zip before, remove that copy, otherwise both post ads.
4. Double-click `windows\install-updater.cmd` once.

From then on new versions install by themselves (checked every 3 hours; a console window may flash briefly). To turn this off, run `schtasks /delete /tn RolimonsAutoAdUpdate /f`.

### Manual update

Download the new release zip, extract it over your folder and press the reload button on the extension's card. Settings are kept.

"""
r = r[:start] + UPDATING + r[end:]
r = rep(r, "\n| `raw.githubusercontent.com` | Downloading new versions for the in-extension updater. |"
           "\n| Folder access (asked only if you set up updates) | Writing the new version into the extension's own folder. |", "")
r = rep(r, "  update.html / .js   one-time setup page for in-extension updates\n  updater.js          downloads a release and writes it into the extension folder\n", "")
r = rep(r, " Updating later is just `git pull` followed by the reload button on the extension's card.", " For automatic updates see [Updating](#updating).")
write("README.md", r)
print("patch applied")
