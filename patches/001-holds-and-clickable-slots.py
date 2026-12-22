"""Clickable empty ticket slots + 'on hold' (recently traded) items. Run from the repo root."""
import json
import re


def rep(s, old, new):
    assert old in s, "not found: " + old[:80]
    return s.replace(old, new, 1)


# ---------------- popup.js ----------------
p = open("extension/popup.js", encoding="utf-8").read()
p = rep(p, 'avatar: "", inv: [],', 'avatar: "", invAt: 0, inv: [],')
p = rep(p, "const reqCount = () => S.request.length + S.tags.length;",
        "const reqCount = () => S.request.length + S.tags.length;\n"
        "// inventory entry = [itemId, copies, copiesOnHold]; fully held items cannot be offered\n"
        "const heldAll = (e) => e[2] > 0 && e[2] >= e[1];")
p = rep(p, "function card(id, attr, sel, count) {\n  const it = items[id] || [], valued = it[2] > 0;",
        "function card(id, attr, sel, count, held = 0) {\n"
        "  const it = items[id] || [], valued = it[2] > 0, full = held > 0 && held >= count;\n"
        "  const holdTip = esc(tx(\"holdTip\"));")
p = rep(p, '`<div class="card ${sel ? "sel" : ""}" ${attr}>',
        '`<div class="card ${sel ? "sel" : ""} ${full ? "held" : ""}" ${full ? `title="${holdTip}"` : attr}>')
p = rep(p, """${sel ? '<span class="tick">✓</span>' : ""}</div>""",
        """${sel ? '<span class="tick">✓</span>' : ""}${held ? `<span class="hold" title="${holdTip}">⏳ ${full ? tx("hold") : held}</span>` : ""}</div>""")
p = rep(p, "  return f + g + '<div class=\"slot e\">+</div>'.repeat(Math.max(0, 4 - ids.length - tags.length));",
        "  const go = kind === \"offer\" ? \"inv\" : \"find\", tip = esc(tx(kind === \"offer\" ? \"tipAddOffer\" : \"tipAddReq\"));\n"
        "  return f + g + `<div class=\"slot e\" data-goto=\"${go}\" title=\"${tip}\">+</div>`.repeat(Math.max(0, 4 - ids.length - tags.length));")
p = rep(p, ".sort((a, b) => price(b[0]).v - price(a[0]).v).slice(0, 120);",
        ".sort((a, b) => heldAll(a) - heldAll(b) || price(b[0]).v - price(a[0]).v).slice(0, 120);")
p = rep(p, "inv.map(([id, n]) => card(id, `data-offer=\"${id}\"`, S.offer.includes(id), n)).join(\"\")",
        "inv.map(([id, n, h]) => card(id, `data-offer=\"${id}\"`, S.offer.includes(id), n, h || 0)).join(\"\")")
p = rep(p, "async function loadInventory(known) {",
        """// Stores the inventory. "holds" lists copies (or items) that were traded recently and cannot be offered yet.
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

async function loadInventory(known) {""")
p = rep(p, "    S.inv = Object.entries(assets).map(([id, list]) => [Number(id), list.length]);\n    await save();",
        "    applyInventory(inv);\n    await save();")
p = rep(p, "[data-tab],[data-offer],[data-add],[data-tag],[data-rm],[data-tagrm]\");",
        "[data-tab],[data-goto],[data-offer],[data-add],[data-tag],[data-rm],[data-tagrm]\");")
p = rep(p, 'if (d.tab) { tab = d.tab; panel = ""; }', 'if (d.tab || d.goto) { tab = d.tab || d.goto; panel = ""; }')
p = rep(p, "  else if (d.tagrm) S.tags = S.tags.filter((x) => x !== d.tagrm);\n  await save();",
        "  else if (d.tagrm) S.tags = S.tags.filter((x) => x !== d.tagrm);\n"
        "  if (d.goto === \"inv\" && !S.inv.length) autoDetect();\n  await save();")
p = rep(p, '  const c = e.target.closest(".card");\n  if (!c) return;',
        '  const c = e.target.closest(".card");\n  if (!c || c.classList.contains("held")) return;')
p = rep(p, "  if (!S.playerId) autoDetect();\n})();", "  if (!S.playerId) autoDetect(); else refreshInventory();\n})();")
open("extension/popup.js", "w", encoding="utf-8").write(p)

# ---------------- popup.html ----------------
h = open("extension/popup.html", encoding="utf-8").read()
h = rep(h, "font:700 16px var(--disp);cursor:default}",
        "font:700 16px var(--disp);cursor:pointer}\n"
        ".slot.e:hover{border-color:var(--blue);color:var(--blue);background:rgba(42,60,240,.08)}")
h = rep(h, ".hint{margin:10px 4px 0;font-size:12px;opacity:.65}",
        ".card.held{opacity:.65;cursor:not-allowed;box-shadow:none}\n"
        ".card.held .art img{filter:grayscale(.85)}\n"
        ".card.held:hover:before,.card.held:hover:after{opacity:0}\n"
        ".hold{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);padding:2px 9px;border-radius:99px;background:var(--sun);color:var(--ink);font:700 10px var(--disp);white-space:nowrap;box-shadow:0 2px 0 rgba(13,17,54,.3)}\n"
        ".hint{margin:10px 4px 0;font-size:12px;opacity:.65}")
open("extension/popup.html", "w", encoding="utf-8").write(h)

# ---------------- i18n.js ----------------
NEW = [
    'tipAddOffer: "Add an item to your offer", tipAddReq: "Add an item or tag to your request", hold: "On hold", holdTip: "Recently traded: this item is on hold and cannot be offered yet",',
    'tipAddOffer: "Teklife item ekle", tipAddReq: "İsteğe item ya da etiket ekle", hold: "Beklemede", holdTip: "Yakın zamanda trade edildi: bu item beklemede, şu an teklif edilemez",',
    'tipAddOffer: "Añadir un ítem a la oferta", tipAddReq: "Añadir un ítem o etiqueta a la petición", hold: "En espera", holdTip: "Intercambiado hace poco: este ítem está en espera y aún no se puede ofrecer",',
    'tipAddOffer: "Adicionar um item à oferta", tipAddReq: "Adicionar um item ou tag ao pedido", hold: "Em espera", holdTip: "Trocado recentemente: este item está em espera e ainda não pode ser oferecido",',
    'tipAddOffer: "Item zum Angebot hinzufügen", tipAddReq: "Item oder Tag zur Anfrage hinzufügen", hold: "Gesperrt", holdTip: "Kürzlich getradet: Dieses Item ist gesperrt und kann noch nicht angeboten werden",',
    'tipAddOffer: "Ajouter un objet à l\'offre", tipAddReq: "Ajouter un objet ou un tag à la demande", hold: "En attente", holdTip: "Échangé récemment : cet objet est en attente et ne peut pas encore être offert",',
    'tipAddOffer: "Tambah item ke penawaran", tipAddReq: "Tambah item atau tag ke permintaan", hold: "Ditahan", holdTip: "Baru saja ditukar: item ini ditahan dan belum bisa ditawarkan",',
]
lines = open("extension/i18n.js", encoding="utf-8").read().split("\n")
out, n = [], 0
for line in lines:
    out.append(line)
    if line.lstrip().startswith("agoNow:"):
        out.append("    " + NEW[n])
        n += 1
assert n == 7, "expected 7 languages, found %d" % n
open("extension/i18n.js", "w", encoding="utf-8").write("\n".join(out))

# ---------------- manifest ----------------
m = json.load(open("extension/manifest.json", encoding="utf-8"))
m["version"] = "4.3.0"
json.dump(m, open("extension/manifest.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
open("extension/manifest.json", "a", encoding="utf-8").write("\n")

# ---------------- README ----------------
r = open("README.md", encoding="utf-8").read()
r = rep(r, "- **Ad preview ticket.**",
        "- **Hold-aware inventory.** Items you traded recently (on hold) are shown as such and cannot be added to an offer; the inventory refreshes itself when you open the popup.\n- **Ad preview ticket.**")
r = rep(r, "3. **Add to offer** tab: click up to **4** items from your inventory.",
        "3. **Add to offer** tab: click up to **4** items from your inventory (the empty **+** slots on the left jump to the right tab for you).")
r = rep(r, "| Images are blank |", "| An item shows \"On hold\" | It was traded recently and Rolimons reports it as on hold. It becomes available again by itself; reopen the popup to refresh. |\n| Images are blank |")
open("README.md", "w", encoding="utf-8").write(r)
print("patch applied")
