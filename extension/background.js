importScripts("config.js", "i18n.js");

const AD_URL = "https://api.rolimons.com/tradeads/v1/createad";
const DEAL_URL = "https://api.rolimons.com/market/v1/dealactivity";
const CATALOG_URL = "https://catalog.roblox.com/v1/search/items/details?Category=11&CreatorType=1&CreatorTargetId=1&SortType=3&SortAggregation=5&Limit=30";
const ITEM_URLS = [
  "https://api.rolimons.com/items/v2/itemdetails",
  "https://api.rolimons.com/items/v1/itemdetails",
  "https://www.rolimons.com/itemapi/itemdetails",
];
const ALARM = "post-ad";
const SET_DEF = {
  accessories: { show: true, notify: true },
  newItems: { show: true, notify: true },
  deals: { show: true, notify: true, pct: 10, minRap: 100 },
  adIssue: { show: true, notify: true },
  update: { show: true, notify: true, auto: false },
};
const get = (k) => chrome.storage.local.get(k);
const set = (o) => chrome.storage.local.set(o);
const fmt = (n) => Number(n).toLocaleString("en-US");

async function getSettings() {
  const { settings = {} } = await get("settings");
  return Object.fromEntries(Object.keys(SET_DEF).map((k) => [k, { ...SET_DEF[k], ...(settings[k] || {}) }]));
}

async function loadItems() {
  const { itemsV2: c } = await get("itemsV2");
  if (c && Date.now() - c.t < 600000) return c.data;
  for (const u of ITEM_URLS) {
    try {
      const j = await (await fetch(u)).json();
      if (!j.items) continue;
      const out = {};
      for (const [id, v] of Object.entries(j.items)) {
        const val = v.length >= 11 ? (v[3] === -1 ? -1 : v[4]) : v[3];
        out[id] = [v[0], v[2], val, v[7] === 1 ? 1 : 0, v[9] === 1 ? 1 : 0, v[1] || ""];
      }
      await set({ itemsV2: { t: Date.now(), data: out } });
      return out;
    } catch (e) { /* sıradaki adres */ }
  }
  return c ? c.data : {};
}

// ---------- announcements ----------
// Announcements store translation keys (tk/xk + params), so the popup can show them in the current language.
async function refreshIcon() {
  const { news = [] } = await get("news");
  const n = news.filter((x) => !x.read).length;
  const base = n ? "alert" : "icon";
  await chrome.action.setIcon({ path: { 16: `icons/${base}16.png`, 48: `icons/${base}48.png`, 128: `icons/${base}128.png` } });
  await chrome.action.setBadgeText({ text: n ? String(n) : "" });
  await chrome.action.setBadgeBackgroundColor({ color: "#ff5d73" });
}

async function announce(type, a) {
  const s = (await getSettings())[type];
  if (!s.show) return;
  const { news = [] } = await get("news");
  const id = `${Date.now()}-${Math.random().toString(36).slice(2, 7)}`;
  news.unshift({ id, type, ts: Date.now(), read: false, ...a });
  await set({ news: news.slice(0, 60) });
  await refreshIcon();
  if (s.notify) {
    await initLang();
    chrome.notifications.create(id, {
      type: "basic", iconUrl: "icons/alert128.png", priority: 2,
      title: tx(a.tk, a.tp), message: tx(a.xk, a.xp),
    });
  }
}

chrome.notifications.onClicked.addListener(async (id) => {
  const { news = [] } = await get("news");
  const n = news.find((x) => x.id === id);
  if (n && n.url) chrome.tabs.create({ url: n.url });
  chrome.notifications.clear(id);
});

async function checkDeals() {
  try {
    const r = await fetch(DEAL_URL);
    if (!r.ok) return;
    const j = await r.json();
    if (!j.success) return;
    const acts = j.activities.map((a) => [Number(a[0]), Number(a[1]), String(a[2]), Number(a[3])]).sort((x, y) => x[0] - y[0]);
    const last = acts.length ? acts[acts.length - 1][0] : 0;
    const { dealTs } = await get("dealTs");
    await set({ dealTs: Math.max(dealTs || 0, last) });
    if (dealTs === undefined) return; // first run: only record the starting point
    const s = (await getSettings()).deals;
    const items = await loadItems();
    const rap = {}, found = [];
    for (const [ts, kind, id, val] of acts) {
      if (kind === 1) { rap[id] = val; continue; }
      if (ts <= dealTs) continue;
      const base = rap[id] || (items[id] && items[id][1]) || 0;
      if (base >= s.minRap && val <= base * (1 - s.pct / 100)) found.push({ id, val, base, off: Math.round((1 - val / base) * 100) });
    }
    found.sort((a, b) => b.off - a.off);
    for (const f of found.slice(0, 5)) {
      await announce("deals", {
        tk: "a.deal.t", tp: { name: items[f.id] ? items[f.id][0] : "Item " + f.id, off: f.off },
        xk: "a.deal.x", xp: { price: fmt(f.val), rap: fmt(f.base) },
        asset: Number(f.id), url: `https://www.rolimons.com/item/${f.id}`,
      });
    }
  } catch (e) { /* will retry on the next check */ }
}

async function checkNewItems() {
  try {
    const items = await loadItems();
    const ids = Object.keys(items);
    if (ids.length < 100) return;
    const { known } = await get("known");
    await set({ known: ids });
    if (!known) return; // first run: treat the existing items as known
    const old = new Set(known);
    for (const id of ids.filter((i) => !old.has(i)).slice(0, 5)) {
      const rap = items[id][1];
      await announce("newItems", {
        tk: "a.new.t", tp: { name: items[id][0] },
        xk: rap > 0 ? "a.new.x" : "a.new.x0", xp: { rap: fmt(rap) },
        asset: Number(id), url: `https://www.rolimons.com/item/${id}`,
      });
    }
  } catch (e) { /* will retry on the next check */ }
}

async function checkAccessories() {
  try {
    const r = await fetch(CATALOG_URL);
    if (!r.ok) return;
    const list = ((await r.json()).data || []).filter((x) => x && x.id);
    if (!list.length) return;
    const { catKnown } = await get("catKnown");
    const old = new Set(catKnown || []);
    await set({ catKnown: [...new Set([...list.map((x) => String(x.id)), ...(catKnown || [])])].slice(0, 300) });
    if (!catKnown) return; // first run: treat the existing items as known
    for (const x of list.filter((i) => !old.has(String(i.id))).slice(0, 5)) {
      const lim = x.itemRestrictions && x.itemRestrictions.length;
      await announce("accessories", {
        tk: lim ? "a.acc.tl" : "a.acc.t", tp: { name: x.name },
        xk: x.price != null ? "a.acc.x" : "a.acc.xo", xp: { price: fmt(x.price) },
        asset: Number(x.id), url: `https://www.roblox.com/catalog/${x.id}`,
      });
    }
  } catch (e) { /* will retry on the next check */ }
}

// ---------- app updates (GitHub Releases) ----------
const verParts = (v) => String(v).replace(/^v/i, "").split(".").map((n) => parseInt(n, 10) || 0);
function newer(a, b) {
  const x = verParts(a), y = verParts(b);
  for (let i = 0; i < Math.max(x.length, y.length); i++) {
    if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) > (y[i] || 0);
  }
  return false;
}

// Returns {k, p}: a translation key and params describing the result.
async function checkUpdate() {
  if (typeof GITHUB_REPO === "undefined" || !GITHUB_REPO) return { k: "u.norepo" };
  try {
    const r = await fetch(`https://api.github.com/repos/${GITHUB_REPO}/releases/latest`, { headers: { Accept: "application/vnd.github+json" } });
    if (r.status === 404) return { k: "u.norel" };
    if (!r.ok) return { k: "u.unreach" };
    const j = await r.json();
    const latest = String(j.tag_name || "").replace(/^v/i, "");
    const cur = chrome.runtime.getManifest().version;
    if (!latest || !newer(latest, cur)) {
      await chrome.storage.local.remove("updAvail");
      return { k: "u.ok", p: { v: cur } };
    }
    await set({ updAvail: { v: latest, tag: j.tag_name } });
    const { updSeen } = await get("updSeen");
    if (updSeen !== latest) {
      await set({ updSeen: latest });
      await announce("update", { tk: "a.upd.t", tp: { v: latest }, xk: "a.upd.x", xp: { cur }, url: j.html_url, glyph: "↑" });
    }
    return { k: "u.new", p: { v: latest } };
  } catch (e) { return { k: "u.fail" }; }
}

// ---------- posting the ad ----------
const setStatus = (k, ok = false, p) => set({ status: { k, p, ok, time: Date.now() } });

async function adFail(k, p) {
  await setStatus(k, false, p);
  const { adFailed } = await get("adFailed");
  if (!adFailed) {
    await set({ adFailed: true });
    await announce("adIssue", { tk: "a.ad.t", xk: k, xp: p });
  }
}

async function postAd() {
  const { cfg } = await get("cfg");
  if (!cfg || !cfg.playerId || !cfg.offer.length) return setStatus("s.pick");
  const cookie = await chrome.cookies.get({ url: "https://www.rolimons.com", name: "_RoliVerification" });
  if (!cookie) return adFail("s.noLogin");
  try {
    const r = await fetch(AD_URL, {
      method: "POST",
      credentials: "include",
      headers: { "Content-Type": "application/json;charset=utf-8" },
      body: JSON.stringify({
        player_id: cfg.playerId,
        offer_item_ids: cfg.offer.map(Number),
        request_item_ids: cfg.request.map(Number),
        request_tags: cfg.tags,
      }),
    });
    if (r.status === 201) { await set({ adFailed: false }); return setStatus("s.sent", true); }
    if (r.status === 400) return setStatus("s.e400");
    if (r.status === 422) return adFail("s.e422");
    if (r.status === 429) return adFail("s.e429");
    return adFail("s.other", { code: r.status });
  } catch (e) {
    return adFail("s.net");
  }
}

async function applyAlarm() {
  const { cfg } = await get("cfg");
  await chrome.alarms.clear(ALARM);
  if (cfg && cfg.enabled) chrome.alarms.create(ALARM, { periodInMinutes: Math.max(15, cfg.interval || 30) });
}

// The computer-side updater (git pull) replaces the files on disk. Reload once the new version has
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

async function ensureWatchers() {
  for (const [name, period] of [["deals", 1], ["newitems", 10], ["accessories", 10], ["update", 360], ["disk", 1]]) {
    if (!(await chrome.alarms.get(name))) chrome.alarms.create(name, { delayInMinutes: 0.2, periodInMinutes: period });
  }
  refreshIcon();
}

chrome.runtime.onInstalled.addListener(async (details) => {
  // after an update the old "update available" announcements are obsolete
  const { news = [] } = await get("news");
  await set({ news: news.filter((n) => n.type !== "update") });
  await chrome.storage.local.remove(["updAvail", "updSeen"]);
  applyAlarm();
  ensureWatchers();
  const v = chrome.runtime.getManifest().version;
  if (details.reason === "update" && details.previousVersion !== v) {
    await announce("update", { tk: "a.done.t", tp: { v }, xk: "a.done.x", url: `https://github.com/${GITHUB_REPO}/releases/tag/v${v}`, glyph: "✓" });
  }
});
chrome.runtime.onStartup.addListener(() => { applyAlarm(); ensureWatchers(); });
chrome.alarms.onAlarm.addListener((a) => {
  if (a.name === ALARM) postAd();
  if (a.name === "deals") checkDeals();
  if (a.name === "newitems") checkNewItems();
  if (a.name === "accessories") checkAccessories();
  if (a.name === "update") checkUpdate();
  if (a.name === "disk") checkDisk();
});
chrome.runtime.onMessage.addListener((m, _sender, send) => {
  if (m.type === "apply") applyAlarm();
  if (m.type === "now") postAd();
  if (m.type === "start") applyAlarm().then(postAd);
  if (m.type === "icon") refreshIcon();
  if (m.type === "checkUpdate") { checkUpdate().then(send); return true; }
});
ensureWatchers();
