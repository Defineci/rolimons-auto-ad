// Self-update helper (shared by the service worker and update.js).
// Chrome does not update unpacked extensions, so this downloads the latest release files from GitHub,
// writes them into the extension folder the user selected once (File System Access API) and reloads.
const IDB_NAME = "rolimons-auto-ad";

function idb() {
  return new Promise((res, rej) => {
    const r = indexedDB.open(IDB_NAME, 1);
    r.onupgradeneeded = () => r.result.createObjectStore("kv");
    r.onsuccess = () => res(r.result);
    r.onerror = () => rej(r.error);
  });
}

async function idbGet(key) {
  const db = await idb();
  return new Promise((res, rej) => {
    const q = db.transaction("kv").objectStore("kv").get(key);
    q.onsuccess = () => res(q.result);
    q.onerror = () => rej(q.error);
  });
}

async function idbSet(key, value) {
  const db = await idb();
  return new Promise((res, rej) => {
    const t = db.transaction("kv", "readwrite");
    t.objectStore("kv").put(value, key);
    t.oncomplete = () => res();
    t.onerror = () => rej(t.error);
  });
}

// Lets the user pick this extension's own folder. Must run from a click on a normal tab (not the popup).
async function pickExtensionFolder() {
  const dir = await showDirectoryPicker({ id: "rolimons-auto-ad", mode: "readwrite" });
  let manifest;
  try {
    manifest = JSON.parse(await (await (await dir.getFileHandle("manifest.json")).getFile()).text());
  } catch (e) {
    throw new Error("wrong-folder");
  }
  if (manifest.name !== chrome.runtime.getManifest().name) throw new Error("wrong-folder");
  await idbSet("dir", dir);
}

// "none" (no folder chosen), "prompt" / "denied" (no permission right now) or "granted".
async function folderState(ask) {
  const dir = await idbGet("dir");
  if (!dir) return "none";
  let state = await dir.queryPermission({ mode: "readwrite" });
  if (state !== "granted" && ask) state = await dir.requestPermission({ mode: "readwrite" });
  return state;
}

// Downloads every file of the release `tag`, writes them into the chosen folder and reloads the extension.
async function installUpdate(tag, ask) {
  const state = await folderState(ask);
  if (state !== "granted") throw new Error(state === "none" ? "no-folder" : "no-permission");
  const root = await idbGet("dir");

  const tree = await (await fetch(`https://api.github.com/repos/${GITHUB_REPO}/git/trees/${encodeURIComponent(tag)}?recursive=1`)).json();
  const files = (tree.tree || []).filter((x) => x.type === "blob" && x.path.startsWith("extension/"));
  if (!files.length) throw new Error("download");

  // Download everything first so a network error cannot leave a half-updated folder.
  const data = [];
  for (const f of files) {
    const url = `https://raw.githubusercontent.com/${GITHUB_REPO}/${encodeURIComponent(tag)}/${f.path.split("/").map(encodeURIComponent).join("/")}`;
    const r = await fetch(url, { cache: "no-store" });
    if (!r.ok) throw new Error("download");
    data.push([f.path.slice("extension/".length), await r.arrayBuffer()]);
  }
  const entry = data.find(([path]) => path === "manifest.json");
  const next = entry && JSON.parse(new TextDecoder().decode(entry[1]));
  if (!next || next.name !== chrome.runtime.getManifest().name) throw new Error("download");

  data.sort((a, b) => (a[0] === "manifest.json") - (b[0] === "manifest.json")); // manifest last
  for (const [path, buffer] of data) {
    const parts = path.split("/");
    let dir = root;
    for (const part of parts.slice(0, -1)) dir = await dir.getDirectoryHandle(part, { create: true });
    const writer = await (await dir.getFileHandle(parts[parts.length - 1], { create: true })).createWritable();
    await writer.write(buffer);
    await writer.close();
  }
  chrome.runtime.reload();
}
