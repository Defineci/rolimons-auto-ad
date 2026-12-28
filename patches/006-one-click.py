"""One-file Windows installer: announce finished updates and document the new setup. Run from the repo root."""
import json
import os
import re


def rep(s, old, new):
    assert old in s, "not found: " + old[:80]
    return s.replace(old, new, 1)


def read(path):
    return open(path, encoding="utf-8").read()


def write(path, text):
    open(path, "w", encoding="utf-8").write(text)


b = read("extension/background.js")
b = rep(b, "chrome.runtime.onInstalled.addListener(async () => {", "chrome.runtime.onInstalled.addListener(async (details) => {")
b = rep(b, """  applyAlarm();
  ensureWatchers();
});""", """  applyAlarm();
  ensureWatchers();
  const v = chrome.runtime.getManifest().version;
  if (details.reason === "update" && details.previousVersion !== v) {
    await announce("update", { tk: "a.done.t", tp: { v }, xk: "a.done.x", url: `https://github.com/${GITHUB_REPO}/releases/tag/v${v}`, glyph: "✓" });
  }
});""")
write("extension/background.js", b)

# (new "update available" text, "updated" title, "updated" text) for en, tr, es, pt, de, fr, id
TEXT = [
    ("Version v{cur} is installed. The new one installs by itself shortly.", "Updated to v{v}", "The new version is installed."),
    ("Şu an v{cur} kurulu. Yenisi birazdan kendiliğinden kurulacak.", "v{v} sürümüne güncellendi", "Yeni sürüm kuruldu."),
    ("Tienes la v{cur}. La nueva se instalará sola en breve.", "Actualizado a v{v}", "La nueva versión está instalada."),
    ("Você está na v{cur}. A nova será instalada sozinha em breve.", "Atualizado para v{v}", "A nova versão foi instalada."),
    ("Du hast v{cur}. Die neue Version installiert sich gleich selbst.", "Auf v{v} aktualisiert", "Die neue Version ist installiert."),
    ("Tu as la v{cur}. La nouvelle va s'installer toute seule sous peu.", "Mis à jour vers v{v}", "La nouvelle version est installée."),
    ("Kamu memakai v{cur}. Versi baru akan segera terpasang sendiri.", "Diperbarui ke v{v}", "Versi baru sudah terpasang."),
]
it = iter(TEXT)


def upd(_):
    available, title, text = next(it)
    j = lambda s: json.dumps(s, ensure_ascii=False)
    return '"a.upd.x": %s, "a.done.t": %s, "a.done.x": %s' % (j(available), j(title), j(text))


s, n = re.subn(r'"a\.upd\.x": "[^"]*"', upd, read("extension/i18n.js"))
assert n == 7, "languages: %d" % n
write("extension/i18n.js", s)

m = json.loads(read("extension/manifest.json"))
m["version"] = "5.0.1"
write("extension/manifest.json", json.dumps(m, ensure_ascii=False, indent=2) + "\n")

r = read("README.md")
INSTALL = r"""## Installation

### Windows (recommended, updates itself)

1. Download [**RolimonsAutoAd-Setup.cmd**](https://github.com/Defineci/rolimons-auto-ad/releases/latest/download/RolimonsAutoAd-Setup.cmd) and double-click it. Windows may warn that the publisher is unknown: choose **More info > Run anyway** (or **Run**). No admin rights are needed.
2. Open `chrome://extensions`, turn on **Developer mode**, click **Load unpacked** and paste the folder path the installer copied to your clipboard (`%USERPROFILE%\RolimonsAutoAd\extension`).

That's all. New versions are downloaded by a scheduled task and the extension reloads itself.

### Other systems (manual)

Download the [latest release zip](../../releases/latest), extract it and load that folder with **Load unpacked**. To update, extract the new zip over it and press reload.

"""
r = r[:r.index("## Installation")] + INSTALL + r[r.index("## Getting started"):]
UPDATING = r"""## Updating

With the Windows installer there is nothing to do: the scheduled task **RolimonsAutoAdUpdate** checks the latest release every 10 minutes using the `curl` and `tar` tools built into Windows, replaces the files without showing a window, and the extension reloads itself and announces the new version. The task starts the updater through Windows Script Host (VBScript), which Microsoft plans to turn off by default in Windows releases from 2027.

To uninstall, remove the extension in `chrome://extensions`, run `schtasks /delete /tn RolimonsAutoAdUpdate /f` and delete the `%USERPROFILE%\RolimonsAutoAd` folder.

"""
r = r[:r.index("## Updating")] + UPDATING + r[r.index("## Permissions and privacy"):]
write("README.md", r)

if os.path.exists("windows/install-updater.cmd"):
    os.remove("windows/install-updater.cmd")
print("patch applied")
