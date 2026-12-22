// Update page: connect the extension folder once, then install new releases from here.
const $ = (s) => document.querySelector(s);
let tag = "";

const log = (key, isError) => {
  $("#log").textContent = tx(key);
  $("#log").className = isError ? "err" : "";
};

async function refresh() {
  const { updAvail, settings = {} } = await chrome.storage.local.get(["updAvail", "settings"]);
  tag = new URLSearchParams(location.search).get("tag") || (updAvail && updAvail.tag) || "";
  const latest = updAvail ? updAvail.v : "";
  $("#newV").textContent = latest ? tx("up.new", { v: latest }) : tx("up.none");
  const state = await folderState(false);
  $("#folderSt").textContent = tx(state === "none" ? "up.folderNo" : "up.folderOk");
  $("#go").hidden = !(latest && state !== "none");
  $("#auto").checked = !!(settings.update && settings.update.auto);
}

$("#pick").onclick = async () => {
  try {
    await pickExtensionFolder();
    log("up.folderOk");
  } catch (e) {
    log(e.name === "AbortError" ? "up.cancel" : e.message === "wrong-folder" ? "up.wrong" : "up.fail", true);
  }
  refresh();
};

$("#go").onclick = async () => {
  log("up.working");
  try {
    await installUpdate(tag, true);
    log("up.done");
  } catch (e) {
    log(e.message === "no-permission" ? "up.noperm" : e.message === "no-folder" ? "up.folderNo" : "up.fail", true);
  }
};

$("#auto").onchange = async () => {
  const { settings = {} } = await chrome.storage.local.get("settings");
  settings.update = { show: true, notify: true, ...(settings.update || {}), auto: $("#auto").checked };
  await chrome.storage.local.set({ settings });
};

(async () => {
  await initLang();
  document.documentElement.lang = LANG;
  document.querySelectorAll("[data-i18n]").forEach((e) => (e.textContent = tx(e.dataset.i18n)));
  $("#ver").textContent = tx("up.cur", { v: chrome.runtime.getManifest().version });
  await refresh();
  chrome.runtime.sendMessage({ type: "checkUpdate" }, () => { void chrome.runtime.lastError; refresh(); });
})();
