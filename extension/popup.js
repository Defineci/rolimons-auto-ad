const $ = (s) => document.querySelector(s);
const TAGS = ["any", "demand", "rares", "rap", "wishlist", "robux", "upgrade", "downgrade", "adds", "projecteds"];
const TAG_IMG = (x) => `https://www.rolimons.com/images/tradetag${x}-420.png`;
const DEF = { enabled: false, interval: 30, playerId: 0, username: "", avatar: "", invAt: 0, inv: [], offer: [], request: [], tags: ["any"] };
const SET_DEF = {
  accessories: { show: true, notify: true },
  newItems: { show: true, notify: true },
  deals: { show: true, notify: true, pct: 10, minRap: 100 },
  adIssue: { show: true, notify: true },
  update: { show: true, notify: true, auto: false },
};
const ROWS = [["accessories", "r.acc"], ["newItems", "r.new"], ["deals", "r.deal"], ["adIssue", "r.ad"], ["update", "r.upd"]];
const ITEM_URLS = [
  "https://api.rolimons.com/items/v2/itemdetails",
  "https://api.rolimons.com/items/v1/itemdetails",
  "https://www.rolimons.com/itemapi/itemdetails",
];
let S = { ...DEF }, items = {}, thumbs = {}, tab = "inv", panel = "", news = [], fresh = new Set(), settings = {}, findLimit = 40, lastStatus = null;

const esc = (v) => String(v).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const fmt = (n) => Number(n).toLocaleString("en-US");
const kfmt = (n) => (n >= 10000 ? (n / 1000).toFixed(n >= 100000 ? 0 : 1).replace(".0", "") + "k" : fmt(n));
const nm = (id) => (items[id] ? items[id][0] : "Item " + id);
const price = (id) => {
  const it = items[id];
  if (!it) return { v: 0, raw: true };
  return it[2] > 0 ? { v: it[2], raw: false } : { v: Math.max(it[1], 0), raw: true };
};
const match = (id, q) => !q || nm(id).toLowerCase().includes(q) || (items[id] && items[id][5].toLowerCase().includes(q));
const mergeSet = (s = {}) => Object.fromEntries(Object.keys(SET_DEF).map((k) => [k, { ...SET_DEF[k], ...(s[k] || {}) }]));
const reqCount = () => S.request.length + S.tags.length;
// inventory entry = [itemId, copies, copiesOnHold]; fully held items cannot be offered
const heldAll = (e) => e[2] > 0 && e[2] >= e[1];
const ready = () => S.playerId && S.offer.length && reqCount();
const setMsg = (text) => { $("#status").textContent = text; $("#status").className = "muted"; };
const save = async () => { await chrome.storage.local.set({ cfg: S }); render(); };
const thumb = (id) => (thumbs[id] && thumbs[id] !== "x" ? `<img src="${esc(thumbs[id])}" alt="">` : '<div class="ph"></div>');
const setGrid = (el, html) => { const st = el.scrollTop; el.innerHTML = html; el.scrollTop = st; };
const ago = (ts) => {
  const m = Math.round((Date.now() - ts) / 60000);
  return m < 1 ? tx("agoNow") : m < 60 ? tx("agoMin", { n: m }) : m < 1440 ? tx("agoHour", { n: Math.floor(m / 60) }) : tx("agoDay", { n: Math.floor(m / 1440) });
};

// Applies the active language to everything marked with data-i18n / data-ph / data-tip / data-empty-k.
function applyI18n() {
  document.documentElement.lang = LANG;
  document.querySelectorAll("[data-i18n]").forEach((e) => (e.textContent = tx(e.dataset.i18n)));
  document.querySelectorAll("[data-ph]").forEach((e) => (e.placeholder = tx(e.dataset.ph)));
  document.querySelectorAll("[data-tip]").forEach((e) => (e.title = tx(e.dataset.tip)));
  document.querySelectorAll("[data-empty-k]").forEach((e) => e.setAttribute("data-empty", tx(e.dataset.emptyK)));
  $("#ver").textContent = tx("ver", { v: chrome.runtime.getManifest().version });
  $("#hv").textContent = "v" + chrome.runtime.getManifest().version;
}

// "open on Rolimons / Roblox" links shown when hovering an item card
// site logos come from the browser's own favicon cache (MV3 "favicon" permission)
const logo = (page) => chrome.runtime.getURL("/_favicon/?pageUrl=" + encodeURIComponent(page) + "&size=32");
const links = (id) => `<span class="lk"><a href="https://www.rolimons.com/item/${id}" target="_blank" rel="noreferrer" title="Rolimons"><img src="${logo("https://www.rolimons.com/")}" alt="Rolimons"></a><a href="https://www.roblox.com/catalog/${id}" target="_blank" rel="noreferrer" title="Roblox"><img src="${logo("https://www.roblox.com/home")}" alt="Roblox"></a></span>`;

function card(id, attr, sel, count, held = 0) {
  const it = items[id] || [], valued = it[2] > 0, full = held > 0 && held >= count;
  const holdTip = esc(tx("holdTip"));
  const bd = (it[3] ? '<i class="bd p" title="Projected">P</i>' : "") + (it[4] ? '<i class="bd r" title="Rare">R</i>' : "");
  return `<div class="card ${sel ? "sel" : ""} ${full ? "held" : ""}" ${full ? `title="${holdTip}"` : attr}>
    <div class="nm" title="${esc(nm(id))}">${esc(nm(id))}</div>
    <div class="art">${links(id)}${thumb(id)}${bd ? `<span class="bds">${bd}</span>` : ""}${valued ? '<i class="dia">◆</i>' : ""}${count > 1 ? `<span class="cnt">×${count}</span>` : ""}${sel ? '<span class="tick">✓</span>' : ""}${held ? `<span class="hold" title="${holdTip}">⏳ ${full ? tx("hold") : held}</span>` : ""}</div>
    <div class="vl"><span>RAP</span><b>${it[1] > 0 ? fmt(it[1]) : "-"}</b></div>
    <div class="vl"><span>Value</span><b class="${valued ? "hv" : ""}">${valued ? fmt(it[2]) : "-"}</b></div></div>`;
}

function slots(ids, kind, tags = []) {
  const f = ids.map((id) => `<div class="slot f" data-rm="${kind}" data-id="${id}" title="${esc(tx("tipRemove", { name: nm(id) }))}">${thumb(id)}<a class="ext" href="https://www.rolimons.com/item/${id}" target="_blank" rel="noreferrer" title="Rolimons">↗</a><span class="pr">${kfmt(price(id).v)}</span></div>`).join("");
  const g = tags.map((x) => `<div class="slot t" data-tagrm="${x}" title="${esc(tx("tipRemove", { name: x }))}"><img src="${TAG_IMG(x)}" alt="${x}"></div>`).join("");
  const go = kind === "offer" ? "inv" : "find", tip = esc(tx(kind === "offer" ? "tipAddOffer" : "tipAddReq"));
  return f + g + `<div class="slot e" data-goto="${go}" title="${tip}">+</div>`.repeat(Math.max(0, 4 - ids.length - tags.length));
}

async function ensureThumbs(ids) {
  const need = [...new Set(ids)].filter((id) => !(id in thumbs)).slice(0, 100);
  if (!need.length) return;
  need.forEach((id) => (thumbs[id] = ""));
  try {
    const u = `https://thumbnails.roblox.com/v1/assets?assetIds=${need.join(",")}&size=150x150&format=Png&isCircular=false`;
    const j = await (await fetch(u)).json();
    for (const d of j.data || []) if (d.state === "Completed" && d.imageUrl) thumbs[d.targetId] = d.imageUrl;
    need.forEach((id) => { if (thumbs[id] === "") thumbs[id] = "x"; });
    chrome.storage.local.set({ thumbs: Object.fromEntries(Object.entries(thumbs).filter(([, v]) => v && v !== "x")) });
    render();
  } catch (e) {
    need.forEach((id) => delete thumbs[id]);
  }
}

function renderNews() {
  const unread = news.filter((n) => !n.read).length;
  $("#bellN").textContent = unread;
  $("#bellN").hidden = !unread;
  $("#bell").classList.toggle("hot", unread > 0);
  $("#alert").hidden = !unread || panel === "news";
  $("#alert").textContent = tx("alertBar", { n: unread });
  if (panel !== "news") return;
  $("#newsList").innerHTML = news.length
    ? news.map((n) => `<div class="nw ${n.type} ${fresh.has(n.id) ? "unread" : ""}">
        ${n.asset ? thumb(n.asset) : `<div class="ph w">${esc(n.glyph || "!")}</div>`}
        <div class="nb"><b>${esc(n.tk ? tx(n.tk, n.tp) : n.title || "")}</b><span>${esc(n.xk ? tx(n.xk, n.xp) : n.text || "")}</span><small>${ago(n.ts)}</small></div>
        ${n.url ? `<a href="${esc(n.url)}" target="_blank" rel="noreferrer">${tx("open")}</a>` : ""}</div>`).join("")
    : `<p class="hint">${tx("noNews")}</p>`;
}

function renderSettings() {
  const langRow = `<div class="sr"><div><b>${tx("lang")}</b></div><select id="lang">${["auto", ...Object.keys(LANGS)]
    .map((k) => `<option value="${k}" ${k === PREF ? "selected" : ""}>${k === "auto" ? tx("langAuto") : LANGS[k]}</option>`).join("")}</select></div>`;
  $("#setList").innerHTML = langRow + ROWS.map(([k, p]) => {
    const s = settings[k];
    const num = k === "deals"
      ? `<div class="num"><span>${tx("discount")}</span><input type="number" min="1" max="90" data-num="deals.pct" value="${s.pct}"><span>%</span><span>${tx("minRap")}</span><input type="number" min="0" data-num="deals.minRap" value="${s.minRap}"></div>`
      : "";
    return `<div class="sr"><div><b>${tx(p + ".t")}</b><span>${tx(p + ".d")}</span></div>
      <label class="sw"><input type="checkbox" data-set="${k}.show" ${s.show ? "checked" : ""}><i></i>${tx("swShow")}</label>
      <label class="sw ${s.show ? "" : "off"}"><input type="checkbox" data-set="${k}.notify" ${s.notify && s.show ? "checked" : ""} ${s.show ? "" : "disabled"}><i></i>${tx("swNotify")}</label>${num}</div>`;
  }).join("");
}

function render() {
  const sum = (ids) => ids.reduce((a, id) => a + price(id).v, 0);
  $("#offer").innerHTML = slots(S.offer, "offer");
  $("#req").innerHTML = slots(S.request, "req", S.tags);
  $("#offerTotal").textContent = fmt(sum(S.offer));
  $("#reqTotal").textContent = fmt(sum(S.request));
  // whole inventory, every copy counted; items without a Value count with their RAP
  $("#worth").hidden = !S.inv.length;
  $("#wv").textContent = fmt(S.inv.reduce((a, [id, n]) => a + price(id).v * n, 0));
  $("#wr").textContent = fmt(S.inv.reduce((a, [id, n]) => a + Math.max(items[id] ? items[id][1] : 0, 0) * n, 0));
  $("#wc").textContent = fmt(S.inv.reduce((a, [, n]) => a + n, 0));
  document.querySelectorAll(".tab").forEach((b) => b.classList.toggle("on", b.dataset.tab === tab));
  $("#pane-inv").hidden = tab !== "inv";
  $("#pane-find").hidden = tab !== "find";
  $("#panel-news").hidden = panel !== "news";
  $("#panel-set").hidden = panel !== "set";
  const visible = [...S.offer, ...S.request, ...news.slice(0, 20).map((n) => n.asset).filter(Boolean)];

  if (tab === "inv") {
    const q = $("#invq").value.toLowerCase().trim();
    const inv = S.inv.filter(([id]) => match(id, q)).sort((a, b) => heldAll(a) - heldAll(b) || price(b[0]).v - price(a[0]).v).slice(0, 120);
    $("#invq").hidden = !S.inv.length;
    setGrid($("#inv"), inv.map(([id, n, h]) => card(id, `data-offer="${id}"`, S.offer.includes(id), n, h || 0)).join(""));
    visible.push(...inv.map(([id]) => id));
  }
  if (tab === "find") {
    $("#tagbar").innerHTML = TAGS.map((x) => `<button class="tg ${S.tags.includes(x) ? "on" : ""}" data-tag="${x}" title="${x}"><img src="${TAG_IMG(x)}" alt="${x}"></button>`).join("");
    const q = $("#itemq").value.toLowerCase().trim();
    const res = Object.keys(items).filter((id) => match(id, q)).sort((a, b) => price(b).v - price(a).v).slice(0, findLimit).map(Number);
    setGrid($("#res"), res.map((id) => card(id, `data-add="${id}"`, S.request.includes(id), 0)).join(""));
    visible.push(...res);
  }

  renderNews();
  if (document.activeElement !== $("#interval")) $("#interval").value = S.interval;
  $("#toggle").textContent = tx(S.enabled ? "stop" : "start");
  $("#toggle").className = "big" + (S.enabled ? " stop" : "");
  $("#avatar").hidden = !S.avatar;
  if (S.avatar) $("#avatar").src = S.avatar;
  updateHeader();
  ensureThumbs(visible);
}

let nextAt = 0, ticker;
async function updateHeader() {
  const a = await chrome.alarms.get("post-ad");
  nextAt = S.enabled && a ? a.scheduledTime : 0;
  tick();
  if (!ticker) ticker = setInterval(tick, 1000);
}
function tick() {
  const st = $("#state");
  st.className = "state" + (S.enabled ? " on" : "");
  if (!S.enabled) { st.textContent = tx("stopped"); return; }
  if (nextAt && Date.now() > nextAt + 1500) updateHeader();
  const s = Math.max(0, Math.round((nextAt - Date.now()) / 1000));
  const time = `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`;
  st.textContent = nextAt ? tx("nextAd", { time }) : tx("running");
}

function showStatus(s) {
  lastStatus = s;
  if (!s) return;
  const text = s.k ? tx(s.k, s.p) : s.text;
  $("#status").textContent = `${new Date(s.time).toLocaleTimeString(LANG)} - ${text}`;
  $("#status").className = s.ok ? "ok" : "muted";
}

async function loadItems(force) {
  const { itemsV2: c } = await chrome.storage.local.get("itemsV2");
  if (!force && c && Date.now() - c.t < 600000) { items = c.data; return; }
  for (const u of ITEM_URLS) {
    try {
      const j = await (await fetch(u)).json();
      if (!j.items) continue;
      const out = {};
      for (const [id, v] of Object.entries(j.items)) {
        const val = v.length >= 11 ? (v[3] === -1 ? -1 : v[4]) : v[3];
        out[id] = [v[0], v[2], val, v[7] === 1 ? 1 : 0, v[9] === 1 ? 1 : 0, v[1] || ""];
      }
      items = out;
      await chrome.storage.local.set({ itemsV2: { t: Date.now(), data: items } });
      return;
    } catch (e) { /* try the next address */ }
  }
  if (c) items = c.data;
}

async function avatarOf(id) {
  try {
    const a = await (await fetch(`https://thumbnails.roblox.com/v1/users/avatar-headshot?userIds=${id}&size=150x150&format=Png&isCircular=true`)).json();
    return a.data?.[0]?.imageUrl || "";
  } catch (e) { return ""; }
}

async function detectUser() {
  try {
    const r = await fetch("https://users.roblox.com/v1/users/authenticated", { credentials: "include" });
    if (r.ok) { const j = await r.json(); if (j.id) return { id: j.id, name: j.name }; }
  } catch (e) { /* try the next method */ }
  try {
    const html = await (await fetch("https://www.roblox.com/home", { credentials: "include" })).text();
    const m = html.match(/<meta[^>]*name="user-data"[^>]*>/);
    if (m) {
      const id = m[0].match(/data-userid="(\d+)"/), name = m[0].match(/data-name="([^"]+)"/);
      if (id && name) return { id: +id[1], name: name[1] };
    }
  } catch (e) { /* not detected */ }
  return null;
}

async function autoDetect() {
  setMsg(tx("m.detecting"));
  const u = await detectUser();
  if (!u) return setMsg(tx("m.detectFail"));
  $("#user").value = u.name;
  await loadInventory(u);
}

// Stores the inventory. "holds" lists copies (or items) that were traded recently and cannot be offered yet.
function applyInventory(inv) {
  const assets = inv.playerAssets || {}, hold = new Set((inv.holds || []).map(Number));
  S.inv = Object.entries(assets).map(([id, list]) => {
    let h = list.filter((u) => hold.has(Number(u))).length;
    if (!h && hold.has(Number(id))) h = list.length;
    return [Number(id), list.length, h];
  });
  S.invAt = Date.now();
  S.offer = S.offer.filter((id) => S.inv.some((e) => e[0] === id && !heldAll(e)));
}

// Silently refreshes the saved inventory (holds change over time).
async function refreshInventory() {
  if (Date.now() - (S.invAt || 0) < 300000) return;
  try {
    const inv = await (await fetch(`https://api.rolimons.com/players/v1/playerassets/${S.playerId}`)).json();
    if (!inv.success || inv.playerPrivacyEnabled || !Object.keys(inv.playerAssets || {}).length) return;
    applyInventory(inv);
    await save();
  } catch (e) { /* keep the saved inventory */ }
}

async function loadInventory(known) {
  const uname = $("#user").value.trim();
  if (!known && !uname) return setMsg(tx("m.typeName"));
  setMsg(tx("m.loading"));
  try {
    let u = known;
    if (!u) {
      const r = await fetch("https://users.roblox.com/v1/usernames/users", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ usernames: [uname], excludeBannedUsers: true }),
      });
      u = (await r.json()).data?.[0];
      if (!u) return setMsg(tx("m.nameNF"));
    }
    await loadItems(false);
    const inv = await (await fetch(`https://api.rolimons.com/players/v1/playerassets/${u.id}`)).json();
    if (inv.playerPrivacyEnabled) return setMsg(tx("m.invPriv"));
    const assets = inv.playerAssets || {};
    if (!Object.keys(assets).length) return setMsg(tx("m.noLim"));
    if (S.playerId !== u.id) S.offer = [];
    S.playerId = u.id;
    S.username = u.name;
    S.avatar = await avatarOf(u.id);
    applyInventory(inv);
    await save();
    setMsg(tx("m.loaded", { name: u.name, n: S.inv.length }));
  } catch (e) {
    setMsg(tx("m.loadFail"));
  }
}

async function openNews() {
  const { news: cur = [] } = await chrome.storage.local.get("news");
  news = cur;
  fresh = new Set(news.filter((n) => !n.read).map((n) => n.id));
  news.forEach((n) => (n.read = true));
  panel = "news";
  render();
  await chrome.storage.local.set({ news });
  chrome.runtime.sendMessage({ type: "icon" });
}

document.addEventListener("click", async (e) => {
  if (e.target.closest("a")) return; // links open a new tab and must not change the selection
  const b = e.target.closest("#bell,#gear,#alert,#clearNews,[data-close],[data-tab],[data-goto],[data-offer],[data-add],[data-tag],[data-rm],[data-tagrm]");
  if (!b) return;
  if (b.id === "bell" || b.id === "alert") return openNews();
  if (b.id === "gear") { panel = "set"; renderSettings(); return render(); }
  if (b.id === "clearNews") {
    news = [];
    await chrome.storage.local.set({ news });
    chrome.runtime.sendMessage({ type: "icon" });
    return render();
  }
  if (b.dataset.close !== undefined) { panel = ""; return render(); }
  const d = b.dataset;
  if (d.tab || d.goto) { tab = d.tab || d.goto; panel = ""; }
  else if (d.offer) {
    const id = +d.offer, i = S.offer.indexOf(id);
    if (i >= 0) S.offer.splice(i, 1); else if (S.offer.length < 4) S.offer.push(id);
  } else if (d.add) {
    const id = +d.add, i = S.request.indexOf(id);
    if (i >= 0) S.request.splice(i, 1); else if (reqCount() < 4) S.request.push(id);
  } else if (d.tag) {
    const i = S.tags.indexOf(d.tag);
    if (i >= 0) S.tags.splice(i, 1); else if (reqCount() < 4) S.tags.push(d.tag);
  } else if (d.rm === "offer") S.offer = S.offer.filter((i) => i !== +d.id);
  else if (d.rm === "req") S.request = S.request.filter((i) => i !== +d.id);
  else if (d.tagrm) S.tags = S.tags.filter((x) => x !== d.tagrm);
  if (d.goto === "inv" && !S.inv.length) autoDetect();
  await save();
});

$("#setList").onchange = async (e) => {
  const el = e.target;
  if (el.id === "lang") {
    await chrome.storage.local.set({ lang: el.value });
    await initLang();
    applyI18n();
    renderSettings();
    render();
    showStatus(lastStatus);
    return;
  }
  const path = el.dataset.set || el.dataset.num;
  if (!path) return;
  const [k, f] = path.split(".");
  settings[k][f] = el.dataset.set ? el.checked : Math.max(0, +el.value || 0);
  if (path === "deals.pct") settings.deals.pct = Math.min(90, Math.max(1, settings.deals.pct || 10));
  await chrome.storage.local.set({ settings });
  renderSettings();
};

document.addEventListener("pointermove", (e) => {
  const c = e.target.closest(".card");
  if (!c || c.classList.contains("held")) return;
  const r = c.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
  c.style.setProperty("--mx", x * 100 + "%");
  c.style.setProperty("--my", y * 100 + "%");
  c.style.setProperty("--ry", (x - 0.5) * 16 + "deg");
  c.style.setProperty("--rx", (0.5 - y) * 16 + "deg");
});
document.addEventListener("pointerout", (e) => {
  const c = e.target.closest(".card");
  if (c && !c.contains(e.relatedTarget)) { c.style.setProperty("--rx", "0deg"); c.style.setProperty("--ry", "0deg"); }
});
document.addEventListener("error", (e) => { if (e.target.tagName === "IMG") e.target.style.visibility = "hidden"; }, true);

$("#load").onclick = () => loadInventory();
$("#detect").onclick = autoDetect;
$("#user").onkeydown = (e) => e.key === "Enter" && loadInventory();
$("#invq").oninput = render;
$("#itemq").oninput = () => { findLimit = 40; render(); };
$("#res").onscroll = (e) => {
  const el = e.target;
  if (el.scrollTop + el.clientHeight > el.scrollHeight - 100 && findLimit < Object.keys(items).length) { findLimit += 40; render(); }
};
$("#interval").onchange = async () => {
  S.interval = Math.max(15, +$("#interval").value || 30);
  await save();
  if (S.enabled) { chrome.runtime.sendMessage({ type: "apply" }); setTimeout(updateHeader, 400); }
};
$("#toggle").onclick = async () => {
  if (!S.enabled && !ready()) return setMsg(tx("m.setup"));
  S.enabled = !S.enabled;
  await save();
  chrome.runtime.sendMessage({ type: S.enabled ? "start" : "apply" });
  setTimeout(updateHeader, 500);
};
$("#now").onclick = () => {
  if (!ready()) return setMsg(tx("m.setup"));
  setMsg(tx("m.sending"));
  chrome.runtime.sendMessage({ type: "now" });
};
$("#chk").onclick = () => {
  $("#chkMsg").textContent = tx("checking");
  chrome.runtime.sendMessage({ type: "checkUpdate" }, (r) => ($("#chkMsg").textContent = r ? tx(r.k, r.p) : tx("u.fail")));
};
chrome.storage.onChanged.addListener((c) => {
  if (c.status) showStatus(c.status.newValue);
  if (c.news && panel !== "news") { news = c.news.newValue || []; render(); }
});

(async () => {
  const d = await chrome.storage.local.get(["cfg", "itemsV2", "thumbs", "status", "news", "settings"]);
  await initLang();
  S = { ...DEF, ...d.cfg };
  items = d.itemsV2 ? d.itemsV2.data : {};
  thumbs = d.thumbs || {};
  news = d.news || [];
  settings = mergeSet(d.settings);
  $("#user").value = S.username;
  applyI18n();
  render();
  showStatus(d.status);
  if (!Object.keys(items).length) { await loadItems(false); render(); }
  if (!S.playerId) autoDetect(); else refreshInventory();
})();
