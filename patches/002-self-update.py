"""In-extension updater: wiring, translations and docs. Run from the repo root."""
import json
import re


def rep(s, old, new):
    assert old in s, "not found: " + old[:80]
    return s.replace(old, new, 1)


def read(path):
    return open(path, encoding="utf-8").read()


def write(path, text):
    open(path, "w", encoding="utf-8").write(text)


# ---------------- background.js ----------------
b = read("extension/background.js")
b = rep(b, 'importScripts("config.js", "i18n.js");', 'importScripts("config.js", "i18n.js", "updater.js");')
b = rep(b, "update: { show: true, notify: true },", "update: { show: true, notify: true, auto: false },")
b = rep(b, """    if (!latest || !newer(latest, cur)) return { k: "u.ok", p: { v: cur } };
    const { updSeen } = await get("updSeen");""", """    if (!latest || !newer(latest, cur)) {
      await chrome.storage.local.remove("updAvail");
      return { k: "u.ok", p: { v: cur } };
    }
    await set({ updAvail: { v: latest, tag: j.tag_name } });
    const { updSeen } = await get("updSeen");""")
b = rep(b, 'url: j.html_url, glyph: "↑" });\n    }\n    return { k: "u.new"',
        'url: chrome.runtime.getURL("update.html?tag=" + encodeURIComponent(j.tag_name)), glyph: "↑" });\n    }\n'
        '    if ((await getSettings()).update.auto) {\n'
        '      try { await installUpdate(j.tag_name, false); } catch (e) { /* needs a click: the announcement opens the update page */ }\n'
        '    }\n'
        '    return { k: "u.new"')
b = rep(b, "chrome.runtime.onInstalled.addListener(() => { applyAlarm(); ensureWatchers(); });",
        """chrome.runtime.onInstalled.addListener(async () => {
  // after an update the old "update available" announcements are obsolete
  const { news = [] } = await get("news");
  await set({ news: news.filter((n) => n.type !== "update") });
  await chrome.storage.local.remove(["updAvail", "updSeen"]);
  applyAlarm();
  ensureWatchers();
});""")
write("extension/background.js", b)

# ---------------- popup ----------------
p = read("extension/popup.js")
p = rep(p, "update: { show: true, notify: true },", "update: { show: true, notify: true, auto: false },")
p = rep(p, '$("#chk").onclick = () => {', '$("#updPage").onclick = () => chrome.tabs.create({ url: chrome.runtime.getURL("update.html") });\n$("#chk").onclick = () => {')
write("extension/popup.js", p)

h = read("extension/popup.html")
h = rep(h, '<button id="chk" class="btn alt" data-i18n="chk"></button></div>',
        '<button id="chk" class="btn alt" data-i18n="chk"></button><button id="updPage" class="btn alt" data-i18n="up.open"></button></div>')
write("extension/popup.html", h)

# ---------------- i18n.js ----------------
KEYS = ["open", "title", "cur", "new", "none", "intro", "folder", "folderNo", "folderOk", "pick", "go", "auto", "cancel", "wrong", "working", "done", "noperm", "fail"]
TEXT = [
    # en
    ["Update settings", "Update Rolimons Auto Ad", "Installed version: v{v}", "New version available: v{v}", "You are up to date.",
     "Pick this extension's folder once. After that the extension downloads new versions from GitHub and installs them itself.",
     "Extension folder", "No folder selected yet. Select the folder that contains manifest.json.", "Folder connected.",
     "Choose the extension folder", "Update now", "Install updates automatically when possible", "No folder was selected.",
     "That is not this extension's folder. Select the folder that contains manifest.json.", "Downloading and installing the update...",
     "Updated. Reloading the extension...", "Permission was not granted. Press Update now again and allow editing.",
     "Something went wrong. Try again, or download the release from GitHub.", "You are on v{cur}. Tap to update."],
    # tr
    ["Güncelleme ayarları", "Rolimons Auto Ad'i güncelle", "Kurulu sürüm: v{v}", "Yeni sürüm var: v{v}", "Güncelsin.",
     "Eklentinin klasörünü bir kere seç. Sonra eklenti yeni sürümleri GitHub'dan kendisi indirip kurar.",
     "Eklenti klasörü", "Henüz klasör seçilmedi. manifest.json dosyasının bulunduğu klasörü seç.", "Klasör bağlandı.",
     "Eklenti klasörünü seç", "Şimdi güncelle", "Mümkün olunca güncellemeleri kendiliğinden kur", "Klasör seçilmedi.",
     "Bu eklentinin klasörü değil. manifest.json dosyasının bulunduğu klasörü seç.", "Güncelleme indiriliyor ve kuruluyor...",
     "Güncellendi. Eklenti yeniden yükleniyor...", "İzin verilmedi. Şimdi güncelle'ye tekrar bas ve düzenleme iznini ver.",
     "Bir şey ters gitti. Tekrar dene ya da sürümü GitHub'dan indir.", "Şu an v{cur} kullanıyorsun. Güncellemek için tıkla."],
    # es
    ["Ajustes de actualización", "Actualizar Rolimons Auto Ad", "Versión instalada: v{v}", "Hay una versión nueva: v{v}", "Estás al día.",
     "Elige una vez la carpeta de la extensión. Después la extensión descarga e instala sola las versiones nuevas desde GitHub.",
     "Carpeta de la extensión", "Aún no hay carpeta. Elige la carpeta que contiene manifest.json.", "Carpeta conectada.",
     "Elegir la carpeta", "Actualizar ahora", "Instalar actualizaciones automáticamente cuando sea posible", "No se eligió ninguna carpeta.",
     "Esa no es la carpeta de esta extensión. Elige la que contiene manifest.json.", "Descargando e instalando...",
     "Actualizado. Recargando la extensión...", "No se dio permiso. Pulsa Actualizar ahora y permite editar.",
     "Algo salió mal. Inténtalo de nuevo o descarga la versión desde GitHub.", "Usas la v{cur}. Toca para actualizar."],
    # pt
    ["Configurar atualização", "Atualizar o Rolimons Auto Ad", "Versão instalada: v{v}", "Nova versão disponível: v{v}", "Você está atualizado.",
     "Escolha a pasta da extensão uma vez. Depois a extensão baixa e instala sozinha as novas versões do GitHub.",
     "Pasta da extensão", "Nenhuma pasta ainda. Escolha a pasta que contém o manifest.json.", "Pasta conectada.",
     "Escolher a pasta", "Atualizar agora", "Instalar atualizações automaticamente quando possível", "Nenhuma pasta escolhida.",
     "Essa não é a pasta desta extensão. Escolha a que contém o manifest.json.", "Baixando e instalando...",
     "Atualizado. Recarregando a extensão...", "Permissão negada. Clique em Atualizar agora e permita editar.",
     "Algo deu errado. Tente de novo ou baixe a versão no GitHub.", "Você usa a v{cur}. Toque para atualizar."],
    # de
    ["Update-Einstellungen", "Rolimons Auto Ad aktualisieren", "Installierte Version: v{v}", "Neue Version verfügbar: v{v}", "Du bist auf dem neuesten Stand.",
     "Wähle den Ordner der Erweiterung einmal aus. Danach lädt und installiert sie neue Versionen selbst von GitHub.",
     "Ordner der Erweiterung", "Noch kein Ordner gewählt. Wähle den Ordner mit der manifest.json.", "Ordner verbunden.",
     "Ordner auswählen", "Jetzt aktualisieren", "Updates möglichst automatisch installieren", "Kein Ordner ausgewählt.",
     "Das ist nicht der Ordner dieser Erweiterung. Wähle den mit der manifest.json.", "Update wird geladen und installiert...",
     "Aktualisiert. Die Erweiterung wird neu geladen...", "Keine Berechtigung. Drücke erneut Jetzt aktualisieren und erlaube das Bearbeiten.",
     "Etwas ist schiefgelaufen. Versuche es erneut oder lade die Version von GitHub.", "Du nutzt v{cur}. Tippen zum Aktualisieren."],
    # fr
    ["Réglages de mise à jour", "Mettre à jour Rolimons Auto Ad", "Version installée : v{v}", "Nouvelle version disponible : v{v}", "Tu es à jour.",
     "Choisis une fois le dossier de l'extension. Ensuite elle télécharge et installe elle-même les nouvelles versions depuis GitHub.",
     "Dossier de l'extension", "Aucun dossier choisi. Choisis le dossier qui contient manifest.json.", "Dossier connecté.",
     "Choisir le dossier", "Mettre à jour", "Installer les mises à jour automatiquement si possible", "Aucun dossier choisi.",
     "Ce n'est pas le dossier de cette extension. Choisis celui qui contient manifest.json.", "Téléchargement et installation...",
     "Mise à jour faite. Rechargement de l'extension...", "Autorisation refusée. Appuie de nouveau sur Mettre à jour et autorise la modification.",
     "Un problème est survenu. Réessaie ou télécharge la version sur GitHub.", "Tu utilises la v{cur}. Touche pour mettre à jour."],
    # id
    ["Pengaturan pembaruan", "Perbarui Rolimons Auto Ad", "Versi terpasang: v{v}", "Versi baru tersedia: v{v}", "Kamu sudah yang terbaru.",
     "Pilih folder ekstensi ini sekali saja. Setelah itu ekstensi mengunduh dan memasang versi baru dari GitHub sendiri.",
     "Folder ekstensi", "Belum ada folder. Pilih folder yang berisi manifest.json.", "Folder terhubung.",
     "Pilih folder ekstensi", "Perbarui sekarang", "Pasang pembaruan otomatis jika memungkinkan", "Tidak ada folder yang dipilih.",
     "Itu bukan folder ekstensi ini. Pilih folder yang berisi manifest.json.", "Mengunduh dan memasang...",
     "Diperbarui. Memuat ulang ekstensi...", "Izin tidak diberikan. Tekan Perbarui sekarang lagi dan izinkan pengeditan.",
     "Ada yang salah. Coba lagi atau unduh rilis dari GitHub.", "Kamu memakai v{cur}. Ketuk untuk memperbarui."],
]
lines = read("extension/i18n.js").split("\n")
out, n = [], 0
for line in lines:
    out.append(line)
    if line.lstrip().startswith("tipAddOffer:"):
        out.append("    " + ", ".join('"up.%s": %s' % (k, json.dumps(v, ensure_ascii=False)) for k, v in zip(KEYS, TEXT[n])) + ",")
        n += 1
assert n == 7, "expected 7 languages, found %d" % n
src = "\n".join(out)
upd = iter(t[-1] for t in TEXT)
src, count = re.subn(r'"a\.upd\.x": "[^"]*"', lambda m: '"a.upd.x": ' + json.dumps(next(upd), ensure_ascii=False), src)
assert count == 7, "a.upd.x count %d" % count
write("extension/i18n.js", src)

# ---------------- manifest ----------------
m = json.loads(read("extension/manifest.json"))
m["version"] = "4.4.0"
m["host_permissions"].append("https://raw.githubusercontent.com/*")
write("extension/manifest.json", json.dumps(m, ensure_ascii=False, indent=2) + "\n")

# ---------------- README ----------------
r = read("README.md")
start, end = r.index("## Updating"), r.index("## Permissions and privacy")
UPDATING = """## Updating

The extension checks the [latest release](../../releases/latest) every few hours and announces new versions (**App updates**). You can also press **Check for updates** in the settings.

### In-extension updates (recommended)

Chrome does not update unpacked extensions by itself, so the extension has its own updater. Set it up once:

1. Open **Settings > Update settings** (or click an *App updates* announcement).
2. Press **Choose the extension folder** and select the folder you loaded in `chrome://extensions` (the one that contains `manifest.json`). Allow Chrome to edit files there.
3. From then on press **Update now** when a version is announced. The extension downloads the new files from GitHub, writes them into your folder and reloads itself.
4. Optional: tick **Install updates automatically when possible**. If Chrome has kept the folder permission, updates install on their own; otherwise the announcement leads to the update page, where one click finishes the job.

### Manual update

Download the new release zip and extract it over your folder (or run `git pull` if you cloned), then press the reload button on the extension's card. Settings and selections are kept either way.

"""
r = r[:start] + UPDATING + r[end:]
r = rep(r, "| `api.github.com` | Checking for new releases of this extension. |",
        "| `api.github.com` | Checking for new releases of this extension. |\n"
        "| `raw.githubusercontent.com` | Downloading new versions for the in-extension updater. |\n"
        "| Folder access (asked only if you set up updates) | Writing the new version into the extension's own folder. |")
r = rep(r, "  popup.html / .js    the popup UI\n", "  popup.html / .js    the popup UI\n  update.html / .js   one-time setup page for in-extension updates\n  updater.js          downloads a release and writes it into the extension folder\n")
write("README.md", r)
print("patch applied")
