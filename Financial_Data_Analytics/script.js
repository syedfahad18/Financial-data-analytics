// The page only draws results. All calculations come from /api/analyze (Python + NumPy).
const $ = (id) => document.getElementById(id);
const state = { data: null, ticker: null, rows: [], sortKey: "date", sortDir: "asc", page: 0 };
const COLORS = ["#0f766e", "#b45309", "#2557a7", "#9d2b6b", "#5a6b82"];
const PAGE_SIZE = 20;
const fmt = (n, d = 2) => Number(n).toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });
const signed = (n) => `<span class="${n >= 0 ? "pos" : "neg"}">${n >= 0 ? "+" : ""}${fmt(n)}%</span>`;
const esc = (t) => String(t).replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));

async function load() {
  const status = $("status");
  status.className = "wrap status";
  status.textContent = "Running Python analysis…";
  try {
    const res = await fetch("/api/analyze");
    const json = await res.json();
    if (!res.ok) throw new Error(json.error || `Request failed (${res.status})`);
    state.data = json;
    state.ticker = Object.keys(json.assets)[0];
    state.rows = json.rows;
    status.className = "wrap status done";
    renderAll();
  } catch (err) {
    status.className = "wrap status error";
    status.innerHTML = `Could not get results from the Python API: ${esc(err.message)}. If you opened the file directly, run <code>python main.py serve</code> instead. <button id="retry">Try again</button>`;
    $("retry").onclick = load;
  }
}

function renderAll() {
  renderHero(); renderNumpy(); renderTabs(); renderDashboard(); renderCharts();
  renderTable(); renderCode(0); renderInsights();
}

function renderHero() {
  const { meta, assets } = state.data;
  $("dataKind").textContent = meta.data_kind;
  $("heroStats").innerHTML = [["Records", meta.records], ["Assets", meta.assets], ["Trading days", meta.days], ["Period", new Date(meta.start).toLocaleString("en-US",{month:"short",timeZone:"UTC"}) + "–" + new Date(meta.end).toLocaleString("en-US",{month:"short",year:"numeric",timeZone:"UTC"})]]
    .map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join("");
  $("tape").innerHTML = Object.entries(assets).map(([t, a]) => {
    const r = a.metrics.total_return;
    return `<div><span><b>${t}</b><small>${a.name}</small></span><span class="${r >= 0 ? "pos" : "neg"}">${r >= 0 ? "+" : ""}${fmt(r)}%</span></div>`;
  }).join("");
}

function renderNumpy() {
  const { numpy_examples: ex, meta } = state.data;
  $("numpySub").textContent = `Run on ${meta.example_asset} data with NumPy ${meta.numpy_version}. "close" is the closing price array, "returns" the daily percentage returns.`;
  $("fnGrid").innerHTML = ex.map((e) => `<article><h3>${esc(e.name)}</h3><p class="purpose">${esc(e.purpose)}</p>
    <pre><code>${esc(e.code)}</code></pre><div class="out">${esc(e.output)}</div><p class="why">${esc(e.explanation)}</p></article>`).join("");
}

function renderTabs() {
  const html = Object.keys(state.data.assets).map((t) => `<button role="tab" data-t="${t}" aria-selected="${t === state.ticker}">${t}</button>`).join("");
  ["tabsDash", "tabsChart"].forEach((id) => {
    $(id).innerHTML = html;
    $(id).onclick = (e) => {
      if (e.target.dataset.t) { state.ticker = e.target.dataset.t; renderTabs(); renderDashboard(); renderCharts(true); }
    };
  });
}

function renderDashboard() {
  const a = state.data.assets[state.ticker], s = a.stats, m = a.metrics;
  const kpi = (label, value, note = "") => `<div class="kpi"><span>${label}</span><strong>${value}</strong><small>${note}</small></div>`;
  $("kpis").innerHTML = [
    kpi("Average price", fmt(s.mean), `Median ${fmt(s.median)}`),
    kpi("Highest price", fmt(s.max), s.max_date),
    kpi("Lowest price", fmt(s.min), s.min_date),
    kpi("Total return", signed(m.total_return), `${a.dates[0]} to ${a.dates.at(-1)}`),
    kpi("Avg daily return", signed(m.avg_daily_return), `${m.big_drops} days below -2%`),
    kpi("Volatility (daily)", `${fmt(m.volatility_daily, 3)}%`, `${fmt(m.volatility_annual)}% annualised`),
    kpi("Std deviation / variance", `${fmt(s.std)}`, `Variance ${fmt(s.variance)}`),
    kpi("Risk indicator", `<span class="risk ${m.risk}">${m.risk}</span>`, `Max drawdown ${fmt(m.max_drawdown)}%`),
  ].join("");
  $("pcts").innerHTML = Object.entries(s.percentiles).map(([k, v]) => `<div><span>${k.replace("p", "")}th percentile</span><strong>${fmt(v)}</strong></div>`).join("");
  const c = state.data.cleaning;
  $("cleaning").innerHTML = [["Rows loaded", c.rows_loaded], ["Duplicates removed", c.duplicates_removed], ["Missing values filled", c.missing_filled], ["Clean rows", c.rows_clean]]
    .map(([k, v]) => `<div><span>${k}</span><strong>${v}</strong></div>`).join("");
}

/* ---------- SVG charts ---------- */
const W = 640, H = 280, P = { l: 46, r: 12, t: 12, b: 28 };
function scale(min, max, a, b) { return (v) => a + ((v - min) / (max - min || 1)) * (b - a); }
function axes(min, max, labels, step) {
  const y = scale(min, max, H - P.b, P.t);
  let out = "";
  for (let i = 0; i <= 4; i++) {
    const v = min + ((max - min) * i) / 4;
    out += `<line x1="${P.l}" x2="${W - P.r}" y1="${y(v)}" y2="${y(v)}" stroke="#e3e8f0"/><text x="${P.l - 6}" y="${y(v) + 4}" text-anchor="end">${fmt(v, max - min < 10 ? 1 : 0)}</text>`;
  }
  labels.forEach((t, i) => { if (i % step === 0) out += `<text x="${P.l + ((W - P.l - P.r) * i) / (labels.length - 1 || 1)}" y="${H - 8}" text-anchor="middle">${t.slice(5)}</text>`; });
  return { out, y };
}
const svg = (inner) => `<svg viewBox="0 0 ${W} ${H}" role="img">${inner}</svg>`;

function lineChart(series, labels) {
  const all = series.flatMap((s) => s.values), min = Math.min(...all), max = Math.max(...all);
  const { out, y } = axes(min, max, labels, Math.ceil(labels.length / 6));
  const x = (i) => P.l + ((W - P.l - P.r) * i) / (labels.length - 1);
  const lines = series.map((s) => `<polyline fill="none" stroke="${s.color}" stroke-width="2" points="${s.values.map((v, i) => `${x(i)},${y(v)}`).join(" ")}"/>`).join("");
  return svg(out + lines);
}

function barChart(values, labels, color, zero = true) {
  const min = Math.min(0, ...values), max = Math.max(0, ...values);
  const { out, y } = axes(min, max, [], 1);
  const slot = (W - P.l - P.r) / values.length, bw = Math.max(1.5, slot * 0.7);
  const bars = values.map((v, i) => {
    const top = y(Math.max(v, 0)), h = Math.abs(y(v) - y(0));
    const fill = zero ? (v >= 0 ? "#0f766e" : "#b42318") : color;
    return `<rect x="${P.l + i * slot + (slot - bw) / 2}" y="${top}" width="${bw}" height="${Math.max(h, 1)}" fill="${fill}"><title>${labels[i]}: ${fmt(v)}</title></rect>`;
  }).join("");
  const ticks = labels.length <= 12 ? labels.map((t, i) => `<text x="${P.l + i * slot + slot / 2}" y="${H - 8}" text-anchor="middle">${t}</text>`).join("") : "";
  return svg(out + bars + ticks + `<line x1="${P.l}" x2="${W - P.r}" y1="${y(0)}" y2="${y(0)}" stroke="#8fa0b8"/>`);
}

function renderCharts(onlyAsset) {
  const { assets, correlation, comparison } = state.data, a = assets[state.ticker];
  $("capReturns").textContent = `${state.ticker} daily returns (%)`;
  $("capDist").textContent = `${state.ticker} distribution of daily returns`;
  $("cReturns").innerHTML = barChart(a.returns, a.dates.slice(1), null, true);
  const h = a.histogram, mids = h.counts.map((_, i) => ((h.edges[i] + h.edges[i + 1]) / 2).toFixed(1));
  $("cDist").innerHTML = barChart(h.counts, mids, "#2557a7", false);
  if (onlyAsset) return;

  const tickers = Object.keys(assets);
  $("cPrice").innerHTML = lineChart(tickers.map((t, i) => ({ color: COLORS[i % 5], values: assets[t].close.map((c) => (c / assets[t].close[0]) * 100) })), a.dates);
  $("legend").innerHTML = tickers.map((t, i) => `<span><i style="background:${COLORS[i % 5]}"></i>${t}</span>`).join("");
  const order = comparison.ranking;
  $("cTotal").innerHTML = barChart(order.map((t) => assets[t].metrics.total_return), order, null, true);
  const byRisk = [...tickers].sort((x, y) => assets[x].metrics.volatility_daily - assets[y].metrics.volatility_daily);
  $("cRisk").innerHTML = barChart(byRisk.map((t) => assets[t].metrics.volatility_daily), byRisk, "#b45309", false);

  const head = `<tr><th></th>${correlation.tickers.map((t) => `<th>${t}</th>`).join("")}</tr>`;
  const body = correlation.matrix.map((row, i) => `<tr><th>${correlation.tickers[i]}</th>${row.map((v) => {
    const alpha = Math.abs(v).toFixed(2), bg = v >= 0 ? `rgba(15,118,110,${alpha})` : `rgba(180,35,24,${alpha})`;
    return `<td style="background:${bg};color:${Math.abs(v) > 0.55 ? "#fff" : "#0b1f3a"}">${v.toFixed(2)}</td>`;
  }).join("")}</tr>`).join("");
  $("cCorr").innerHTML = `<table class="heat" style="min-width:0">${head}${body}</table>`;
}

/* ---------- dataset explorer ---------- */
const COLS = [["ticker", "Ticker"], ["asset", "Asset"], ["date", "Date"], ["open", "Open"], ["close", "Close"], ["high", "High"], ["low", "Low"], ["volume", "Volume"]];
function renderTable() {
  $("assetFilter").innerHTML += Object.keys(state.data.assets).map((t) => `<option>${t}</option>`).join("");
  $("thead").innerHTML = COLS.map(([k, l]) => `<th data-k="${k}" tabindex="0" aria-sort="none">${l}</th>`).join("");
  const sort = (k) => { state.sortDir = state.sortKey === k && state.sortDir === "asc" ? "desc" : "asc"; state.sortKey = k; state.page = 0; drawRows(); };
  $("thead").onclick = (e) => e.target.dataset.k && sort(e.target.dataset.k);
  $("thead").onkeydown = (e) => e.key === "Enter" && e.target.dataset.k && sort(e.target.dataset.k);
  $("q").oninput = $("assetFilter").onchange = () => { state.page = 0; drawRows(); };
  $("prev").onclick = () => { state.page--; drawRows(); };
  $("next").onclick = () => { state.page++; drawRows(); };
  drawRows();
}
function drawRows() {
  const q = $("q").value.trim().toLowerCase(), f = $("assetFilter").value, k = state.sortKey, dir = state.sortDir === "asc" ? 1 : -1;
  const rows = state.rows.filter((r) => (!f || r.ticker === f) && (!q || `${r.ticker} ${r.asset} ${r.date}`.toLowerCase().includes(q)))
    .sort((a, b) => (a[k] > b[k] ? 1 : a[k] < b[k] ? -1 : 0) * dir);
  const pages = Math.max(1, Math.ceil(rows.length / PAGE_SIZE));
  state.page = Math.min(state.page, pages - 1);
  const slice = rows.slice(state.page * PAGE_SIZE, (state.page + 1) * PAGE_SIZE);
  $("tbody").innerHTML = slice.length ? slice.map((r) => `<tr><td>${r.ticker}</td><td>${esc(r.asset)}</td><td>${r.date}</td><td>${fmt(r.open)}</td><td>${fmt(r.close)}</td><td>${fmt(r.high)}</td><td>${fmt(r.low)}</td><td>${r.volume.toLocaleString("en-US")}</td></tr>`).join("")
    : `<tr><td colspan="8">No rows match. Clear the search or choose All assets.</td></tr>`;
  document.querySelectorAll("#thead th").forEach((th) => th.setAttribute("aria-sort", th.dataset.k === k ? (dir === 1 ? "ascending" : "descending") : "none"));
  $("rowCount").textContent = `${rows.length} of ${state.rows.length} rows`;
  $("pageInfo").textContent = `Page ${state.page + 1} of ${pages}`;
  $("prev").disabled = state.page === 0; $("next").disabled = state.page >= pages - 1;
}

/* ---------- code showcase ---------- */
function highlight(code) {
  const kw = /\b(def|return|import|from|for|in|if|else|elif|try|except|with|as|not|and|or|None|True|False|raise|lambda)\b/;
  const re = new RegExp(`(#.*$)|("""[\\s\\S]*?"""|"[^"\\n]*"|'[^'\\n]*')|(${kw.source})|(\\b\\d+\\.?\\d*\\b)|(\\bnp\\.\\w+)`, "gm");
  let out = "", last = 0, m;
  while ((m = re.exec(code))) {
    out += esc(code.slice(last, m.index));
    const cls = m[1] ? "c" : m[2] ? "s" : m[3] ? "k" : /^\d/.test(m[0]) ? "n" : "f";
    out += `<span class="tok-${cls}">${esc(m[0])}</span>`;
    last = m.index + m[0].length;
  }
  return out + esc(code.slice(last));
}
function renderCode(i) {
  const files = state.data.sources, f = files[i];
  $("fileTabs").innerHTML = files.map((s, n) => `<button role="tab" data-i="${n}" aria-selected="${n === i}">${s.file}</button>`).join("");
  $("fileTabs").onclick = (e) => e.target.dataset.i && renderCode(Number(e.target.dataset.i));
  $("codeView").innerHTML = highlight(f.code);
  $("fnList").innerHTML = f.functions.map((fn) => `<li><code>${fn.name}()</code><span>${esc(fn.doc.split("\n")[0])}</span></li>`).join("") +
    `<li><span>Result when run</span><div class="result">${esc(f.result)}</div></li>`;
}

function renderInsights() {
  const { insights, meta } = state.data;
  $("insightList").innerHTML = insights.map((t) => `<li>${esc(t)}</li>`).join("");
  $("conclusion").textContent = `These findings come from ${meta.records} records of sample data covering ${meta.days} trading days. They show how the analysis works. They say nothing about real markets.`;
}

$("menuBtn").onclick = () => { const open = $("nav").classList.toggle("open"); $("menuBtn").setAttribute("aria-expanded", open); };
$("nav").onclick = () => $("nav").classList.remove("open");
load();
