// S&P-500-Screener — version allemande de ../app.js (aucune dépendance, aucune donnée envoyée).
// Même structure que l'original : toute évolution de ../app.js est à reporter ici. Les données sont
// celles de la page française (../data/) ; traductions.js les met en allemand au chargement.
import { ACTION, DONNEES_INSUFFISANTES, SERIE_COURTE, STATUT, enAllemand } from "./traductions.js";
import { exporterCsv, exporterExcel } from "./export.js";

const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const state = { data: {}, model: null, sort: { key: "rank", dir: 1 }, weights: null, factors: [] };

// ---------------------------------------------------------------- formats
const nf = (d) => new Intl.NumberFormat("de-DE", { minimumFractionDigits: d, maximumFractionDigits: d });
const NF0 = nf(0), NF1 = nf(1), NF2 = nf(2), NF3 = nf(3);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const isNum = (v) => typeof v === "number" && Number.isFinite(v);
const MINUS = "−", NB = "\u00a0";      // NB : espace insécable
const sign = (s) => s.replace(/^-/, MINUS);
const pct = (v, d = 1, plus = false) => (isNum(v) ? sign((plus && v > 0 ? "+" : "") + nf(d).format(v * 100)) + NB + "%" : "—");
const num = (v, d = 0) => (isNum(v) ? sign(nf(d).format(v)) : "—");
const money = (v) => {
  if (!isNum(v)) return "—";
  const a = Math.abs(v);
  if (a >= 1e11) return sign(NF0.format(v / 1e9)) + `${NB}Mrd.${NB}$`;
  if (a >= 1e9) return sign(NF1.format(v / 1e9)) + `${NB}Mrd.${NB}$`;
  if (a >= 1e6) return sign(NF0.format(v / 1e6)) + `${NB}Mio.${NB}$`;
  return sign(NF0.format(v)) + NB + "$";
};
const MONTHS = ["Jan.", "Feb.", "März", "Apr.", "Mai", "Juni", "Juli", "Aug.", "Sept.", "Okt.", "Nov.", "Dez."];
const MONTHS_LONG = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"];
const parseDate = (s) => (s ? new Date(s.length <= 10 ? s + "T12:00:00" : s) : null);
const dateDe = (s, long = false) => {
  const d = parseDate(s); if (!d || isNaN(d)) return "—";
  return `${d.getDate()}.${NB}${(long ? MONTHS_LONG : MONTHS)[d.getMonth()]} ${d.getFullYear()}`;
};
const daysUntil = (s) => Math.round((parseDate(s) - new Date()) / 864e5);
const plural = (n, un, plusieurs) => `${n} ${n === 1 ? un : plusieurs}`;
const months = (n) => plural(n, "Monat", "Monate");
const tone = (v) => (isNum(v) ? (v > 0 ? "pos" : v < 0 ? "neg" : "") : "");
// Préférences propres à cette page : elles ne changent pas celles de la page française (même origine)
const store = {
  get(k) { try { return localStorage.getItem("de:" + k); } catch (e) { return null; } },
  set(k, v) { try { localStorage.setItem("de:" + k, v); } catch (e) { /* stockage indisponible */ } },
};

// Accès aux données du modèle sélectionné
const M = () => state.model;
const mrow = (r) => r.models[M()];
const mlabel = (m = M()) => state.data.meta.models[m].label;
const mshort = (m = M()) => mlabel(m).split(" ")[0];            // « V3 kontrolliertes Risiko » -> « V3 »
const activeFactors = (m = M()) => state.data.meta.factors.filter((f) => state.data.meta.models[m].weights[f] > 0);

// ---------------------------------------------------------------- thème
function initTheme() {
  const saved = store.get("theme");
  if (saved === "light" || saved === "dark") document.documentElement.dataset.theme = saved;
  $("#theme-toggle").addEventListener("click", () => {
    const dark = document.documentElement.dataset.theme
      ? document.documentElement.dataset.theme === "dark"
      : matchMedia("(prefers-color-scheme: dark)").matches;
    const next = dark ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    store.set("theme", next);
    redrawCharts();
  });
}

// ---------------------------------------------------------------- onglets
function initTabs() {
  const tabs = $$('[role="tab"]');
  const show = (name, focus) => {
    tabs.forEach((t) => {
      const on = t.dataset.tab === name;
      t.setAttribute("aria-selected", on);
      t.tabIndex = on ? 0 : -1;
      $("#panel-" + t.dataset.tab).hidden = !on;
      if (on && focus) t.focus();
    });
    redrawCharts();
  };
  tabs.forEach((t, i) => {
    t.addEventListener("click", () => { history.replaceState(null, "", "#" + t.dataset.tab); show(t.dataset.tab); });
    t.addEventListener("keydown", (e) => {
      if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
      const n = tabs[(i + (e.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length];
      history.replaceState(null, "", "#" + n.dataset.tab); show(n.dataset.tab, true);
    });
  });
  const fromHash = () => {
    const h = location.hash.slice(1);
    show(tabs.some((t) => t.dataset.tab === h) ? h : "rangliste");
  };
  addEventListener("hashchange", fromHash);
  fromHash();
}

// ---------------------------------------------------------------- données
async function load() {
  const meta = await fetch("../data/meta.json", { cache: "no-store" }).then((r) => {
    if (!r.ok) throw new Error("meta"); return r.json();
  });
  const v = encodeURIComponent(meta.generated_at || "");
  const names = ["ranking", "portfolio", "backtest", "factors", "audit", "changes"];
  const res = await Promise.all(names.map((n) => fetch(`../data/${n}.json?v=${v}`).then((r) => (r.ok ? r.json() : null))));
  if (!meta.models) throw new Error("format");
  state.data = enAllemand({ meta, ...Object.fromEntries(names.map((n, i) => [n, res[i]])) });
}

// ---------------------------------------------------------------- modèle
function initModel() {
  const meta = state.data.meta;
  const saved = store.get("model");
  state.model = meta.models[saved] ? saved : meta.default_model;
  // Modèle par défaut d'abord, puis les autres du plus récent au plus ancien (ordre de settings.yaml inversé)
  const order = [meta.default_model, ...Object.keys(meta.models).filter((m) => m !== meta.default_model).reverse()];
  const box = $("#model-switch");
  box.innerHTML = order.map((m) => `<button type="button" role="radio" data-m="${esc(m)}">${esc(meta.models[m].label)}</button>`).join("");
  box.addEventListener("click", (e) => {
    const b = e.target.closest("[data-m]");
    if (!b || b.dataset.m === state.model) return;
    state.model = b.dataset.m;
    store.set("model", state.model);
    applyModel();
  });
}

function applyModel() {
  $$("#model-switch [data-m]").forEach((b) => b.setAttribute("aria-checked", b.dataset.m === M()));
  $('[data-bind="model_label"]').textContent = mlabel();
  state.factors = activeFactors();
  loadWeights();
  renderBoard();
  buildRankingHead();
  buildWeights();
  renderChanges();
  renderRanking();
  renderPortfolio();
  renderBacktest();
}

// ---------------------------------------------------------------- en-tête
function renderHeader() {
  const m = state.data.meta;
  const gen = new Date(m.generated_at);
  const heure = gen.toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" });
  let html = `Kurse vom ${esc(dateDe(m.price_last_date))}<br>Aktualisiert am ${gen.getDate()}.${NB}${MONTHS[gen.getMonth()]}, ${esc(heure)}${NB}Uhr`;
  const age = (Date.now() - gen) / 864e5;
  if (age > 4) html += `<span class="warn">⚠ Seit ${Math.floor(age)} Tagen keine Aktualisierung</span>`;
  (m.warnings || []).forEach((w) => { html += `<span class="warn">⚠ ${esc(w)}</span>`; });
  $("#freshness").innerHTML = html;
}

// ---------------------------------------------------------------- tableau du portefeuille
function portfolioOf() { return state.data.portfolio?.models?.[M()]; }
// Règles du portefeuille du modèle choisi (communes, complétées par celles du modèle)
function rulesOf() {
  const prm = { ...(state.data.portfolio?.params || {}), ...(portfolioOf()?.params || {}) };
  if (!isNum(prm.max_per_sector)) prm.max_per_sector = Math.max(1, Math.floor(prm.n_positions * prm.max_sector_fraction + 1e-9));
  return prm;
}

function renderBoard() {
  const p = portfolioOf();
  const board = $("#board");
  if (!p || !p.holdings.length) {
    board.innerHTML = '<div class="tile empty">Keine Positionen: Der Backtest hat noch kein Portfolio erzeugt.</div>';
    $("#next-review").innerHTML = "";
    return;
  }
  const lr = p.last_review;
  const prm = rulesOf();
  $("#board-note").textContent = lr ? `${mlabel()}: ${prm.n_positions} gleichgewichtete Positionen aus der Überprüfung vom ${dateDe(lr.review_date, true)}. Klicken Sie auf einen Titel, um die Details zu sehen.` : "";
  board.innerHTML = p.holdings.map((h, i) => {
    const sell = h.action === "vendre";
    return `<button class="tile${sell ? " sell" : ""}" role="listitem" data-ticker="${esc(h.ticker)}" style="--i:${i}"
      aria-label="${esc(h.ticker)} ${esc(h.name || "")}, ${isNum(h.rank) ? "Rang " + h.rank : "ohne Rang"}${sell ? ", bei der nächsten Überprüfung zu verkaufen" : ""}">
      <span class="tk">${esc(h.ticker)}</span>
      ${sell ? '<span class="nm flag">Verkaufen</span>' : `<span class="nm">${esc(h.name || "ehemaliges Mitglied")}</span>`}
      <span class="ln"><span class="rk">${isNum(h.rank) ? "Nr." + NB + h.rank : "ohne Rang"}</span>
      <span class="${tone(h.return)}">${pct(h.return, 0, true)}</span></span></button>`;
  }).join("");
  board.onclick = (e) => { const t = e.target.closest("[data-ticker]"); if (t) openDrawer(t.dataset.ticker); };

  const n = state.data.portfolio.next_review, d = daysUntil(n);
  const sells = p.holdings.filter((h) => h.action === "vendre").length;
  const buys = p.hypothetical_buys.length;
  $("#next-review").innerHTML = `<span>Nächste Überprüfung: <strong>${esc(dateDe(n, true))}</strong> (in ${plural(d, "Tag", "Tagen")})</span>
    <span>Fände sie heute statt: <strong>${plural(sells, "Verkauf", "Verkäufe")}, ${plural(buys, "Kauf", "Käufe")}</strong></span>
    <span>Der Prozentwert ist die Rendite seit dem Einstieg, einschließlich Dividenden.</span>`;
  const strip = $("#buy-strip");
  strip.innerHTML = buys
    ? `<span class="buy-lab">Zu kaufen, wenn die Überprüfung heute stattfände</span>${p.hypothetical_buys.map((b) =>
        `<button type="button" class="buy-chip" data-ticker="${esc(b.ticker)}"><span class="tk">${esc(b.ticker)}</span><span class="rk">Nr.${NB}${b.rank}</span></button>`).join("")}
       <span class="buy-note">Gekauft wird nur bei den Überprüfungen (15. März, 15. Mai, 15. August, 15. November); bis dahin wird diese Liste jeden Abend neu berechnet. Wer heute bei null anfängt, strebt diese Zusammensetzung an: die nicht durchgestrichenen Titel oben plus diese hier.</span>`
    : `<span class="buy-lab">Keine Käufe, wenn die Überprüfung heute stattfände</span><span class="buy-note">Alle Positionen würden im Portfolio bleiben (Top ${prm.hold_rank}${prm.min_hold_days ? " oder Haltedauer unter 6 Monaten" : ""}). Gekauft wird nur bei den vierteljährlichen Überprüfungen.</span>`;
  strip.onclick = (e) => { const t = e.target.closest("[data-ticker]"); if (t) openDrawer(t.dataset.ticker); };
}

// ---------------------------------------------------------------- classement
const FAC_SHORT = { growth: "Wachst.", earnings: "Ergebn.", momentum: "Mom.", quality: "Qual.", value: "Bew.", risk: "Risiko", buyback: "Rückk.", risk_sec: "Risiko" };
const FAC_HINT = { risk: " (hoch = wenig volatil)", risk_sec: " (hoch = wenig volatil für den Sektor)", buyback: " (hoch = sinkende Aktienzahl)" };

function buildRankingHead() {
  const L = state.data.meta.factor_labels;
  $("#rank-head").innerHTML = `
    <th scope="col" class="num sortable" data-sort="rank">Rang</th>
    <th scope="col" class="sortable" data-sort="ticker">Unternehmen</th>
    <th scope="col" class="hide-sm">Sektor</th>
    <th scope="col" class="num sortable" data-sort="score">Score</th>
    ${state.factors.map((f) => `<th scope="col" class="fac sortable" data-sort="${f}" title="${esc(L[f])}${FAC_HINT[f] || ""}">${esc(FAC_SHORT[f] || L[f])}</th>`).join("")}
    <th scope="col" class="num hide-sm sortable" data-sort="confidence" title="Anteil der verfügbaren Kennzahlen">Daten</th>
    <th scope="col" class="hide-md">Ergebnisse</th>`;
  $$("#rank-head th.sortable").forEach((th) => th.addEventListener("click", () => {
    const k = th.dataset.sort;
    state.sort = state.sort.key === k ? { key: k, dir: -state.sort.dir } : { key: k, dir: k === "rank" || k === "ticker" ? 1 : -1 };
    renderRanking();
  }));
}

function loadWeights() {
  const base = state.data.meta.models[M()].weights;
  let saved = null;
  try { saved = JSON.parse(store.get("weights_" + M()) || "null"); } catch (e) { saved = null; }
  state.weights = saved && state.data.meta.factors.every((f) => isNum(saved[f])) ? saved : { ...base };
}

function isCustom() {
  const base = state.data.meta.models[M()].weights;
  return state.data.meta.factors.some((f) => Math.abs((state.weights[f] || 0) - base[f]) > 1e-9);
}

function scoreRows() {
  const rows = state.data.ranking.rows;
  const w = state.weights, minF = state.data.meta.scoring.min_factors;
  const custom = isCustom();
  const used = state.data.meta.factors.filter((f) => w[f] > 0);
  rows.forEach((r) => {
    const mr = mrow(r);
    if (!custom) { r._score = mr.score; return; }
    let s = 0, ws = 0, n = 0;
    used.forEach((f) => { const v = r.factors[f]; if (isNum(v)) { s += v * w[f]; ws += w[f]; n++; } });
    r._score = n >= Math.min(minF, used.length) && ws > 0 ? s / ws : null;
  });
  // éligibilité : filtres communs (sans le critère « données insuffisantes »)
  rows.forEach((r) => {
    const mr = mrow(r);
    const common = !(mr.reasons || []).some((x) => !x.startsWith(DONNEES_INSUFFISANTES));
    r._eligible = custom ? common && isNum(r._score) : mr.eligible;
  });
  const elig = rows.filter((r) => r._eligible && isNum(r._score)).sort((a, b) => b._score - a._score);
  rows.forEach((r) => { r._rank = null; });
  elig.forEach((r, i) => { r._rank = i + 1; });
  return custom;
}

function actionBadge(mr) {
  if (mr.action === "acheter") return '<span class="badge buy" title="Käme ins Portfolio, wenn die Überprüfung heute stattfände">kaufen</span>';
  if (mr.in_portfolio && mr.action === "vendre") return '<span class="badge sell" title="Würde das Portfolio verlassen, wenn die Überprüfung heute stattfände">verkaufen</span>';
  return "";
}

function meter(v) {
  if (!isNum(v)) return '<span class="meter na"><span class="track"></span><span class="v">—</span></span>';
  return `<span class="meter"><span class="track"><span class="fill" style="width:${v.toFixed(1)}%"></span></span><span class="v">${Math.round(v)}</span></span>`;
}

function renderRanking() {
  const custom = scoreRows();
  const q = $("#q").value.trim().toLowerCase();
  const sector = $("#sector").value;
  const only = $("#only-eligible").checked;
  let rows = state.data.ranking.rows.filter((r) =>
    (!only || r._eligible) && (!sector || r.sector === sector) &&
    (!q || r.ticker.toLowerCase().includes(q) || (r.name || "").toLowerCase().includes(q)));
  const { key, dir } = state.sort;
  const val = (r) => key === "rank" ? (r._rank ?? 1e9) : key === "score" ? r._score : key === "ticker" ? r.ticker
    : key === "confidence" ? r.confidence : r.factors[key];
  rows = rows.slice().sort((a, b) => {
    if (a._eligible !== b._eligible) return a._eligible ? -1 : 1;
    const va = val(a), vb = val(b);
    if (va == null && vb == null) return 0; if (va == null) return 1; if (vb == null) return -1;
    return (va < vb ? -1 : va > vb ? 1 : 0) * dir;
  });
  $$("#rank-head th.sortable").forEach((th) => {
    th.setAttribute("aria-sort", th.dataset.sort === key ? (dir === 1 ? "ascending" : "descending") : "none");
  });
  let cutDone = false;
  const ncol = 6 + state.factors.length;
  $("#rank-table tbody").innerHTML = rows.map((r) => {
    const mr = mrow(r);
    let cls = r._eligible ? "" : "inel";
    if (!r._eligible && !cutDone && !only) { cls += " cut"; cutDone = true; }
    const res = r.next_earnings_est ? `ca.${NB}${dateDe(r.next_earnings_est)}` : "—";
    return `<tr class="${cls}" data-ticker="${esc(r.ticker)}" tabindex="0">
      <td class="num rk">${r._rank ?? "—"}</td>
      <td><div class="co"><span class="tk">${esc(r.ticker)}</span>${mr.in_portfolio ? '<span class="held" title="Im Musterportfolio"></span>' : ""}${actionBadge(mr)}<span class="nm">${esc(r.name)}</span></div>
        ${r._eligible ? "" : `<div class="reasons">${esc((mr.reasons || []).join("; "))}</div>`}</td>
      <td class="hide-sm">${esc(r.sector)}</td>
      <td class="num score">${isNum(r._score) ? NF1.format(r._score) : "—"}</td>
      ${state.factors.map((f) => `<td class="fac">${meter(r.factors[f])}</td>`).join("")}
      <td class="num hide-sm">${isNum(r.confidence) ? Math.round(r.confidence) + NB + "%" : "—"}</td>
      <td class="hide-md">${res}</td></tr>`;
  }).join("") || `<tr><td colspan="${ncol}" class="empty-state">Kein Titel entspricht diesen Filtern.</td></tr>`;
  const nEl = state.data.ranking.rows.filter((r) => r._eligible).length;
  $("#rank-foot").textContent = `${mlabel()}: ${nEl} zulässige Titel von ${state.data.ranking.rows.length} aktuellen Mitgliedern. ` +
    (custom ? "Rangliste mit Ihrer Gewichtung neu berechnet." : "Gewichtung des Modells.") +
    " Der Punkt markiert die Titel des Musterportfolios.";
}

function buildWeights() {
  const L = state.data.meta.factor_labels;
  $("#weights-grid").innerHTML = state.data.meta.factors.map((f) => `<label>${esc(L[f])}
      <input type="range" min="0" max="50" step="5" data-f="${f}" value="${Math.round((state.weights[f] || 0) * 100)}">
      <output data-o="${f}"></output></label>`).join("");
  $$("#weights-grid input").forEach((i) => i.addEventListener("input", syncWeights));
  syncWeights(false);
}

function syncWeights(render = true) {
  const fs = state.data.meta.factors;
  const raw = Object.fromEntries(fs.map((f) => [f, +$(`input[data-f="${f}"]`).value]));
  const tot = fs.reduce((a, f) => a + raw[f], 0) || 1;
  state.weights = Object.fromEntries(fs.map((f) => [f, raw[f] / tot]));
  fs.forEach((f) => { $(`output[data-o="${f}"]`).textContent = `${Math.round(state.weights[f] * 100)}${NB}% des Scores`; });
  store.set("weights_" + M(), JSON.stringify(state.weights));
  state.factors = fs.filter((f) => state.weights[f] > 0);
  if (render !== false) { buildRankingHead(); renderRanking(); }
}

function renderChanges() {
  const c = state.data.changes;
  const cm = c?.models?.[M()];
  if (c && c.available && cm) {
    const parts = [];
    if (cm.entered_top20.length) parts.push(`neu in den Top 20: ${cm.entered_top20.join(", ")}`);
    if (cm.left_top20.length) parts.push(`aus den Top 20 gefallen: ${cm.left_top20.join(", ")}`);
    $("#changes").textContent = parts.length
      ? `Seit dem ${dateDe(c.compared_to)} ${parts.join("; ")}.`
      : `Keine Änderung in den Top 20 seit dem ${dateDe(c.compared_to)}.`;
  } else {
    $("#changes").textContent = "Änderungen werden angezeigt, sobald eine Woche lang Aktualisierungen vorliegen.";
  }
}

function initRanking() {
  const sectors = [...new Set(state.data.ranking.rows.map((r) => r.sector).filter(Boolean))].sort((a, b) => a.localeCompare(b, "de"));
  $("#sector").insertAdjacentHTML("beforeend", sectors.map((s) => `<option>${esc(s)}</option>`).join(""));
  ["#q", "#sector", "#only-eligible"].forEach((s) => $(s).addEventListener("input", renderRanking));
  const tbody = $("#rank-table tbody");
  tbody.addEventListener("click", (e) => { const tr = e.target.closest("tr[data-ticker]"); if (tr) openDrawer(tr.dataset.ticker); });
  tbody.addEventListener("keydown", (e) => { if (e.key === "Enter") { const tr = e.target.closest("tr[data-ticker]"); if (tr) openDrawer(tr.dataset.ticker); } });
  $("#weights-reset").addEventListener("click", () => {
    const base = state.data.meta.models[M()].weights;
    state.data.meta.factors.forEach((f) => { $(`input[data-f="${f}"]`).value = Math.round(base[f] * 100); });
    syncWeights();
  });
  $("#weights-toggle").addEventListener("click", (e) => {
    const open = $("#weights").hidden;
    $("#weights").hidden = !open; e.currentTarget.setAttribute("aria-expanded", open);
  });
  $("#export-xlsx").addEventListener("click", () => exporterExcel(state.data));
  $("#export-csv").addEventListener("click", () => exporterCsv(state.data));
}

// ---------------------------------------------------------------- fiche
function fmtMetric(m, v) {
  if (!isNum(v)) return "—";
  if (m === "leverage") {
    if (v <= -9) return "Nettoliquidität";
    if (v >= 999) return "EBITDA negativ";
    return NF1.format(v) + NB + "×";
  }
  if (m === "sue") return sign(NF2.format(v));
  return pct(v, 1, ["rev_growth", "rev_accel", "oi_change_assets", "ear", "gp_change", "net_iss"].includes(m) || m.startsWith("mom"));
}

function openDrawer(ticker) {
  const r = state.data.ranking.rows.find((x) => x.ticker === ticker);
  const meta = state.data.meta;
  const body = $("#drawer-body");
  if (!r) {
    const h = portfolioOf()?.holdings.find((x) => x.ticker === ticker);
    body.innerHTML = `<div class="d-head"><div class="tk" id="drawer-title">${esc(ticker)}</div><div class="nm">${esc(h?.name || "")}</div>
      <p class="sub">Dieser Titel gehört nicht mehr zum Index: Er wird bei der nächsten Überprüfung verkauft.</p></div>`;
  } else {
    const mr = mrow(r);
    const x = r.extra || {};
    const cikPad = isNum(r.cik) ? String(Math.round(r.cik)) : "";
    const w = meta.models[M()].weights;
    const metricRows = Object.keys(meta.metric_labels).map((m) => {
      const f = meta.metric_factor[m];
      const unused = !(w[f] > 0);
      return `<tr${unused ? ' class="inel"' : ""}><td>${esc(meta.metric_labels[m])}<br><span class="reasons">${esc(meta.factor_labels[f])}${meta.metric_by_sector[m] ? ", im Sektorvergleich" : ""}${meta.metric_direction[m] < 0 ? ", niedriger = besser" : ""}${unused ? ", von diesem Modell nicht verwendet" : ""}</span></td>
        <td class="num">${fmtMetric(m, r.metrics[m])}</td><td class="num">${isNum(r.pct[m]) ? Math.round(r.pct[m]) : "—"}</td></tr>`;
    }).join("");
    const others = Object.keys(meta.models).filter((m) => m !== M()).map((m) => {
      const o = r.models[m];
      return `${esc(meta.models[m].label)}: ${o.eligible ? `Rang ${o.rank}, Score ${NF1.format(o.score)}` : "nicht zulässig"}`;
    }).join(" · ");
    body.innerHTML = `
      <div class="d-head"><div class="tk" id="drawer-title">${esc(r.ticker)}</div><div class="nm">${esc(r.name)}</div>
        <div class="sub">${esc(r.sector)}${r.sub_industry ? ": " + esc(r.sub_industry) : ""}</div></div>
      <div class="d-score">
        <div><div class="big">${isNum(r._score) ? NF1.format(r._score) : "—"}</div><div class="lab">Score ${esc(mlabel())}</div></div>
        <div><div class="big">${r._rank ?? "—"}</div><div class="lab">Rang${r._eligible ? "" : " (nicht zulässig)"}</div></div>
        <div><div class="big">${isNum(r.price) ? NF2.format(r.price) : "—"}</div><div class="lab">Kurs in $</div></div>
      </div>
      <p class="reasons">${others}</p>
      ${mr.in_portfolio ? `<p><span class="chip">Im Musterportfolio</span> ${mr.action ? `Bei der nächsten Überprüfung: ${esc(ACTION[mr.action] || mr.action)}.` : ""}</p>` : ""}
      ${mr.action === "acheter" ? `<p><span class="chip buy">Zu kaufen</span> Käme ins Portfolio, wenn die Überprüfung heute stattfände (nächste Überprüfung am ${esc(dateDe(state.data.portfolio.next_review, true))}).</p>` : ""}
      ${r._eligible ? "" : `<p class="reasons">Ausgeschlossen: ${esc((mr.reasons || []).join("; "))}</p>`}
      <div class="d-factors">${meta.factors.map((f) => `<div class="meter${w[f] > 0 ? "" : " off"}"><span class="lab">${esc(meta.factor_labels[f])}</span>
        <span class="track"><span class="fill" style="width:${isNum(r.factors[f]) ? r.factors[f].toFixed(1) : 0}%"></span></span>
        <span class="v">${isNum(r.factors[f]) ? Math.round(r.factors[f]) : "—"}</span></div>`).join("")}</div>
      <h4>Kennzahlen</h4>
      <table><thead><tr><th>Kennzahl</th><th class="num">Wert</th><th class="num">Rang 0–100</th></tr></thead><tbody>${metricRows}</tbody></table>
      <h4>Verwendete Daten</h4>
      <dl class="facts">
        <dt>Umsatz (12 Monate)</dt><dd>${money(x.revenue_ttm)}</dd>
        <dt>Operatives Ergebnis (12 Monate)</dt><dd>${money(x.oi_ttm)}</dd>
        <dt>Marktkapitalisierung</dt><dd>${money(x.market_cap)}</dd>
        <dt>Unternehmenswert</dt><dd>${money(x.enterprise_value)}</dd>
        <dt>Nettoverschuldung</dt><dd>${money(x.net_debt)}</dd>
        <dt>Rendite über 12 Monate</dt><dd class="${tone(x.ret_1y)}">${pct(x.ret_1y, 1, true)}</dd>
        <dt>Mittleres Handelsvolumen</dt><dd>${money(x.dollar_vol_63)} pro Tag</dd>
        <dt>Jüngstes Quartal</dt><dd>beendet am ${esc(dateDe(x.quarter_end))}</dd>
        <dt>Überraschung gemessen für</dt><dd>${x.sue_quarter ? "das Quartal bis " + esc(dateDe(x.sue_quarter)) : "—"}</dd>
        <dt>Letzte verwendete SEC-Meldung</dt><dd>${esc(dateDe(x.known_date))}${isNum(x.fundamentals_age_days) ? ` (vor ${plural(x.fundamentals_age_days, "Tag", "Tagen")})` : ""}</dd>
        <dt>Zuletzt gemeldete Ergebnisse</dt><dd>${esc(dateDe(r.last_earnings))}</dd>
        <dt>Nächste Ergebnisse</dt><dd>${r.next_earnings_est ? "um den " + esc(dateDe(r.next_earnings_est)) + " (Schätzung)" : "—"}</dd>
        <dt>Verfügbare Kennzahlen</dt><dd>${isNum(r.confidence) ? Math.round(r.confidence) + NB + "%" : "—"}</dd>
      </dl>
      ${r.flags ? `<h4>Hinweise zu den Daten</h4><p class="flags">${esc(r.flags).replaceAll(" | ", "<br>")}</p>` : ""}
      <div class="links">
        ${cikPad ? `<a href="https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=${cikPad}&type=10-&dateb=&owner=include&count=40" target="_blank" rel="noopener noreferrer">SEC-Meldungen</a>` : ""}
        <a href="https://de.finance.yahoo.com/quote/${encodeURIComponent(r.ticker)}" target="_blank" rel="noopener noreferrer">Yahoo Finanzen</a>
      </div>
      <p class="reasons">Vor jedem Kauf qualitativ prüfen: Sondereffekte, die das Ergebnis aufblähen, Rechtsstreitigkeiten, aktuelle Nachrichten. Ein Veto wird in config/vetoes.yaml eingetragen.</p>`;
  }
  const dlg = $("#drawer");
  if (!dlg.open) dlg.showModal();
  $("#drawer-close").focus();
}

function initDrawer() {
  const dlg = $("#drawer");
  $("#drawer-close").addEventListener("click", () => dlg.close());
  dlg.addEventListener("click", (e) => { if (e.target === dlg) dlg.close(); });
}

// ---------------------------------------------------------------- portefeuille
const enumerer = (liste) => (liste.length > 1 ? liste.slice(0, -1).join(", ") + " und " + liste.at(-1) : liste.join(""));

function renderPortfolio() {
  const pf = state.data.portfolio;
  const p = portfolioOf();
  if (!pf || !p) return;
  const prm = rulesOf();
  $("#rules").innerHTML = [
    `${prm.n_positions} gleichgewichtete Positionen, höchstens ${prm.max_per_sector} pro Sektor.`,
    `Überprüfung am ${enumerer(prm.review_months.map((m) => `${prm.review_day}.${NB}${MONTHS_LONG[m - 1]}`))}.`,
    `Kauf, wenn ein Titel in die Top ${prm.n_positions} aufsteigt; gehalten wird er, solange er in den Top ${prm.hold_rank} bleibt.`,
    prm.min_hold_days ? `Eine Position, die am Tag der Überprüfung seit weniger als 6 Monaten gehalten wird, wird nicht wegen ihres Rangs verkauft, außer sie fällt hinter Rang ${prm.hold_rank * (prm.hard_exit_mult || 3)} zurück.` : null,
    "Verkauf auch bei einem Übernahmeangebot, beim Ausscheiden aus dem Index oder bei einem qualitativen Veto.",
    `Simulierte Kosten: ${NF2.format(prm.cost_per_trade * 100)}${NB}% jedes gehandelten Betrags.`,
  ].filter(Boolean).map((t) => `<li>${esc(t)}</li>`).join("");
  $("#holdings-title").textContent = `Gehaltene Positionen, ${mlabel()}`;
  $("#holdings-table").innerHTML = `<thead><tr><th>Unternehmen</th><th class="hide-sm">Sektor</th><th class="num">Einstieg</th>
    <th class="num">Seit Einstieg</th><th class="num">Rang</th><th>Nächste Überprüfung</th></tr></thead><tbody>${
    p.holdings.map((h) => `<tr><td><div class="co"><span class="tk">${esc(h.ticker)}</span><span class="nm">${esc(h.name || "")}</span></div></td>
      <td class="hide-sm">${esc(h.sector || "—")}</td><td class="num">${esc(dateDe(h.entry_date))}</td>
      <td class="num ${tone(h.return)}">${pct(h.return, 1, true)}</td><td class="num">${isNum(h.rank) ? h.rank : "—"}</td>
      <td>${h.action === "vendre" ? `<span class="chip sell">Verkaufen</span> <span class="reasons">${esc(h.sell_reason)}</span>` : '<span class="chip">Halten</span>'}</td></tr>`).join("")}</tbody>`;
  $("#hypo").innerHTML = p.hypothetical_buys.length
    ? `<p class="reasons">Titel, die die Verkäufe ersetzen würden, in der Reihenfolge der Rangliste und im Rahmen der Obergrenze pro Sektor:</p>
       <div class="table-wrap"><table class="data-table"><thead><tr><th>Unternehmen</th><th>Sektor</th><th class="num">Rang</th><th class="num">Score</th></tr></thead><tbody>${
        p.hypothetical_buys.map((b) => `<tr><td><div class="co"><span class="tk">${esc(b.ticker)}</span><span class="nm">${esc(b.name || "")}</span></div></td>
        <td>${esc(b.sector)}</td><td class="num">${b.rank}</td><td class="num">${NF1.format(b.score)}</td></tr>`).join("")}</tbody></table></div>`
    : `<p class="empty-state">Keine Änderung: Alle Positionen würden im Portfolio bleiben.</p>`;
  const counts = {};
  p.holdings.forEach((h) => { const s = h.sector || "Ehemaliges Mitglied"; counts[s] = (counts[s] || 0) + 1; });
  const cap = prm.max_per_sector;
  $("#sector-bars").innerHTML = Object.entries(counts).sort((a, b) => b[1] - a[1]).map(([s, n]) =>
    `<div class="hbar"><span class="lab">${esc(s)}</span><span class="track"><span class="fill" style="width:${(n / cap) * 100}%"></span></span><span class="v">${n}</span></div>`).join("")
    + `<p class="reasons">Voller Balken = Obergrenze von ${cap} Titeln.</p>`;
  $("#recent-reviews").innerHTML = p.recent_reviews.slice().reverse().map((rv) => `<div class="review"><span class="d">${esc(dateDe(rv.review_date, true))}</span>
    <div class="l">${rv.buy.length ? "Käufe: " + esc(rv.buy.join(", ")) : "Keine Käufe"}</div>
    <div class="l">${rv.sell.length ? "Verkäufe: " + esc(rv.sell.join(", ")) : "Keine Verkäufe"}</div></div>`).join("");
}

// ---------------------------------------------------------------- graphiques
const charts = [];
const css = (v) => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
function redrawCharts() { charts.forEach((c) => { if (c.el.offsetParent !== null) c.draw(); }); }
let resizeT;
addEventListener("resize", () => { clearTimeout(resizeT); resizeT = setTimeout(redrawCharts, 120); });

function niceTicks(min, max, n = 5) {
  const span = max - min || 1;
  const step0 = span / n, mag = 10 ** Math.floor(Math.log10(step0));
  const step = [1, 2, 2.5, 5, 10].map((m) => m * mag).find((s) => s >= step0);
  const out = [];
  for (let v = Math.ceil(min / step) * step; v <= max + 1e-9; v += step) out.push(+v.toFixed(10));
  return out;
}

function lineChart(el, opts) {
  const existing = charts.find((c) => c.el === el);
  if (existing) { existing.opts = opts; existing.draw(); return existing; }
  const chart = { el, opts, draw };
  charts.push(chart);
  function draw() {
    const opts = chart.opts;
    const series = opts.series().filter((s) => s.points.length);
    const W = Math.max(el.clientWidth, 280), H = opts.height || (W < 600 ? 240 : 320);
    const m = { t: 12, r: series.length <= 4 && opts.endLabels !== false ? (W < 600 ? 64 : 120) : 16, b: 28, l: 52 };
    const xs = series.flatMap((s) => s.points.map((p) => p[0]));
    const ys = series.flatMap((s) => s.points.map((p) => p[1])).filter(isNum);
    if (!xs.length) { el.innerHTML = '<p class="empty-state">Noch keine Daten.</p>'; return; }
    const x0 = Math.min(...xs), x1 = Math.max(...xs);
    let y0 = Math.min(...ys, opts.yMin ?? Infinity), y1 = Math.max(...ys, opts.yMax ?? -Infinity);
    const log = opts.log && y0 > 0;
    const ty = (v) => (log ? Math.log(v) : v);
    if (y0 === y1) { y0 -= 1; y1 += 1; }
    const pad = (ty(y1) - ty(y0)) * 0.06;
    const Y0 = ty(y0) - (opts.yMin != null && !log ? 0 : pad), Y1 = ty(y1) + pad;
    const sx = (v) => m.l + ((v - x0) / (x1 - x0 || 1)) * (W - m.l - m.r);
    const sy = (v) => m.t + (1 - (ty(v) - Y0) / (Y1 - Y0)) * (H - m.t - m.b);
    let yt = niceTicks(Y0, Y1, 5);
    if (log) { yt = []; [0.25, 0.5, 0.75, 1, 1.5, 2, 3, 4, 5, 6, 8, 10, 15, 20].forEach((c) => { if (c >= y0 * 0.95 && c <= y1 * 1.05) yt.push(c); }); }
    const xt = opts.xTicks ? opts.xTicks(x0, x1) : yearTicks(x0, x1, W);
    let svg = `<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="${esc(opts.label)}">`;
    svg += '<g class="grid">' + yt.map((v) => `<line x1="${m.l}" x2="${W - m.r}" y1="${sy(v)}" y2="${sy(v)}"/>`).join("") + "</g>";
    if (opts.zero != null) svg += `<line class="zero" x1="${m.l}" x2="${W - m.r}" y1="${sy(opts.zero)}" y2="${sy(opts.zero)}"/>`;
    svg += '<g class="axis">' + yt.map((v) => `<text x="${m.l - 8}" y="${sy(v) + 4}" text-anchor="end">${esc(opts.yFormat(v))}</text>`).join("");
    svg += xt.map(([v, t]) => `<text x="${sx(v)}" y="${H - 8}" text-anchor="middle">${esc(t)}</text>`).join("") + "</g>";
    series.forEach((s) => {
      const d = s.points.filter((p) => isNum(p[1])).map((p, i) => `${i ? "L" : "M"}${sx(p[0]).toFixed(1)},${sy(p[1]).toFixed(1)}`).join("");
      if (opts.area) svg += `<path d="${d}L${sx(s.points.at(-1)[0])},${sy(opts.zero ?? y0)}L${sx(s.points[0][0])},${sy(opts.zero ?? y0)}Z" fill="${css(s.color)}" opacity=".14"/>`;
      svg += `<path d="${d}" fill="none" stroke="${css(s.color)}" stroke-width="${s.width || 2}" stroke-linejoin="round" stroke-linecap="round"/>`;
    });
    if (m.r > 20) {
      const ends = series.map((s) => { const p = s.points.filter((q) => isNum(q[1])).at(-1); return { s, y: sy(p[1]), v: p[1] }; }).sort((a, b) => a.y - b.y);
      for (let i = 1; i < ends.length; i++) if (ends[i].y - ends[i - 1].y < 15) ends[i].y = ends[i - 1].y + 15;
      ends.forEach((e) => { svg += `<text class="lbl" x="${W - m.r + 8}" y="${e.y + 4}">${esc(W < 600 ? opts.yFormat(e.v) : e.s.short || e.s.label)}</text>`; });
    }
    svg += `<line class="xh" x1="0" x2="0" y1="${m.t}" y2="${H - m.b}" visibility="hidden"/>`;
    svg += `<rect x="${m.l}" y="${m.t}" width="${W - m.l - m.r}" height="${H - m.t - m.b}" fill="transparent"/></svg>`;
    const legend = series.length > 1 ? `<div class="legend">${series.map((s) => `<span><i style="background:${css(s.color)}"></i>${esc(s.label)}</span>`).join("")}</div>` : "";
    el.innerHTML = svg + legend;
    const svgEl = $("svg", el), xh = $(".xh", el), tip = $("#tooltip");
    const allX = [...new Set(xs)].sort((a, b) => a - b);
    svgEl.addEventListener("pointermove", (e) => {
      const rect = svgEl.getBoundingClientRect();
      const px = ((e.clientX - rect.left) / rect.width) * W;
      const xv = x0 + ((px - m.l) / (W - m.l - m.r)) * (x1 - x0);
      let best = allX[0];
      for (const v of allX) if (Math.abs(v - xv) < Math.abs(best - xv)) best = v;
      xh.setAttribute("x1", sx(best)); xh.setAttribute("x2", sx(best)); xh.setAttribute("visibility", "visible");
      const rows = series.map((s) => {
        let pt = null; for (const p of s.points) { if (p[0] <= best) pt = p; else break; }
        return pt && isNum(pt[1]) ? `<div class="row"><span><i style="background:${css(s.color)}"></i>${esc(s.label)}</span><b>${esc(opts.tipFormat ? opts.tipFormat(pt[1]) : opts.yFormat(pt[1]))}</b></div>` : "";
      }).join("");
      tip.innerHTML = `<b>${esc(opts.xFormat(best))}</b>${rows}`;
      tip.hidden = false;
      const tx = Math.min(e.clientX + 14, innerWidth - tip.offsetWidth - 8);
      tip.style.left = tx + "px"; tip.style.top = Math.max(8, e.clientY - tip.offsetHeight - 12) + "px";
    });
    svgEl.addEventListener("pointerleave", () => { tip.hidden = true; xh.setAttribute("visibility", "hidden"); });
  }
  draw();
  return chart;
}

function yearTicks(x0, x1, W) {
  const a = new Date(x0).getFullYear(), b = new Date(x1).getFullYear();
  const every = Math.max(1, Math.ceil((b - a + 1) / Math.max(2, Math.floor(W / 80))));
  const out = [];
  for (let y = a + 1; y <= b; y += every) out.push([new Date(y, 0, 1).getTime(), String(y)]);
  return out;
}
const ts = (s) => parseDate(s).getTime();
const isoDate = (x) => dateDe(new Date(x).toISOString().slice(0, 10));

// ---------------------------------------------------------------- backtest
// Palette catégorielle validée (8 teintes) : 4 modèles + 2 indices. Quand des variantes sont
// affichées, seul le modèle choisi reste tracé : les variantes prennent des teintes libres.
const MODEL_COLORS = { v1: "--s2", v2: "--s1", v3: "--s5", v1p: "--s7" };
const VARIANT_COLORS = { equal_weights: "--s6", trend_filter: "--s7", fixed_12m: "--s8" };
const variantColor = (v) => (VARIANT_COLORS[v] === MODEL_COLORS[M()] ? (MODEL_COLORS[M()] === "--s1" ? "--s2" : "--s1") : VARIANT_COLORS[v]);
const extraVariants = new Set();

function renderBacktest() {
  const b = state.data.backtest;
  if (!b || !b.per_model) return;
  const L = b.labels;
  const pm = b.per_model[M()];
  let notice = b.revealed
    ? `Der reservierte Testzeitraum ist offengelegt: Die Ergebnisse seit dem ${esc(dateDe(b.holdout_start, true))} sind enthalten. Die Modelle dürfen nicht mehr anhand dieser Ergebnisse geändert werden.`
    : `Gezeigt werden die Ergebnisse vom ${esc(dateDe(b.start, true))} bis zum ${esc(dateDe(b.design_end, true))}. Der Zeitraum ab dem ${esc(dateDe(b.holdout_start, true))} ist als Testzeitraum reserviert: Er bleibt verborgen, bis die Modelle eingefroren sind, und wird dann ein einziges Mal für alle Modelle offengelegt (Parameter <code>holdout.revealed</code> in <code>config/protocol.yaml</code>).`;
  if (M() === "v2") notice += `<br><strong>V2 wurde entworfen, als die Ergebnisse von V1 für 2011–2020 bereits bekannt waren.</strong> Die Zahlen unten sind daher keine Validierung: Nur der reservierte Testzeitraum und danach die Beobachtung unter realen Bedingungen können das Modell beurteilen.`;
  if (M() === "v3") notice += `<br><strong>V3 wurde entworfen, als die Ergebnisse von V1 und V2 für 2011–2020 bereits bekannt waren</strong>; in diesem Zeitraum war geringe Volatilität der beste Faktor. Die Zahlen unten sind daher keine Validierung: Nur der reservierte Testzeitraum und danach die Beobachtung unter realen Bedingungen können das Modell beurteilen.`;
  const { note, note_fr } = state.data.meta.models[M()] || {};
  if (note) notice += note_fr ? `<br><strong>Hinweis zu diesem Modell (bisher nur auf Französisch):</strong> <span lang="fr">${esc(note)}</span>` : `<br><strong>${esc(note)}</strong>`;
  $("#holdout-notice").innerHTML = notice;
  $("#criteria-title").textContent = `Vor den Tests festgelegte Kriterien, ${mlabel()}`;
  $("#criteria").innerHTML = pm.criteria.map((c) => {
    const k = c.status === "réussi" ? "ok" : c.status === "échoué" ? "ko" : "na";
    const icon = k === "ok" ? "✓" : k === "ko" ? "✕" : "?";
    return `<li class="${k}"><span class="ic" aria-hidden="true">${icon}</span><span><span class="st">${esc(STATUT[c.status] || c.status)}</span>: ${esc(c.text)}<span class="dt">${esc(c.detail)}</span></span></li>`;
  }).join("");

  renderSuccess(pm.success, b.success_top_n);

  const opt = ["equal_weights", "trend_filter", "fixed_12m"];
  $("#variant-toggles").innerHTML = opt.map((v) => `<label><input type="checkbox" data-v="${v}"${extraVariants.has(v) ? " checked" : ""}> ${esc(L[v])}</label>`).join("");
  $$("#variant-toggles input").forEach((i) => i.addEventListener("change", () => { i.checked ? extraVariants.add(i.dataset.v) : extraVariants.delete(i.dataset.v); eq.draw(); }));
  const mk = (key, label, short, color, width) => ({ key, label, short, color, width,
    points: b.curves.filter((r) => isNum(r[key])).map((r) => [ts(r.date), r[key]]) });
  const eq = lineChart($("#equity-chart"), {
    label: "Wert eines investierten Dollars", log: true, endLabels: true,
    series: () => [
      ...b.models.filter((m) => !extraVariants.size || m === M())
        .map((m) => mk(m, L[m], mshort(m), MODEL_COLORS[m] || "--s8", m === M() ? 2.5 : 1.5)),
      mk("equal_weight", L.equal_weight, SERIE_COURTE.equal_weight, "--s3"),
      mk("sp500", L.sp500, SERIE_COURTE.sp500, "--s4"),
      ...[...extraVariants].map((v) => mk(`${M()}:${v}`, `${L[v]} (${mlabel()})`, SERIE_COURTE[v] || L[v], variantColor(v))),
    ],
    yFormat: (v) => NF2.format(v) + NB + "$", xFormat: isoDate,
  });
  lineChart($("#dd-chart"), {
    label: "Rückgang vom Höchststand", area: true, zero: 0, height: 180, endLabels: false, yMax: 0,
    series: () => [{ key: "dd", label: mlabel(), color: MODEL_COLORS[M()] || "--s1", points: pm.drawdown.map((r) => [ts(r.date), r.value]) }],
    yFormat: (v) => pct(v, 0), xFormat: isoDate,
  });
  $("#dd-title").textContent = `Rückgang vom Höchststand, ${mlabel()}`;

  const cols = [["cagr", "Jahresrendite", (v) => pct(v, 1)], ["excess_equal_weight", "Ggü. gleichgewichtet", (v) => pct(v, 1, true)],
    ["excess_sp500", "Ggü. S&P 500", (v) => pct(v, 1, true)], ["volatility", "Volatilität", (v) => pct(v, 1)],
    ["sharpe", "Sharpe", (v) => num(v, 2)], ["max_drawdown", "Max. Rückgang", (v) => pct(v, 1)],
    ["te_equal_weight", "Tracking Error", (v) => pct(v, 1)], ["turnover_per_year", "Umschlag / Jahr", (v) => pct(v, 0)],
    ["hit_rate", "Gewinnpositionen", (v) => pct(v, 0)]];
  const head = `<thead><tr><th>Strategie</th>${cols.map((c) => `<th class="num">${esc(c[1])}</th>`).join("")}</tr></thead>`;
  const row = (label, mm, cls = "") => `<tr class="${cls}"><td>${esc(label)}</td>${cols.map(([k, , f]) => {
    const v = mm?.[k]; const t = k.startsWith("excess") ? tone(v) : "";
    return `<td class="num ${t}">${f(v)}</td>`;
  }).join("")}</tr>`;
  const ref = pm.metrics.reference?.design || {};
  const benchRow = (key, label) => `<tr class="bench"><td>${esc(label)}</td><td class="num">${pct(ref["bench_cagr_" + key], 1)}</td>${cols.slice(1).map(() => '<td class="num">—</td>').join("")}</tr>`;
  const span = cols.length + 1;
  $("#metrics-title").textContent = `Ergebnisse im Entwicklungszeitraum, ${mlabel()}`;
  $("#metrics-table").innerHTML = head + "<tbody>" +
    b.models.map((m) => row(`${L[m]}, Referenz`, b.per_model[m].metrics.reference?.design, m === M() ? "ref" : "")).join("") +
    `<tr class="group"><td colspan="${span}">Varianten (${esc(mlabel())})</td></tr>` +
    b.variants.filter((v) => v !== "reference").map((v) => row(L[v], pm.metrics[v]?.design)).join("") +
    `<tr class="group"><td colspan="${span}">Robustheitstests (${esc(mlabel())})</td></tr>` +
    b.robustness.map((v) => row(L[v], pm.metrics[v]?.design)).join("") +
    `<tr class="group"><td colspan="${span}">Vergleichsindizes</td></tr>` +
    benchRow("equal_weight", L.equal_weight) + benchRow("sp500", L.sp500) + "</tbody>";

  const subs = (pm.metrics.reference?.subperiods || []).concat(b.revealed && pm.metrics.reference.holdout ? [{ ...pm.metrics.reference.holdout, _h: true }] : []);
  $("#sub-table").innerHTML = `<thead><tr><th>Zeitraum</th><th class="num">${esc(mlabel())}</th><th class="num">Gleichgewichtet</th><th class="num">S&amp;P 500</th><th class="num">Ggü. gleichgewichtet</th><th class="num">Max. Rückgang</th><th class="num">Schlechteste 12 Monate, relativ</th></tr></thead><tbody>${
    subs.map((s) => `<tr><td>${esc(dateDe(s.start))} bis ${esc(dateDe(s.end))}${s._h ? " (reserviert)" : ""}</td><td class="num">${pct(s.cagr)}</td><td class="num">${pct(s.bench_cagr_equal_weight)}</td>
    <td class="num">${pct(s.bench_cagr_sp500)}</td><td class="num ${tone(s.excess_equal_weight)}">${pct(s.excess_equal_weight, 1, true)}</td><td class="num">${pct(s.max_drawdown)}</td><td class="num">${pct(s.worst_12m_rel_equal_weight, 1, true)}</td></tr>`).join("")}</tbody>`;
  $("#yearly-table").innerHTML = `<thead><tr><th>Jahr</th>${b.models.map((m) => `<th class="num">${esc(L[m])}</th>`).join("")}<th class="num">Gleichgewichtet</th><th class="num">S&amp;P 500</th><th class="num">${esc(mshort())} ggü. gleichgewichtet</th></tr></thead><tbody>${
    b.yearly.map((y) => { const ex = isNum(y[M()]) && isNum(y.equal_weight) ? y[M()] - y.equal_weight : null;
      return `<tr><td>${y.year}</td>${b.models.map((m) => `<td class="num">${pct(y[m])}</td>`).join("")}<td class="num">${pct(y.equal_weight)}</td><td class="num">${pct(y.sp500)}</td><td class="num ${tone(ex)}">${pct(ex, 1, true)}</td></tr>`; }).join("")}</tbody>`;
  $("#bt-limits").innerHTML = `<p>Die Orders werden zum Schlusskurs des Handelstags nach jeder Überprüfung simuliert, mit ${NF2.format(b.cost_per_trade * 100)}${NB}% Kosten pro Transaktion und reinvestierten Dividenden, vor Steuern und Umtauschkosten. Unvollständige Jahre (das erste und das letzte) decken nur einen Teil des Jahres ab.</p>
    <p>Der Backtest enthält nur Unternehmen, für die Yahoo noch Kurse liefert: Übernommene oder insolvente Unternehmen fehlen, was die Ergebnisse beschönigt (siehe Reiter „Daten“). Bei rund fünfzehn Jahren Rückblick ist ein Unterschied von einigen Prozentpunkten pro Jahr statistisch nicht gesichert: Dieser Test dient vor allem dazu, ein untaugliches Modell zu erkennen.</p>`;
}

function renderSuccess(rows, topN) {
  const el = $("#success");
  if (!rows || !rows.length) { el.innerHTML = '<p class="empty-state">Unzureichende Historie für diese Messung.</p>'; return; }
  const qcell = (v) => {
    if (!isNum(v)) return '<td class="num">—</td>';
    const a = Math.min(Math.abs(v) / 0.08, 1);
    const col = v >= 0 ? css("--div-pos") : css("--div-neg");
    return `<td class="num" style="background:color-mix(in srgb, ${col} ${Math.round(a * 38)}%, transparent)">${pct(v, 1, true)}</td>`;
  };
  el.innerHTML = `<p class="prose">An jedem Monatsende werden alle zulässigen Titel nach ${esc(mlabel())} geordnet; ihre Rendite über den gewählten Horizont wird gemessen und mit dem gleichgewichteten Durchschnitt dieses Universums verglichen. Die <strong>Basisrate</strong> ist der Anteil der Titel, die diesen Durchschnitt schlagen: Eine Zufallsauswahl wäre genauso gut. Die Rangliste bringt nur dann etwas, wenn die ersten ${topN} besser abschneiden und der Abstand zwischen dem besten und dem schlechtesten Quintil positiv ist. Reine Rangliste, ohne Obergrenze pro Sektor und ohne Toleranzband.</p>
    <div class="table-wrap"><table class="data-table"><thead><tr><th>Horizont</th><th class="num">Basisrate</th><th class="num">Top ${topN}: Trefferquote</th><th class="num">Top ${topN}: mittlerer Abstand</th><th class="num">Monate mit Top ${topN} über Universum</th>
      <th class="num">Q1 (beste)</th><th class="num">Q2</th><th class="num">Q3</th><th class="num">Q4</th><th class="num">Q5</th><th class="num">Abstand Q1 − Q5</th><th class="num" title="Um die Überlappung der Zeitfenster bereinigt">t</th></tr></thead><tbody>${
    rows.map((r) => `<tr><td>${months(r.horizon)}</td><td class="num">${pct(r.base_rate, 1)}</td>
      <td class="num ${r.top_rate > r.base_rate ? "pos" : "neg"}">${pct(r.top_rate, 1)}</td><td class="num ${tone(r.top_excess)}">${pct(r.top_excess, 1, true)}</td>
      <td class="num">${pct(r.top_beats_universe_share, 0)}</td>${r.quintiles.map(qcell).join("")}
      <td class="num ${tone(r.spread)}">${pct(r.spread, 1, true)}</td><td class="num">${num(r.spread_t_overlap_adj, 1)}</td></tr>`).join("")}</tbody></table></div>
    <p class="reasons">${rows[0].n_months} Monatsenden gemessen. Ein t-Wert, dessen Betrag unter 2 liegt, bedeutet, dass sich der Abstand nicht vom Zufall unterscheiden lässt.</p>`;
}

// ---------------------------------------------------------------- facteurs
function icCell(v) {
  if (!isNum(v)) return '<td class="num">—</td>';
  const a = Math.min(Math.abs(v) / 0.15, 1);
  const col = v >= 0 ? css("--div-pos") : css("--div-neg");
  return `<td class="num" style="background:color-mix(in srgb, ${col} ${Math.round(a * 38)}%, transparent)">${sign(NF3.format(v))}</td>`;
}
function renderFactors() {
  const f = state.data.factors;
  if (!f || !f.summary.length) { $("#ic-table").innerHTML = '<tbody><tr><td class="empty-state">Unzureichende Historie für diese Analyse.</td></tr></tbody>'; return; }
  const L = f.labels, H = f.horizons, keys = (f.order || []).filter((k) => f.summary.some((r) => r.factor === k));
  const get = (k, h) => f.summary.find((r) => r.factor === k && r.horizon === h);
  $("#ic-table").innerHTML = `<thead><tr><th>Faktor</th>${H.map((h) => `<th class="num">${months(h)}</th>`).join("")}<th class="num" title="t-Statistik über 12 Monate, um die Überlappung der Zeitfenster bereinigt">t über 12 Monate</th><th class="num">Positive Monate (12 Monate)</th></tr></thead><tbody>${
    keys.map((k) => { const r12 = get(k, 12);
      return `<tr${k.startsWith("composite") ? ' class="ref"' : ""}><td>${esc(L[k])}</td>${H.map((h) => icCell(get(k, h)?.mean_ic)).join("")}
      <td class="num">${num(r12?.t_overlap_adj, 1)}</td><td class="num">${pct(r12?.pct_positive, 0)}</td></tr>`; }).join("")}</tbody>`;
  const colors = { growth: "--s1", earnings: "--s2", momentum: "--s3", quality: "--s4", value: "--s5", risk: "--s6", buyback: "--s7", risk_sec: "--s8" };
  lineChart($("#decay-chart"), {
    label: "Mittlere Korrelation nach Horizont", zero: 0, endLabels: false,
    series: () => keys.filter((k) => colors[k]).map((k) => ({ key: k, label: L[k], color: colors[k],
      points: f.decay.filter((r) => r.factor === k).flatMap((r) => H.map((h) => [h, r[String(h)]])).filter((p) => isNum(p[1])) })),
    yFormat: (v) => sign(NF2.format(v)), tipFormat: (v) => sign(NF3.format(v)), xFormat: (x) => months(x),
    xTicks: () => H.map((h) => [h, `${h}${NB}M.`]),
  });
  $("#ic-year-table").innerHTML = `<thead><tr><th>Jahr</th>${keys.map((k) => `<th class="num">${esc(L[k])}</th>`).join("")}</tr></thead><tbody>${
    f.by_year.map((y) => `<tr><td>${y.year}</td>${keys.map((k) => icCell(y[k])).join("")}</tr>`).join("")}</tbody>`;
}

// ---------------------------------------------------------------- données
function renderAudit() {
  const a = state.data.audit, m = state.data.meta;
  if (!a) return;
  const st = a.status || {};
  const dateHeure = (s) => new Date(s).toLocaleString("de-DE", { day: "2-digit", month: "2-digit", year: "numeric", hour: "2-digit", minute: "2-digit" }) + NB + "Uhr";
  const facts = [
    ["Letzter Handelstag", dateDe(m.price_last_date, true)],
    ["Berechnung", dateHeure(m.generated_at)],
    ["SEC-Daten abgerufen am", st.sec_refreshed_at ? dateHeure(st.sec_refreshed_at) : "—"],
    ["Aktuelle Zusammensetzung", m.constituents_source === "wikipedia" ? "Wikipedia" : "fja05680/sp500 (Wikipedia nicht verfügbar)"],
    ["Historische Zusammensetzung", `fja05680/sp500, Stand ${dateDe(m.history_last_date, true)}`],
    ["Kurse", st.prices ? `${st.prices.downloaded} von ${st.prices.requested} angeforderten Kursreihen` : "—"],
    ["Beibehaltene ältere Reihen", st.prices?.stale?.length ? st.prices.stale.join(", ") : "keine"],
    ["SEC-Meldungen", st.sec ? `${plural(st.sec.submissions_ok, "Unternehmen", "Unternehmen")} abgerufen, ${plural(st.sec.facts_updated, "Abschlussdatensatz", "Abschlussdatensätze")} aktualisiert, ${st.sec.errors} Fehler` : "—"],
    ["Bei der SEC ausstehende Berichte", isNum(st.filings_pending_xbrl) ? `${st.filings_pending_xbrl} Unternehmen (eingereicht, aber noch nicht in den XBRL-Daten)` : "—"],
  ];
  $("#sources").innerHTML = facts.map(([k, v]) => `<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`).join("") +
    (m.warnings?.length ? `<dt>Warnungen</dt><dd class="flags">${m.warnings.map(esc).join("<br>")}</dd>` : "");
  const u = a.backtest_universe;
  const share = u.former_members ? u.former_without_prices / u.members_since_start : 0;
  $("#survivorship").innerHTML = `<div class="stat-row">
      <div class="stat"><div class="n">${u.members_since_start}</div><div class="l">Mitglieder seit dem ${esc(dateDe(u.start))}</div></div>
      <div class="stat"><div class="n">${u.former_members}</div><div class="l">haben den Index verlassen</div></div>
      <div class="stat"><div class="n">${u.former_without_prices}</div><div class="l">ohne verfügbare Kurse</div></div>
      <div class="stat"><div class="n">${pct(share, 0)}</div><div class="l">des Universums fehlen im Backtest</div></div></div>
    <p class="prose">Ehemalige Mitglieder ohne Kurse sind vor allem übernommene, fusionierte oder insolvente Unternehmen. Ihr Fehlen verzerrt den Backtest nach oben, da auch die Insolvenzen darunter sind. Die ${u.former_still_quoted + u.former_quotes_ended} ehemaligen Mitglieder, deren Kurse verfügbar sind (meist, weil sie weiterhin notiert sind), sind enthalten.${u.reused_symbols_dropped.length ? ` ${u.reused_symbols_dropped.length} Symbole, die inzwischen einem anderen Unternehmen zugeteilt sind, wurden ausgeschlossen.` : ""}</p>
    ${u.former_without_prices_list.length ? `<details><summary>Die ${u.former_without_prices} ehemaligen Mitglieder ohne Kurse anzeigen</summary><p class="ticker-list">${esc(u.former_without_prices_list.join(" "))}</p></details>` : ""}
    ${u.without_cik.length ? `<details><summary>${u.without_cik.length} Titel ohne SEC-Kennung</summary><p class="ticker-list">${esc(u.without_cik.join(" "))}</p></details>` : ""}`;
  lineChart($("#elig-chart"), {
    label: "Anzahl der zulässigen Titel", height: 180, endLabels: false,
    series: () => [{ key: "e", label: "Zulässige Titel", color: "--s1", points: a.eligible_over_time.map((r) => [ts(r.date), r.eligible]) }],
    yFormat: (v) => NF0.format(v), xFormat: isoDate,
  });
  const et = Object.entries(a.eligibility_today);
  $("#elig-today").innerHTML = `<div class="stat-row"><div class="stat"><div class="n">${a.eligible_today}</div><div class="l">zulässige Titel (${esc(mlabel(m.default_model))})</div></div></div>` +
    (et.length ? `<p class="reasons">Ausschlussgründe der übrigen Mitglieder:</p>` + et.map(([k, v]) => `<div class="hbar"><span class="lab">${esc(k)}</span><span class="track"><span class="fill" style="width:${Math.min(100, (v / m.counts.members) * 400)}%"></span></span><span class="v">${v}</span></div>`).join("") : "");
  const cov = a.sec_coverage.metric_coverage;
  $("#coverage").innerHTML = Object.entries(cov).map(([k, v]) => `<div class="hbar"><span class="lab">${esc(m.metric_labels[k])}</span><span class="track"><span class="fill" style="width:${v * 100}%"></span></span><span class="v">${Math.round(v * 100)}</span></div>`).join("") +
    '<p class="reasons">Anteil der Mitglieder ohne Finanzwesen und Immobilien, für die sich die Kennzahl berechnen lässt, in %.</p>';
  const fl = Object.entries(a.flags || {});
  $("#flags").innerHTML = fl.length ? fl.map(([k, v]) => `<div class="review"><span class="d">${v}</span> <span class="l">${esc(k)}</span></div>`).join("") : '<p class="reasons">Keine.</p>';
}

function renderMethod() {
  const m = state.data.meta;
  const byF = {};
  Object.keys(m.metric_labels).forEach((k) => { (byF[m.metric_factor[k]] ||= []).push(k); });
  const ms = Object.keys(m.models);
  $("#method-metrics").innerHTML = `<thead><tr><th>Faktor</th>${ms.map((x) => `<th class="num">${esc(m.models[x].label)}</th>`).join("")}<th>Kennzahlen</th></tr></thead><tbody>${
    m.factors.map((f) => `<tr><td>${esc(m.factor_labels[f])}</td>${ms.map((x) => `<td class="num">${m.models[x].weights[f] > 0 ? NF0.format(m.models[x].weights[f] * 100) + NB + "%" : "—"}</td>`).join("")}
      <td>${byF[f].map((k) => esc(m.metric_labels[k]) + (m.metric_direction[k] < 0 ? " (niedriger = besser)" : "")).join("<br>")}</td></tr>`).join("")}</tbody>`;
}

// ---------------------------------------------------------------- démarrage
async function main() {
  initTheme();
  try {
    await load();
  } catch (e) {
    $("#freshness").textContent = "";
    $("#board").innerHTML = '<div class="tile empty">Die Daten wurden noch nicht erzeugt oder liegen in einem alten Format vor. Sie folgen mit der nächsten Aktualisierung.</div>';
    return;
  }
  renderHeader();
  initModel();
  initRanking();
  initDrawer();
  initTabs();
  applyModel();
  renderFactors();
  renderAudit();
  renderMethod();
  redrawCharts();
}
main();
