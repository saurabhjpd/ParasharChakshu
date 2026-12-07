"""Bilingual (en/hi) single-page UI for Parashar Chakshu (FR-701..710)."""

from __future__ import annotations

UI_HTML = """<!doctype html>
<html lang="hi">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>पराशर चक्षु — Parashar Chakshu</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;600;700&display=swap" rel="stylesheet" />
  <style>
    :root {
      --bg: #0f172a; --card: #1e293b; --ink: #f8fafc; --muted: #94a3b8;
      --accent: #f59e0b; --border: #334155; --ok: #22c55e; --warn: #eab308; --err: #ef4444;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0; font-family: "Noto Sans Devanagari", "Nirmala UI", "Mangal", system-ui, -apple-system, sans-serif;
      background: var(--bg); color: var(--ink); line-height: 1.5;
    }
    header {
      display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap;
      padding: 14px 24px; border-bottom: 1px solid var(--border); background: #0b1220;
    }
    h1 { margin: 0; font-size: 1.2rem; color: var(--accent); }
    h2, h3 { margin: 12px 0 8px; font-size: 1rem; }
    .hdr-actions { display: flex; gap: 8px; align-items: center; }
    .wrap { max-width: 1280px; margin: 0 auto; padding: 20px; display: grid; grid-template-columns: 350px 1fr; gap: 20px; }
    @media (max-width: 920px) { .wrap { grid-template-columns: 1fr; } }
    .card { background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 16px; }
    label { display: block; font-size: 0.8rem; color: var(--muted); margin: 10px 0 4px; }
    input, select, button {
      width: 100%; padding: 8px 10px; border-radius: 6px; border: 1px solid var(--border);
      background: #0f172a; color: var(--ink); font-size: 0.9rem;
    }
    input[type="checkbox"] { width: auto; margin-right: 6px; vertical-align: middle; }
    .chk-row { display: flex; align-items: center; gap: 6px; margin-top: 10px; font-size: 0.85rem; color: var(--muted); }
    .chk-row label { margin: 0; display: inline; cursor: pointer; }
    button { background: var(--accent); color: #0f172a; font-weight: 600; border: none; cursor: pointer; margin-top: 12px; }
    button:hover { filter: brightness(1.06); }
    button.secondary { background: #334155; color: var(--ink); margin-top: 8px; }
    button:focus-visible, input:focus-visible, select:focus-visible, [tabindex]:focus-visible {
      outline: 2px solid var(--accent); outline-offset: 2px;
    }
    .row { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
    .btn-row { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-top: 8px; }
    .btn-row button { margin-top: 0; }
    .tabs { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 12px; }
    .tab { width: auto; margin: 0; padding: 6px 12px; background: #0f172a; color: var(--muted); border: 1px solid var(--border); }
    .tab.active { background: var(--accent); color: #0f172a; border-color: var(--accent); }
    table { width: 100%; border-collapse: collapse; font-size: 0.85rem; }
    th, td { text-align: left; padding: 6px 8px; border-bottom: 1px solid var(--border); }
    th { color: var(--muted); font-weight: 600; }
    tr.clickable { cursor: pointer; }
    tr.clickable:hover, tr.clickable.selected { background: rgba(245, 158, 11, 0.14); }
    .chart-grid { display: grid; grid-template-columns: minmax(280px, 440px) 1fr; gap: 16px; align-items: start; }
    @media (max-width: 1080px) { .chart-grid { grid-template-columns: 1fr; } }
    .svg-box { background: #fff; color: #0f172a; border-radius: 8px; padding: 12px; width: 100%; max-width: 440px; margin: 0 auto; }
    .svg-box svg { display: block; width: 100%; height: auto; }
    .legend {
      margin-top: 10px; padding: 8px 10px; border: 1px solid var(--border); border-radius: 6px;
      font-size: 0.8rem; color: var(--muted); display: flex; flex-wrap: wrap; gap: 10px;
    }
    .legend strong { color: var(--ink); }
    .badge { display: inline-block; padding: 2px 7px; border-radius: 4px; font-size: 0.75rem; background: #334155; margin-right: 4px; }
    .badge.ok { background: #14532d; color: #bbf7d0; }
    .badge.warn { background: #713f12; color: #fef08a; }
    .badge.err { background: #7f1d1d; color: #fecaca; }
    .places { position: relative; }
    .place-list { position: absolute; z-index: 10; width: 100%; background: #0f172a; border: 1px solid var(--border); border-radius: 6px; max-height: 180px; overflow: auto; }
    .place-item { padding: 7px 10px; cursor: pointer; font-size: 0.85rem; border-bottom: 1px solid var(--border); }
    .place-item:hover { background: #334155; }
    .muted { color: var(--muted); font-size: 0.82rem; }
    .error-box { margin-top: 8px; padding: 8px 10px; border-radius: 6px; background: #450a0a; border: 1px solid var(--err); color: #fecaca; font-size: 0.82rem; }
    .rule-card { margin: 8px 0; padding: 10px; border: 1px solid var(--border); border-radius: 6px; }
    .dasha-sub { margin-top: 12px; padding-left: 10px; border-left: 2px solid var(--accent); }

    @media print {
      @page { size: auto; margin: 12mm; }
      body { background: #fff; color: #000; }
      header .hdr-actions, .sidebar, .tabs, .btn-row, #status, #error-box { display: none !important; }
      .wrap { display: block; padding: 0; }
      .card { background: #fff; border: 1px solid #000; color: #000; }
      .chart-grid { display: block; }
      .svg-box { border: 1px solid #000; max-width: none; width: 130mm; margin: 0 auto 10mm; }
      .svg-box svg { width: 130mm; height: 130mm; color: #000; }
      .legend, th, td { color: #000; border-color: #000; }
      .legend strong, .muted { color: #000; }
    }
  </style>
</head>
<body>
<header>
  <h1 id="app-title">Parashar Chakshu — Bilingual Kundali Engine</h1>
  <div class="hdr-actions">
    <select id="display-zone" aria-label="Display Timezone" onchange="renderAll()" style="width:auto;padding:5px 8px;font-size:0.82rem;">
      <option value="Asia/Kolkata" selected>IST (Asia/Kolkata)</option>
      <option value="UTC">UTC</option>
      <option value="LOCAL">Birth Zone</option>
    </select>
    <button id="digit-btn" class="tab" type="button" onclick="toggleDigits()" aria-pressed="true">अंक: ०-९</button>
    <button id="lang-btn" class="tab active" type="button" onclick="toggleLang()" aria-pressed="true">EN / हिन्दी</button>
  </div>
</header>

<div class="wrap">
  <aside class="card sidebar" aria-label="Birth Details">
    <div class="places">
      <label id="lbl-place" for="place-q">Place Search (Offline Gazetteer)</label>
      <input id="place-q" value="New Delhi, IN" placeholder="Delhi, Mumbai, London..." oninput="searchPlaces(this.value)" autocomplete="off" />
      <div id="place-list" class="place-list" style="display:none;" role="listbox"></div>
    </div>
    <label id="lbl-local" for="local">Birth Date &amp; Time (Local)</label>
    <input id="local" type="datetime-local" value="1990-01-01T12:00" />
    <div class="row">
      <div><label id="lbl-lat" for="lat">Latitude</label><input id="lat" type="number" step="0.0001" value="28.6139" /></div>
      <div><label id="lbl-lon" for="lon">Longitude</label><input id="lon" type="number" step="0.0001" value="77.2090" /></div>
    </div>
    <label id="lbl-zone" for="zone">Timezone (IANA)</label>
    <input id="zone" value="Asia/Kolkata" />
    <div class="row">
      <div>
        <label id="lbl-ay" for="ayanamsa">Ayanamsa</label>
        <select id="ayanamsa">
          <option value="LAHIRI">LAHIRI</option>
          <option value="RAMAN">RAMAN</option>
          <option value="KP">KP</option>
          <option value="FAGAN_BRADLEY">FAGAN_BRADLEY</option>
          <option value="TRUE_CHITRAPAKSHA">TRUE_CHITRAPAKSHA</option>
        </select>
      </div>
      <div>
        <label id="lbl-bhava" for="bhava">Bhava System</label>
        <select id="bhava">
          <option value="SRIPATI">SRIPATI</option>
          <option value="EQUAL">EQUAL</option>
          <option value="PLACIDUS">PLACIDUS</option>
        </select>
      </div>
    </div>
    <div class="row">
      <div>
        <label id="lbl-node" for="node">Node</label>
        <select id="node">
          <option value="MEAN">MEAN</option>
          <option value="TRUE">TRUE</option>
        </select>
      </div>
      <div>
        <label id="lbl-year" for="year-length">Dasha Year</label>
        <select id="year-length">
          <option value="365.25">365.25</option>
          <option value="365.2425">365.2425</option>
          <option value="360">360</option>
        </select>
      </div>
    </div>
    <div class="row">
      <div>
        <label id="lbl-fold" for="fold">DST Fold</label>
        <select id="fold">
          <option value="">Auto</option>
          <option value="first">first</option>
          <option value="second">second</option>
        </select>
      </div>
      <div class="chk-row" style="padding-top:22px;">
        <input id="use-lmt" type="checkbox" />
        <label id="lbl-lmt" for="use-lmt">Use LMT</label>
      </div>
    </div>
    <div class="row">
      <div>
        <label id="lbl-name" for="name">Name (Validation only, never stored)</label>
        <input id="name" value="Sample Reference" placeholder="Optional" />
      </div>
      <div>
        <label id="lbl-gender" for="gender">Gender</label>
        <select id="gender">
          <option value="M">पुरुष (Male)</option>
          <option value="F">महिला (Female)</option>
          <option value="O" selected>अन्य / निर्दिष्ट नहीं</option>
        </select>
      </div>
    </div>
    <div class="row">
      <div>
        <label for="father-name">Father's Name / पिता का नाम</label>
        <input id="father-name" value="" placeholder="Optional" />
      </div>
      <div>
        <label for="mother-name">Mother's Name / माता का नाम</label>
        <input id="mother-name" value="" placeholder="Optional" />
      </div>
    </div>
    <div class="row">
      <div>
        <label for="place-name">Birth Place / जन्म स्थान</label>
        <input id="place-name" value="New Delhi, India" placeholder="City, Country" />
      </div>
      <div>
        <label for="gotra">Gotra / गोत्र</label>
        <input id="gotra" value="" placeholder="Optional" />
      </div>
    </div>
    <button id="btn-gen" type="button" onclick="computeAll()">Compute Kundali</button>
    <div class="btn-row">
      <button id="btn-pdf" class="secondary" type="button" onclick="downloadPdf()">Download PDF</button>
      <button id="btn-print" class="secondary" type="button" onclick="window.print()">Print Chart</button>
    </div>
    <p id="status" class="muted" aria-live="polite"></p>
    <div id="error-box" class="error-box" style="display:none;" role="alert"></div>
  </aside>

  <main class="card">
    <div class="tabs" role="tablist">
      <button class="tab active" role="tab" aria-selected="true" onclick="showTab('charts', this)" id="t-charts">Charts</button>
      <button class="tab" role="tab" aria-selected="false" onclick="showTab('planets', this)" id="t-planets">Planets &amp; Dasha</button>
      <button class="tab" role="tab" aria-selected="false" onclick="showTab('panchang', this)" id="t-panchang">Panchang &amp; Avakhada</button>
      <button class="tab" role="tab" aria-selected="false" onclick="showTab('uncertainty', this)" id="t-uncertainty">Time Uncertainty</button>
      <button class="tab" role="tab" aria-selected="false" onclick="showTab('kb', this)" id="t-kb">Knowledge Bank</button>
      <button class="tab" role="tab" aria-selected="false" onclick="showTab('profile', this)" id="t-profile">Life Profile</button>
      <button class="tab" role="tab" aria-selected="false" onclick="showTab('forecast', this)" id="t-forecast">Forecast (1 yr)</button>
      <button class="tab" role="tab" aria-selected="false" onclick="showTab('ask', this)" id="t-ask">Ask &amp; Decide</button>
      <button class="tab" role="tab" aria-selected="false" onclick="showTab('timeline', this)" id="t-timeline">10-Yr Timeline</button>
      <button class="tab" role="tab" aria-selected="false" onclick="showTab('btr', this)" id="t-btr">Workbench &amp; BTR</button>
      <button class="tab" role="tab" aria-selected="false" onclick="showTab('synastry', this)" id="t-synastry">Synastry &amp; Muhurta</button>
      <button class="tab" role="tab" aria-selected="false" onclick="showTab('library', this); loadLibrary();" id="t-library">Kundali &amp; Reports</button>
    </div>

    <section id="tab-charts">
      <div class="tabs" role="tablist" aria-label="Chart Type">
        <button class="tab active" role="tab" aria-selected="true" onclick="selectChart('D1', this)">D1</button>
        <button class="tab" role="tab" aria-selected="false" onclick="selectChart('CHANDRA', this)">CHANDRA</button>
        <button class="tab" role="tab" aria-selected="false" onclick="selectChart('D9', this)">D9</button>
        <button class="tab" role="tab" aria-selected="false" onclick="selectChart('CHALIT', this)">CHALIT</button>
      </div>
      <div class="chart-grid">
        <div>
          <div id="svg-box" class="svg-box"></div>
          <div id="chart-legend" class="legend"></div>
        </div>
        <div>
          <h3 id="lbl-chart-table">House Data Table</h3>
          <div id="chart-table"></div>
          <div id="chalit-shifts" class="muted" style="margin-top:10px;"></div>
        </div>
      </div>
      <p id="manifest-line" class="muted" style="margin-top:12px;"></p>
    </section>

    <section id="tab-planets" style="display:none;"></section>
    <section id="tab-panchang" style="display:none;"></section>
    <section id="tab-uncertainty" style="display:none;"></section>
    <section id="tab-kb" style="display:none;"></section>
    <section id="tab-profile" style="display:none;"></section>
    <section id="tab-forecast" style="display:none;"></section>
    <section id="tab-ask" style="display:none;"></section>
    <section id="tab-timeline" style="display:none;"></section>
    <section id="tab-btr" style="display:none;"></section>
    <section id="tab-synastry" style="display:none;"></section>
    <section id="tab-library" style="display:none;"></section>
  </main>
</div>

<script>
const I18N = {
  en: {
    title: "Parashar Chakshu — Bilingual Kundali Engine",
    place: "Place Search (Offline Gazetteer)",
    local: "Birth Date & Time (Local)",
    lat: "Latitude", lon: "Longitude", zone: "Timezone (IANA)",
    ay: "Ayanamsa", bhava: "Bhava System", node: "Node", year: "Dasha Year",
    fold: "DST Fold", lmt: "Use LMT", name: "Name (Validation only, never stored)", gender: "Gender",
    gen: "Compute Kundali", pdf: "Download PDF", print: "Print Chart",
    charts: "Charts", planets: "Planets & Dasha", panchang: "Panchang & Avakhada",
    uncertainty: "Time Uncertainty", kb: "Knowledge Bank", profile: "Life Profile", forecast: "Forecast (1 yr)",
    ask: "Ask & Decide", timeline: "10-Yr Timeline", btr: "Workbench & BTR", synastry: "Synastry & Muhurta", library: "Kundali & Reports",
    chartTable: "House Data Table", computing: "Computing...", ready: "Ready.",
    legend: "<strong>As / ल</strong> Lagna &nbsp; <strong>(R)</strong> Retrograde &nbsp; <strong>(C)</strong> Combust &nbsp; <strong>H</strong> Whole-sign &nbsp; <strong>C</strong> Chalit &nbsp; <strong>1–12</strong> Rashi",
    digitsOn: "Digits: ०-९", digitsOff: "Digits: 0-9"
  },
  hi: {
    title: "पराशर चक्षु — द्विभाषी कुंडली इंजन",
    place: "स्थान खोजें (ऑफ़लाइन गज़ेटियर)",
    local: "जन्म तिथि और समय (स्थानीय)",
    lat: "अक्षांश", lon: "देशांतर", zone: "समय क्षेत्र (IANA)",
    ay: "अयनांश", bhava: "भाव प्रणाली", node: "राहु/केतु", year: "दशा वर्ष",
    fold: "DST फ़ोल्ड", lmt: "स्थानीय माध्य समय (LMT)", name: "नाम (केवल सत्यापन, संग्रहित नहीं)", gender: "लिंग",
    gen: "कुंडली बनाएँ", pdf: "PDF डाउनलोड", print: "चार्ट प्रिंट",
    charts: "कुंडली चक्र", planets: "ग्रह एवं दशा", panchang: "पंचांग एवं अवकहड़ा",
    uncertainty: "समय अनिश्चितता", kb: "ज्ञान कोश (BPHS)", profile: "जीवन विवरण", forecast: "गोचर पूर्वानुमान (1 वर्ष)",
    ask: "प्रश्न व निर्णय", timeline: "१०-वर्षीय समय", btr: "कार्यक्षेत्र व BTR", synastry: "मिलान व मुहूर्त", library: "कुंडली एवं रिपोर्ट",
    chartTable: "भाव डेटा तालिका", computing: "गणना हो रही है...", ready: "तैयार।",
    legend: "<strong>ल / As</strong> लग्न &nbsp; <strong>(R)</strong> वक्री &nbsp; <strong>(C)</strong> अस्त &nbsp; <strong>H</strong> राशि भाव &nbsp; <strong>C</strong> चलित भाव &nbsp; <strong>१–१२</strong> राशि",
    digitsOn: "अंक: ०-९", digitsOff: "अंक: 0-9"
  }
};

const RASHI_NAMES = {
  en: ["", "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"],
  hi: ["", "मेष", "वृषभ", "मिथुन", "कर्क", "सिंह", "कन्या", "तुला", "वृश्चिक", "धनु", "मकर", "कुंभ", "मीन"]
};

let LANG = "hi", DEV_DIGITS = true, CHART = "D1";
let DATA = null, KB = null, PRED = null, FORECAST = null, UNCERTAINTY = null;
let SVGS = {}, PLACES_CACHE = [];
let SELECTED_MD = 0, SELECTED_AD = 0;

function esc(v) {
  return String(v ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
}

function fmtDigits(v) {
  const s = String(v ?? "");
  return DEV_DIGITS ? s.replace(/[0-9]/g, d => "०१२३४५६७८९"[d]) : s;
}

function payload() {
  const localVal = document.getElementById("local").value;
  const foldVal = document.getElementById("fold").value;
  return {
    local: localVal.length === 16 ? localVal + ":00" : localVal,
    latitude: parseFloat(document.getElementById("lat").value),
    longitude: parseFloat(document.getElementById("lon").value),
    zone: document.getElementById("zone").value || null,
    fold: foldVal || null,
    use_lmt: document.getElementById("use-lmt").checked,
    ayanamsa: document.getElementById("ayanamsa").value,
    bhava_system: document.getElementById("bhava").value,
    node: document.getElementById("node").value,
    year_length: document.getElementById("year-length").value,
    name: document.getElementById("name").value || null,
    place_name: document.getElementById("place-name").value || null,
    father_name: document.getElementById("father-name").value || null,
    mother_name: document.getElementById("mother-name").value || null,
    gotra: document.getElementById("gotra").value || null,
    gender: document.getElementById("gender").value
  };
}

async function searchPlaces(q) {
  const box = document.getElementById("place-list");
  if (!q || q.length < 2) { box.style.display = "none"; return; }
  const res = await fetch("/v1/places?q=" + encodeURIComponent(q));
  if (!res.ok) { box.style.display = "none"; return; }
  PLACES_CACHE = await res.json();
  box.innerHTML = PLACES_CACHE.map((p, i) =>
    `<div class="place-item" role="option" tabindex="0" onclick="pickPlace(${i})" onkeydown="if(event.key==='Enter')pickPlace(${i})">${esc(p.name)}, ${esc(p.region)} (${esc(p.country)})</div>`
  ).join("");
  box.style.display = PLACES_CACHE.length ? "block" : "none";
}

function pickPlace(idx) {
  const p = PLACES_CACHE[idx];
  if (!p) return;
  document.getElementById("place-q").value = `${p.name}, ${p.country}`;
  document.getElementById("lat").value = p.latitude;
  document.getElementById("lon").value = p.longitude;
  document.getElementById("zone").value = p.zone;
  document.getElementById("place-list").style.display = "none";
}

function applyLabels() {
  const t = I18N[LANG];
  document.documentElement.lang = LANG;
  document.getElementById("app-title").textContent = t.title;
  document.getElementById("lbl-place").textContent = t.place;
  document.getElementById("lbl-local").textContent = t.local;
  document.getElementById("lbl-lat").textContent = t.lat;
  document.getElementById("lbl-lon").textContent = t.lon;
  document.getElementById("lbl-zone").textContent = t.zone;
  document.getElementById("lbl-ay").textContent = t.ay;
  document.getElementById("lbl-bhava").textContent = t.bhava;
  document.getElementById("lbl-node").textContent = t.node;
  document.getElementById("lbl-year").textContent = t.year;
  document.getElementById("lbl-fold").textContent = t.fold;
  document.getElementById("lbl-lmt").textContent = t.lmt;
  document.getElementById("lbl-name").textContent = t.name;
  document.getElementById("lbl-gender").textContent = t.gender;
  document.getElementById("btn-gen").textContent = t.gen;
  document.getElementById("btn-pdf").textContent = t.pdf;
  document.getElementById("btn-print").textContent = t.print;
  document.getElementById("t-charts").textContent = t.charts;
  document.getElementById("t-planets").textContent = t.planets;
  document.getElementById("t-panchang").textContent = t.panchang;
  document.getElementById("t-uncertainty").textContent = t.uncertainty;
  document.getElementById("t-kb").textContent = t.kb;
  document.getElementById("t-profile").textContent = t.profile;
  document.getElementById("t-forecast").textContent = t.forecast;
  document.getElementById("t-ask").textContent = t.ask;
  document.getElementById("t-timeline").textContent = t.timeline;
  document.getElementById("t-btr").textContent = t.btr;
  document.getElementById("t-synastry").textContent = t.synastry;
  document.getElementById("t-library").textContent = t.library;
  document.getElementById("lbl-chart-table").textContent = t.chartTable;
  document.getElementById("chart-legend").innerHTML = t.legend;
  const dBtn = document.getElementById("digit-btn");
  dBtn.textContent = DEV_DIGITS ? t.digitsOn : t.digitsOff;
  dBtn.setAttribute("aria-pressed", String(DEV_DIGITS));
  document.getElementById("lang-btn").setAttribute("aria-pressed", String(LANG === "hi"));
}

function toggleLang() {
  LANG = LANG === "en" ? "hi" : "en";
  applyLabels();
  renderAll(); // FR-710: switch language without recomputing
}

async function toggleDigits() {
  DEV_DIGITS = !DEV_DIGITS;
  applyLabels();
  if (DATA) {
    await ensureSvg(CHART, LANG, DEV_DIGITS);
    renderAll();
  }
}

function showTab(name, btn) {
  for (const id of ["charts", "planets", "panchang", "uncertainty", "kb", "profile", "forecast", "ask", "timeline", "btr", "synastry", "library"]) {
    document.getElementById("tab-" + id).style.display = id === name ? "block" : "none";
  }
  btn.parentElement.querySelectorAll(".tab").forEach(b => {
    b.classList.remove("active");
    b.setAttribute("aria-selected", "false");
  });
  btn.classList.add("active");
  btn.setAttribute("aria-selected", "true");
  if (name === "forecast" && !FORECAST && DATA) loadForecast();
  if (name === "uncertainty" && !UNCERTAINTY && DATA) loadUncertainty();
}

async function selectChart(kind, btn) {
  CHART = kind;
  btn.parentElement.querySelectorAll(".tab").forEach(b => {
    b.classList.remove("active");
    b.setAttribute("aria-selected", "false");
  });
  btn.classList.add("active");
  btn.setAttribute("aria-selected", "true");
  if (DATA) {
    await ensureSvg(CHART, LANG, DEV_DIGITS);
    renderChart();
  }
}

async function ensureSvg(chart, lang, devDigits) {
  const key = `${chart}_${lang}_${devDigits ? "dev" : "west"}`;
  if (SVGS[key]) return SVGS[key];
  const r = await fetch(`/v1/kundali/chart.svg?chart=${chart}&lang=${lang}&devanagari_digits=${devDigits}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload())
  });
  if (r.ok) SVGS[key] = await r.text();
  return SVGS[key] || "";
}

function renderChart() {
  if (!DATA) return;
  const key = `${CHART}_${LANG}_${DEV_DIGITS ? "dev" : "west"}`;
  document.getElementById("svg-box").innerHTML = SVGS[key] || "";
  const cells = DATA.charts[CHART] || [];
  const rows = cells.map(c => {
    const rName = RASHI_NAMES[LANG][c.rashi] || c.rashi;
    const pls = c.planets.length ? c.planets.join(", ") : "—";
    const aria = `House ${c.house}, ${rName}, ${pls}`;
    return `<tr tabindex="0" aria-label="${esc(aria)}"><td>H${fmtDigits(c.house)}</td><td>${fmtDigits(c.rashi)} (${esc(rName)})</td><td>${esc(pls)}</td></tr>`;
  }).join("");
  document.getElementById("chart-table").innerHTML =
    `<table><thead><tr><th>House</th><th>Rashi</th><th>Bodies</th></tr></thead><tbody>${rows}</tbody></table>`;

  const shifts = DATA.chalit_shifts || [];
  document.getElementById("chalit-shifts").innerHTML = shifts.length
    ? `<strong>Chalit shifts:</strong> ` + shifts.map(s => `${esc(s.id)}: H${fmtDigits(s.house_whole)}→C${fmtDigits(s.house_chalit)}`).join(", ")
    : "";

  const cfg = DATA.manifest.config;
  document.getElementById("manifest-line").textContent =
    `Fingerprint: ${DATA.manifest.fingerprint.slice(0, 16)}... | Ayanamsa: ${cfg.ayanamsa} (${fmtDigits(cfg.ayanamsa_value)}°) | Bhava: ${cfg.bhava_system}`;
}

function renderDasha() {
  if (!DATA) return;
  const periods = DATA.dasha.periods || [];
  const mds = periods.filter(r => r.level === 1);
  const md = mds[SELECTED_MD] || mds[0];
  const ads = md ? periods.filter(r => r.level === 2 && r.lords[0] === md.lords[0] && r.start >= md.start && r.end <= md.end) : [];
  const ad = ads[SELECTED_AD] || ads[0];
  const pds = ad ? periods.filter(r => r.level === 3 && r.lords[0] === ad.lords[0] && r.lords[1] === ad.lords[1] && r.start >= ad.start && r.end <= ad.end) : [];

  const mdRows = mds.map((r, i) =>
    `<tr class="clickable ${i === SELECTED_MD ? "selected" : ""}" tabindex="0" onclick="SELECTED_MD=${i};SELECTED_AD=0;renderDasha()" onkeydown="if(event.key==='Enter'){SELECTED_MD=${i};SELECTED_AD=0;renderDasha()}"><td>${esc(r.lords[0])}</td><td>${fmtDigits(r.start.slice(0, 10))}</td><td>${fmtDigits(r.end.slice(0, 10))}</td></tr>`
  ).join("");
  const adRows = ads.map((r, i) =>
    `<tr class="clickable ${i === SELECTED_AD ? "selected" : ""}" tabindex="0" onclick="SELECTED_AD=${i};renderDasha()" onkeydown="if(event.key==='Enter'){SELECTED_AD=${i};renderDasha()}"><td>${esc(r.lords.join(" / "))}</td><td>${fmtDigits(r.start.slice(0, 10))}</td><td>${fmtDigits(r.end.slice(0, 10))}</td></tr>`
  ).join("");
  const pdRows = pds.map(r =>
    `<tr><td>${esc(r.lords.join(" / "))}</td><td>${fmtDigits(r.start.slice(0, 10))}</td><td>${fmtDigits(r.end.slice(0, 10))}</td></tr>`
  ).join("");

  const nc = DATA.name_check
    ? `<p><span class="badge ${DATA.name_check.matches ? "ok" : "warn"}">${DATA.name_check.matches ? "Name matches Naam-akshar" : "Name differs from Naam-akshar"}</span> (${esc(DATA.name_check.expected_syllable[LANG])})</p>`
    : "";
  const pRows = DATA.planets.map(p =>
    `<tr><td>${esc(p.id)}</td><td>${esc(p.sign_name)}</td><td>${fmtDigits(p.degree)}</td><td>${esc(p.nakshatra_name)} (${fmtDigits(p.pada)})</td><td>H${fmtDigits(p.house_whole)} / C${fmtDigits(p.house_chalit)}</td><td>${esc(p.dignity)}${p.retrograde ? " (R)" : ""}${p.combust ? " (C)" : ""}</td></tr>`
  ).join("");

  document.getElementById("tab-planets").innerHTML =
    nc +
    `<table><thead><tr><th>Body</th><th>Sign</th><th>Deg</th><th>Nakshatra</th><th>House</th><th>Status</th></tr></thead><tbody>${pRows}</tbody></table>` +
    `<h3>Vimshottari Mahadasha (${esc(DATA.dasha.birth_lord)}, bal ${fmtDigits(DATA.dasha.balance_years)}y)</h3>` +
    `<p class="muted">Select a Mahadasha or Antardasha row to drill down.</p>` +
    `<table><thead><tr><th>Lord</th><th>Start</th><th>End</th></tr></thead><tbody>${mdRows}</tbody></table>` +
    (ads.length ? `<div class="dasha-sub"><h4>Antardasha (${esc(md.lords[0])})</h4><table><thead><tr><th>Lords</th><th>Start</th><th>End</th></tr></thead><tbody>${adRows}</tbody></table></div>` : "") +
    (pds.length ? `<div class="dasha-sub"><h4>Pratyantardasha (${esc(ad.lords.join(" / "))})</h4><table><thead><tr><th>Lords</th><th>Start</th><th>End</th></tr></thead><tbody>${pdRows}</tbody></table></div>` : "");
}

function renderAll() {
  if (!DATA) return;
  renderChart();
  renderDasha();

  const pan = DATA.panchang, av = DATA.avakhada;
  document.getElementById("tab-panchang").innerHTML =
    `<p><b>Vara:</b> ${esc(pan.vara.name[LANG])} | <b>Tithi:</b> ${esc(pan.tithi.name[LANG])} | <b>Nakshatra:</b> ${esc(pan.nakshatra.name[LANG])} | <b>Yoga:</b> ${esc(pan.yoga.name[LANG])} | <b>Karana:</b> ${esc(pan.karana.name[LANG])}</p>` +
    `<p><b>Naam Akshar:</b> ${esc(DATA.naam_akshar[LANG])}</p>` +
    `<table><tbody>` +
    `<tr><th>Rashi</th><td>${esc(av.rashi[LANG])}</td><th>Lord</th><td>${esc(av.rashi_lord[LANG])}</td></tr>` +
    `<tr><th>Varna</th><td>${esc(av.varna[LANG])}</td><th>Vashya</th><td>${esc(av.vashya[LANG])}</td></tr>` +
    `<tr><th>Yoni</th><td>${esc(av.yoni[LANG])}</td><th>Gana</th><td>${esc(av.gana[LANG])}</td></tr>` +
    `<tr><th>Nadi</th><td>${esc(av.nadi[LANG])}</td><th>Tatva</th><td>${esc(av.tatva[LANG])}</td></tr>` +
    `<tr><th>Paya</th><td>${esc(av.paya[LANG])}</td><th>Yunja</th><td>${esc(av.yunja[LANG])}</td></tr>` +
    `</tbody></table>`;

  if (UNCERTAINTY) {
    const items = Object.entries(UNCERTAINTY.fields || {}).map(([k, v]) => {
      const cls = v.status === "STABLE" ? "ok" : (v.status === "VARIABLE" ? "warn" : "err");
      return `<tr><td>${esc(k)}</td><td><span class="badge ${cls}">${esc(v.status)}</span></td><td>${esc(JSON.stringify(v.values || v.value || ""))}</td></tr>`;
    }).join("");
    document.getElementById("tab-uncertainty").innerHTML =
      `<p class="muted">Mode: ${esc(UNCERTAINTY.mode)} | Window: ±${fmtDigits(UNCERTAINTY.window_minutes)} min</p>` +
      `<table><thead><tr><th>Field</th><th>Status</th><th>Values</th></tr></thead><tbody>${items}</tbody></table>`;
  }

  const fmtProv = (item) => {
    const p = item.provenance || {};
    const facts = item.facts_used ? Object.entries(item.facts_used).map(([k, v]) => `${k}=${v}`).join(", ") : "";
    const lbl = LANG === "hi" ? "स्रोत व नियम विवरण" : "Source & Rule Provenance";
    return `<details class="muted" style="margin-top:4px;"><summary style="cursor:pointer;">${lbl}</summary>` +
      `<div style="margin-top:4px;"><b>${esc(item.rule_id || "")}</b> · Tier ${esc(item.tier || "")} · ${esc(p.school || "")} · ${esc(p.source_text || "")} (${esc(p.reference || "")})` +
      (facts ? `<br/>Facts: ${esc(facts)}` : "") + `</div></details>`;
  };

  if (KB) {
    document.getElementById("tab-kb").innerHTML =
      `<p class="muted">${LANG === "hi" ? "पराशरी सिद्धांत आधारित फलादेश" : "BPHS-Primary Readings"}</p>` +
      KB.statements.map(s => `<div class="rule-card">${esc(s.text[LANG])}${fmtProv(s)}</div>`).join("");
  }

  if (PRED && PRED.patrika_profile) {
    const profHtml = PRED.patrika_profile.map(sec =>
      `<h3 style="margin-top:16px;">${esc(sec.title[LANG])}</h3>` +
      sec.items.map(it =>
        `<div class="rule-card"><strong>${esc(it.label[LANG])}:</strong> ${esc(it.text[LANG])}${fmtProv(it)}</div>`
      ).join("")
    ).join("");
    const domHtml = (PRED.domains || []).length
      ? `<h3 style="margin-top:16px;">${LANG === "hi" ? "जीवन के मुख्य क्षेत्रों का विश्लेषण" : "Life Domain Breakdown"}</h3>` +
        `<table><thead><tr><th>${LANG === "hi" ? "क्षेत्र" : "Domain"}</th><th>${LANG === "hi" ? "मूल योग (P)" : "Promise (P)"}</th><th>${LANG === "hi" ? "क्षमता (C)" : "Capacity (C)"}</th><th>${LANG === "hi" ? "पीड़ा (A)" : "Affliction (A)"}</th><th>${LANG === "hi" ? "सक्रियता (T)" : "Activation (T)"}</th><th>${LANG === "hi" ? "कुल अंक" : "Index"}</th><th>${LANG === "hi" ? "स्थिति" : "Outlook"}</th></tr></thead><tbody>` +
        PRED.domains.map(d =>
          `<tr><td>${esc(d.title[LANG])}</td><td>${d.natal_promise_score != null ? Math.round(d.natal_promise_score * 100) + "%" : "—"}</td><td>${d.delivery_capacity_score != null ? Math.round(d.delivery_capacity_score * 100) + "%" : "—"}</td><td>${d.affliction_load != null ? Math.round(d.affliction_load * 100) + "%" : "—"}</td><td>${d.activation_score != null ? Math.round(d.activation_score * 100) + "%" : "—"}</td><td><strong>${fmtDigits(d.score)}/${fmtDigits(100)}</strong></td><td>${esc(d.outlook[LANG])}</td></tr>`
        ).join("") + `</tbody></table>`
      : "";
    const synHtml = (PRED.synthesis_statements || []).length
      ? `<h3 style="margin-top:16px;">${LANG === "hi" ? "विशेष बहु-स्तरीय समन्वय" : "Multi-Pillar Synthesis"}</h3>` +
        PRED.synthesis_statements.map(st => {
          const tr = st.evidence_trace || {};
          const fams = (tr.independent_evidence_families || []).join(", ");
          const mfacts = (tr.matched_facts || []).join(", ");
          return `<div class="rule-card">${esc(st.text[LANG])}<details class="prov-box"><summary>${LANG === "hi" ? "तर्क व साक्ष्य विवरण" : "Why this insight (Evidence Trace)"}</summary><div><strong>${esc(st.rule_id)}</strong> · Tier ${esc(st.tier)} · ${esc(st.provenance.source_text || "")} (${esc(st.provenance.reference || "")})<br/>Families: <code>${esc(fams)}</code> · Facts: <code>${esc(mfacts)}</code></div></details></div>`;
        }).join("")
      : "";
    const buckets = [
      { key: "MAIN_INDICATION", en: "Main indications", hi: "मुख्य संकेत" },
      { key: "QUALIFICATION", en: "Important considerations", hi: "ध्यान देने योग्य बातें" },
      { key: "TIMING_INFLUENCE", en: "Current period influences", hi: "वर्तमान समय का प्रभाव" }
    ];
    const rankedList = PRED.ranked_insights || [];
    const rankedHtml = rankedList.length
      ? buckets.map(b => {
          const items = rankedList.filter(x => x.presentation_category === b.key);
          if (!items.length) return "";
          return `<h3 style="margin-top:16px;">${b[LANG]}</h3>` + items.map(st => {
            const tr = st.evidence_trace || {};
            const fams = (tr.independent_evidence_families || []).join(", ");
            const mfacts = (tr.matched_facts || []).join(", ");
            return `<div class="rule-card">${esc(st.text[LANG])}<details class="prov-box"><summary>${LANG === "hi" ? "आधार व साक्ष्य विवरण" : "Why this appears (Evidence Trace)"}</summary><div><strong>${esc(st.rule_id)}</strong> · Tier ${esc(st.tier)} · Relevance ${fmtDigits(st.relevance_score || 0)} · Confidence ${fmtDigits(Math.round((tr.confidence || 1) * 100))}%<br/>${esc((st.provenance || {}).source_text || "")} (${esc((st.provenance || {}).reference || "")})<br/>Families: <code>${esc(fams)}</code> · Facts: <code>${esc(mfacts)}</code></div></details></div>`;
          }).join("");
        }).join("")
      : "";
    document.getElementById("tab-profile").innerHTML =
      `<p class="muted">${LANG === "hi" ? "शारीरिक बनावट, रंग-रूप, माता-पिता, भाई-बहन, पढ़ाई, स्वास्थ्य, करियर और सरल उपाय" : "Appearance, Parents, Siblings, Study, Health, Career & Simple Remedies"}</p>` +
      rankedHtml + profHtml + synHtml + domHtml;
  }

  if (FORECAST) {
    const evRows = FORECAST.events.slice(0, 40).map(e =>
      `<tr><td>${fmtDigits(e.utc.slice(0, 16))}</td><td>${esc(e.body)}</td><td>${esc(e.type)}</td><td>${fmtDigits(e.sign || "")}</td><td>${fmtDigits(e.house_from_lagna || "")}</td></tr>`
    ).join("");
    document.getElementById("tab-forecast").innerHTML =
      `<p class="muted">Events: ${fmtDigits(FORECAST.events.length)} | Sade Sati intervals: ${fmtDigits(FORECAST.sade_sati_intervals.length)} | Double transit windows: ${fmtDigits(FORECAST.double_transit_windows.length)}</p>` +
      `<table><thead><tr><th>UTC</th><th>Body</th><th>Type</th><th>Sign</th><th>House</th></tr></thead><tbody>${evRows}</tbody></table>`;
  }

  if (PRED && PRED.yearly_outlook) {
    const pNames = LANG === "hi"
      ? { SU: "सूर्य", MO: "चंद्र", MA: "मंगल", ME: "बुध", JU: "गुरु", VE: "शुक्र", SA: "शनि", RA: "राहु", KE: "केतु" }
      : { SU: "Sun", MO: "Moon", MA: "Mars", ME: "Mercury", JU: "Jupiter", VE: "Venus", SA: "Saturn", RA: "Rahu", KE: "Ketu" };
    const domNames = LANG === "hi"
      ? { career: "करियर व कार्य", wealth: "धन व संपत्ति", relationships: "विवाह व रिश्ते", education: "शिक्षा व ज्ञान", health: "स्वास्थ्य", siblings: "साहस व भाई-बहन", general: "सामान्य व आध्यात्मिक" }
      : { career: "Career", wealth: "Wealth", relationships: "Relationships", education: "Education", health: "Health", siblings: "Initiative & Siblings", general: "General" };
    const pName = id => pNames[id] || id || "-";
    const savLbl = v => {
      const n = Number(v || 0);
      if (LANG === "hi") return n >= 30 ? "प्रबल" : (n >= 25 ? "मध्यम" : "सामान्य");
      return n >= 30 ? "Strong" : (n >= 25 ? "Moderate" : "Mild");
    };
    const yoRows = PRED.yearly_outlook.map(y => {
      const dashaTxt = `${pName(y.md)} / ${pName(y.ad)} / ${pName(y.pd)}`;
      const juTxt = LANG === "hi" ? `${fmtDigits(y.ju_house)}वाँ भाव (बल ${fmtDigits(y.ju_sav)} · ${savLbl(y.ju_sav)})` : `House ${y.ju_house} (SAV ${y.ju_sav} · ${savLbl(y.ju_sav)})`;
      const saTxt = LANG === "hi" ? `${fmtDigits(y.sa_house)}वाँ भाव (बल ${fmtDigits(y.sa_sav)} · ${savLbl(y.sa_sav)})` : `House ${y.sa_house} (SAV ${y.sa_sav} · ${savLbl(y.sa_sav)})`;
      const doms = (y.activated_domains || []).map(d => domNames[d] || d);
      const domTxt = doms.join(", ");
      const outlook = LANG === "hi"
        ? `${pName(y.md)} महादशा व ${pName(y.ad)} अंतर्दशा में ${domTxt} प्रमुख रहेंगे; गुरु का ${fmtDigits(y.ju_house)}वें भाव में गोचर ${savLbl(y.ju_sav)} फल देता है।`
        : `Focus on ${domTxt} under ${pName(y.md)}–${pName(y.ad)} Dasha; Jupiter in House ${y.ju_house} offers ${savLbl(y.ju_sav).toLowerCase()} support.`;
      return `<tr><td><b>${fmtDigits(y.year)}</b></td><td>${esc(dashaTxt)}</td><td>${esc(juTxt)}</td><td>${esc(saTxt)}</td><td>${esc(domTxt)}</td><td>${esc(outlook)}</td></tr>`;
    }).join("");
    document.getElementById("tab-timeline").innerHTML =
      `<p class="muted">${LANG === "hi" ? "१०-वर्षीय व्यक्तिगत ज्योतिषीय समय-रेखा — प्रत्येक वर्ष की दशा, गुरु/शनि गोचर बल और मुख्य जीवन संकेत" : "10-Year Personal Jyotish Timeline — Dasha, Jupiter/Saturn transit strength & plain-language yearly outlook"}</p>` +
      `<table><thead><tr><th>${LANG === "hi" ? "वर्ष" : "Year"}</th><th>${LANG === "hi" ? "दशा (महा / अंतर / प्रत्यंतर)" : "Dasha (MD / AD / PD)"}</th><th>${LANG === "hi" ? "गुरु गोचर" : "Jupiter Transit"}</th><th>${LANG === "hi" ? "शनि गोचर" : "Saturn Transit"}</th><th>${LANG === "hi" ? "मुख्य क्षेत्र" : "Focus Areas"}</th><th>${LANG === "hi" ? "वर्ष का मुख्य संकेत" : "Yearly Outlook"}</th></tr></thead><tbody>${yoRows}</tbody></table>`;
  }

  const askEl = document.getElementById("tab-ask");
  if (askEl && askEl.dataset.lang !== LANG) {
    const prevQ = document.getElementById("ask-input")?.value || "";
    const prevIv = document.getElementById("ask-interval")?.value || "15";
    askEl.dataset.lang = LANG;
    const presets = LANG === "hi" ? [
      "करियर परिवर्तन के लिए कौन सा समय अनुकूल है?",
      "विवाह और साझेदारी के योग कब प्रबल हैं?",
      "उच्च शिक्षा और शोध के लिए कैसा समय है?",
      "संपत्ति और धन संचय के योग कैसे हैं?"
    ] : [
      "Should I consider a career change in the next 12 months?",
      "When are partnership or marriage windows strongest?",
      "How supportive is my chart for higher education?",
      "What does my chart indicate for wealth and property?"
    ];
    const chips = presets.map(q =>
      `<button type="button" class="btn-sec" style="font-size:12px; padding:4px 8px;" onclick="askQuestion(${JSON.stringify(q).replace(/"/g, '&quot;')})">${esc(q)}</button>`
    ).join(" ");
    askEl.innerHTML = `
      <p class="muted">${LANG === "hi" ? "अपने जन्म-चक्र, वर्तमान दशा और गोचर के आधार पर प्रश्न पूछें।" : "Ask a life decision question grounded in your natal chart, active Dasha, and transits."}</p>
      <div style="display:flex; gap:8px; flex-wrap:wrap; margin-bottom:10px;">${chips}</div>
      <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center; margin-bottom:12px;">
        <input id="ask-input" type="text" style="flex:1; min-width:240px;" value="${esc(prevQ)}" placeholder="${LANG === "hi" ? "अपना प्रश्न लिखें..." : "Type your question..."}" />
        <label style="font-size:12px;">${LANG === "hi" ? "समय अनिश्चितता:" : "Birth time ±:"}
          <select id="ask-interval" style="margin-left:4px;">
            <option value="0" ${prevIv === "0" ? "selected" : ""}>±0 min</option>
            <option value="5" ${prevIv === "5" ? "selected" : ""}>±5 min</option>
            <option value="15" ${prevIv === "15" ? "selected" : ""}>±15 min</option>
            <option value="30" ${prevIv === "30" ? "selected" : ""}>±30 min</option>
          </select>
        </label>
        <button type="button" onclick="askQuestion()">${LANG === "hi" ? "विश्लेषण करें" : "Analyze Question"}</button>
      </div>
      <div id="ask-result"></div>`;
  }
  if (window.ASK_DATA) {
    renderAskResult(window.ASK_DATA);
  }

  const btrEl = document.getElementById("tab-btr");
  if (btrEl && btrEl.dataset.lang !== LANG) {
    btrEl.dataset.lang = LANG;
    btrEl.innerHTML = `
      <p class="muted">${LANG === "hi" ? "जीवन की प्रमुख घटनाओं के आधार पर जन्म-समय संशोधन (BTR) और परामर्श नोट्स निर्यात।" : "Event-driven Birth-Time Rectification (BTR) & Astrologer Consultation Notes export."}</p>
      <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center; margin-bottom:10px;">
        <label style="font-size:12px;">${LANG === "hi" ? "अंतराल (±मिनट):" : "Window (±min):"}
          <select id="btr-window"><option value="15">±15</option><option value="30" selected>±30</option><option value="60">±60</option></select>
        </label>
        <input id="btr-ev-date" type="date" value="2015-06-15" />
        <select id="btr-ev-dom">
          <option value="career">${LANG === "hi" ? "करियर" : "Career"}</option>
          <option value="marriage">${LANG === "hi" ? "विवाह" : "Marriage"}</option>
          <option value="education">${LANG === "hi" ? "शिक्षा" : "Education"}</option>
          <option value="progeny">${LANG === "hi" ? "संतान" : "Progeny"}</option>
        </select>
        <button type="button" onclick="runBtr()">${LANG === "hi" ? "BTR जाँचें" : "Run Rectification"}</button>
        <button type="button" class="btn-sec" onclick="exportNotes()">${LANG === "hi" ? "परामर्श नोट्स (.md)" : "Export Notes (.md)"}</button>
      </div>
      <div id="btr-result"></div>`;
  }

  const synEl = document.getElementById("tab-synastry");
  if (synEl && synEl.dataset.lang !== LANG) {
    synEl.dataset.lang = LANG;
    synEl.innerHTML = `
      <div style="display:grid; grid-template-columns:1fr 1fr; gap:14px;">
        <div class="card">
          <h4>${LANG === "hi" ? "कुंडली मिलान (अष्टकूट + D9 + जैमिनी)" : "Synastry (Ashta-Koota + D9 + Jaimini)"}</h4>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px; margin-bottom:8px;">
            <label>${LANG === "hi" ? "साथी जन्म समय" : "Partner Local"} <input id="syn-local" type="datetime-local" value="1992-08-20T14:15" /></label>
            <label>${LANG === "hi" ? "समय क्षेत्र" : "Zone"} <input id="syn-zone" type="text" value="Asia/Kolkata" /></label>
            <label>${LANG === "hi" ? "अक्षांश" : "Lat"} <input id="syn-lat" type="number" step="0.0001" value="28.6139" /></label>
            <label>${LANG === "hi" ? "देशांतर" : "Lon"} <input id="syn-lon" type="number" step="0.0001" value="77.2090" /></label>
          </div>
          <button type="button" onclick="runSynastry()">${LANG === "hi" ? "मिलान विश्लेषण करें" : "Analyze Synastry"}</button>
          <div id="syn-result" style="margin-top:10px;"></div>
        </div>
        <div class="card">
          <h4>${LANG === "hi" ? "व्यक्तिगत मुहूर्त निर्णय" : "Personalized Muhurta Decision"}</h4>
          <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center; margin-bottom:8px;">
            <input id="muh-date" type="date" value="2026-12-15" />
            <select id="muh-act">
              <option value="general">${LANG === "hi" ? "सामान्य" : "General"}</option>
              <option value="career">${LANG === "hi" ? "करियर / कार्य" : "Career"}</option>
              <option value="marriage">${LANG === "hi" ? "विवाह" : "Marriage"}</option>
              <option value="property">${LANG === "hi" ? "संपत्ति / गृह" : "Property"}</option>
              <option value="travel">${LANG === "hi" ? "यात्रा" : "Travel"}</option>
            </select>
            <button type="button" onclick="runMuhurtaDecision()">${LANG === "hi" ? "मुहूर्त जाँचें" : "Evaluate Muhurta"}</button>
          </div>
          <div id="muh-result" style="margin-top:10px;"></div>
        </div>
      </div>`;
  }
}

async function runBtr() {
  const out = document.getElementById("btr-result");
  if (out) out.innerHTML = `<p class="muted">${I18N[LANG].computing}</p>`;
  const p = payload();
  p.window_minutes = parseInt(document.getElementById("btr-window")?.value || "30", 10);
  const d = document.getElementById("btr-ev-date")?.value;
  const dom = document.getElementById("btr-ev-dom")?.value || "career";
  p.events = d ? [{ date: d + "T12:00:00", domain: dom }] : [];
  const res = await fetch("/v1/kundali/btr", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(p) });
  if (!res.ok) { out.innerHTML = `<div class="err">${esc(await res.text())}</div>`; return; }
  const rows = await res.json();
  const trs = rows.map(r => `<tr><td><b>${fmtDigits(r.offset_minutes >= 0 ? "+" + r.offset_minutes : r.offset_minutes)} min</b></td><td>${esc(r.local)}</td><td>${fmtDigits(r.lagna_sign)}</td><td>${fmtDigits(r.d9_lagna)}</td><td><b>${fmtDigits(r.score)}</b></td></tr>`).join("");
  out.innerHTML = `<table><thead><tr><th>Offset</th><th>Local</th><th>Lagna Rashi</th><th>D9 Lagna</th><th>Score</th></tr></thead><tbody>${trs}</tbody></table>`;
}

function exportNotes() {
  const lines = ["# ParasharChakshu Consultation Brief", ""];
  if (DATA) {
    lines.push(`- Lagna Rashi: ${DATA.lagna?.sign} | Moon Rashi: ${(DATA.planets || []).find(p => p.id === "MO")?.sign || "-"}`);
  }
  if (PRED && PRED.domains) {
    lines.push("", "## Domain Summary");
    for (const d of PRED.domains) {
      lines.push(`- ${d.domain}: Promise=${Math.round((d.natal_promise_score || 0) * 100)}%, Capacity=${Math.round((d.delivery_capacity_score || 0) * 100)}%, Activation=${Math.round((d.activation_score || 0) * 100)}%`);
    }
  }
  if (window.ASK_DATA) {
    lines.push("", "## Ask & Decide Summary", `- Q: ${window.ASK_DATA.question}`, `- ${window.ASK_DATA.summary?.[LANG] || window.ASK_DATA.summary?.en || ""}`);
  }
  const blob = new Blob([lines.join("\\n")], { type: "text/markdown" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "parashar-consultation-notes.md";
  a.click();
}

async function runSynastry() {
  const out = document.getElementById("syn-result");
  if (out) out.innerHTML = `<p class="muted">${I18N[LANG].computing}</p>`;
  const lv = document.getElementById("syn-local")?.value || "1992-08-20T14:15";
  const partner = {
    local: lv.length === 16 ? lv + ":00" : lv,
    latitude: parseFloat(document.getElementById("syn-lat")?.value || "28.6139"),
    longitude: parseFloat(document.getElementById("syn-lon")?.value || "77.2090"),
    zone: document.getElementById("syn-zone")?.value || "Asia/Kolkata",
  };
  const res = await fetch("/v1/kundali/synastry-brief", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ chart_a: payload(), chart_b: partner }),
  });
  if (!res.ok) { out.innerHTML = `<div class="err">${esc(await res.text())}</div>`; return; }
  const d = await res.json();
  out.innerHTML = `<p><b>${esc(d.tier)} (${fmtDigits(d.ashta_koota?.total_gunas)}/36)</b></p><p>${esc(d.summary?.[LANG] || d.summary?.en || "")}</p>`;
}

async function runMuhurtaDecision() {
  const out = document.getElementById("muh-result");
  if (out) out.innerHTML = `<p class="muted">${I18N[LANG].computing}</p>`;
  const p = payload();
  p.target_date = document.getElementById("muh-date")?.value || "2026-12-15";
  p.activity = document.getElementById("muh-act")?.value || "general";
  const res = await fetch("/v1/kundali/muhurta-decision", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(p) });
  if (!res.ok) { out.innerHTML = `<div class="err">${esc(await res.text())}</div>`; return; }
  const d = await res.json();
  const wins = (d.top_windows || []).map(w => `<li>${esc(w.name)} (${esc(w.nature)}): ${fmtDigits(w.start_utc.slice(11, 16))}–${fmtDigits(w.end_utc.slice(11, 16))} UTC</li>`).join("");
  out.innerHTML = `<p><b>${esc(d.verdict)} (${fmtDigits(d.score)}/100)</b></p><p>${esc(d.summary?.[LANG] || d.summary?.en || "")}</p>${wins ? `<ul>${wins}</ul>` : ""}`;
}

function renderAskResult(d) {
  const out = document.getElementById("ask-result");
  if (!out || !d) return;
  const domLabels = {
    career: LANG === "hi" ? "करियर / कार्यक्षेत्र" : "Career",
    relationships: LANG === "hi" ? "विवाह एवं रिश्ते" : "Relationships",
    education: LANG === "hi" ? "शिक्षा एवं शोध" : "Education",
    wealth: LANG === "hi" ? "धन एवं संपत्ति" : "Wealth",
    health: LANG === "hi" ? "स्वास्थ्य" : "Health",
  };
  const btLabels = {
    HIGH: LANG === "hi" ? "उच्च (HIGH)" : "HIGH",
    MODERATE: LANG === "hi" ? "मध्यम (MODERATE)" : "MODERATE",
    LOW: LANG === "hi" ? "कम (LOW)" : "LOW",
  };
  const fmtInd = x => {
    const txt = typeof x.text === "object" ? (x.text?.[LANG] || x.text?.en || "") : (x.text || "");
    const src = x.provenance?.source_text || x.provenance?.source_id || "";
    const ref = x.provenance?.reference || (x.provenance?.chapter ? `Ch.${x.provenance.chapter}` : "");
    const cite = [x.rule_id, src, ref].filter(Boolean).join(" · ");
    return `<li>${esc(txt)} ${cite ? `<span class="muted">(${esc(cite)})</span>` : ""}</li>`;
  };
  const sup = (d.natal_indications?.supporting || []).map(fmtInd).join("") || "<li>-</li>";
  const qual = (d.natal_indications?.qualifying || []).map(fmtInd).join("") || "<li>-</li>";
  const wins = (d.timing_windows || []).map(w =>
    `<tr><td><b>${fmtDigits(w.year)}</b></td><td>${esc(w.md || "-")} / ${esc(w.ad || "-")} / ${esc(w.pd || "-")}</td><td>H${fmtDigits(w.ju_house)} (BAV ${fmtDigits(w.ju_bav)})</td><td>H${fmtDigits(w.sa_house)} (BAV ${fmtDigits(w.sa_bav)})</td><td>${w.activated ? (LANG === "hi" ? "सक्रिय" : "Active") : (LANG === "hi" ? "गुरु सहायक" : "Jupiter +")}</td></tr>`
  ).join("");
  const cons = (d.practical_considerations?.[LANG] || d.practical_considerations?.en || []).map(c => `<li>${esc(c)}</li>`).join("");
  const conf = d.confidence || {};
  const pct = v => typeof v === "number" ? fmtDigits(Math.round(v * 100)) + "%" : "-";
  out.innerHTML = `
    <div class="card" style="margin-top:8px;">
      <div style="display:flex; justify-content:space-between; flex-wrap:wrap; gap:8px; margin-bottom:8px;">
        <b>${LANG === "hi" ? "विषय:" : "Domain:"} ${esc(domLabels[d.domain] || d.domain)}</b>
        <span>${LANG === "hi" ? "वर्तमान दशा:" : "Current Period:"} <b>${esc(d.current_period?.md || "-")} / ${esc(d.current_period?.ad || "-")} / ${esc(d.current_period?.pd || "-")}</b></span>
        <span class="muted">${LANG === "hi" ? "जन्म-समय स्थिरता:" : "Birth-time reliability:"} ${esc(btLabels[d.birth_time_reliability] || d.birth_time_reliability || "-")}</span>
      </div>
      <p>${esc(d.summary?.[LANG] || d.summary?.en || "")}</p>
      <div style="display:grid; grid-template-columns:1fr 1fr; gap:12px; margin-top:10px;">
        <div><h4>${LANG === "hi" ? "सहायक ज्योतिषीय संकेत" : "Supporting Natal Indications"}</h4><ul>${sup}</ul></div>
        <div><h4>${LANG === "hi" ? "सावधानी / संतुलन कारक" : "Qualifying / Balancing Factors"}</h4><ul>${qual}</ul></div>
      </div>
      ${wins ? `<h4 style="margin-top:10px;">${LANG === "hi" ? "अनुकूल समय-खिड़कियाँ" : "Timing Windows"}</h4><table><thead><tr><th>${LANG === "hi" ? "वर्ष" : "Year"}</th><th>MD / AD / PD</th><th>${LANG === "hi" ? "गुरु" : "Jupiter"}</th><th>${LANG === "hi" ? "शनि" : "Saturn"}</th><th>${LANG === "hi" ? "स्थिति" : "Status"}</th></tr></thead><tbody>${wins}</tbody></table>` : ""}
      <h4 style="margin-top:10px;">${LANG === "hi" ? "व्यावहारिक विचार बिंदु" : "Practical Considerations"}</h4><ul>${cons}</ul>
      <p class="muted" style="margin-top:8px;">
        ${LANG === "hi" ? "विश्वसनीयता:" : "Confidence:"}
        ${LANG === "hi" ? "गणना" : "Calc"}=${pct(conf.calculation)} |
        ${LANG === "hi" ? "जन्म-समय" : "Birth-time"}=${pct(conf.birth_time)} |
        ${LANG === "hi" ? "साक्ष्य" : "Evidence"}=${pct(conf.interpretation_evidence)}
      </p>
    </div>`;
}

async function askQuestion(preset) {
  const inp = document.getElementById("ask-input");
  if (preset && inp) inp.value = preset;
  const q = inp ? inp.value.trim() : "";
  const out = document.getElementById("ask-result");
  if (!q || q.length < 2) {
    if (out) out.innerHTML = `<p class="muted">${LANG === "hi" ? "कृपया कम से कम २ अक्षरों का प्रश्न लिखें।" : "Please enter a question (at least 2 characters)."}</p>`;
    return;
  }
  if (out) out.innerHTML = `<p class="muted">${I18N[LANG].computing}</p>`;
  const p = payload();
  p.question = q;
  const iv = document.getElementById("ask-interval");
  p.birth_time_interval_minutes = iv ? parseInt(iv.value, 10) || 0 : 0;
  try {
    const res = await fetch("/v1/kundali/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(p),
    });
    if (!res.ok) {
      out.innerHTML = `<div class="err">${esc(await res.text())}</div>`;
      return;
    }
    window.ASK_DATA = await res.json();
    renderAskResult(window.ASK_DATA);
  } catch (err) {
    if (out) out.innerHTML = `<div class="err">${esc(String(err))}</div>`;
  }
}

async function loadForecast() {
  document.getElementById("tab-forecast").innerHTML = '<p class="muted">Computing 1-year forecast...</p>';
  const fRes = await fetch("/v1/forecast", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload())
  });
  FORECAST = fRes.ok ? await fRes.json() : null;
  renderAll();
}

async function loadUncertainty() {
  document.getElementById("tab-uncertainty").innerHTML = '<p class="muted">Computing birth-time sensitivity...</p>';
  const uRes = await fetch("/v1/kundali/uncertainty?mode=APPROX&window_minutes=30", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload())
  });
  UNCERTAINTY = uRes.ok ? await uRes.json() : null;
  renderAll();
}

async function computeAll() {
  const st = document.getElementById("status");
  const errBox = document.getElementById("error-box");
  errBox.style.display = "none";
  st.textContent = I18N[LANG].computing;
  FORECAST = null;
  UNCERTAINTY = null;
  window.ASK_DATA = null;
  const body = JSON.stringify(payload());
  const hdr = { "Content-Type": "application/json" };
  try {
    const [kRes, kbRes, pRes] = await Promise.all([
      fetch("/v1/kundali", { method: "POST", headers: hdr, body }),
      fetch("/v1/kundali/interpret", { method: "POST", headers: hdr, body }),
      fetch("/v1/kundali/predict", { method: "POST", headers: hdr, body }),
    ]);
    if (!kRes.ok) {
      const errText = await kRes.text();
      st.textContent = "";
      errBox.textContent = errText;
      errBox.style.display = "block";
      return;
    }
    DATA = await kRes.json();
    KB = kbRes.ok ? await kbRes.json() : null;
    PRED = pRes.ok ? await pRes.json() : null;
    SVGS = {};
    SELECTED_MD = 0;
    SELECTED_AD = 0;
    const charts = ["D1", "CHANDRA", "D9", "CHALIT"];
    await Promise.all(charts.flatMap(ch => ["en", "hi"].map(l => ensureSvg(ch, l, DEV_DIGITS))));
    st.textContent = I18N[LANG].ready;
    renderAll();
  } catch (err) {
    st.textContent = "";
    errBox.textContent = String(err);
    errBox.style.display = "block";
  }
}

async function downloadPdf() {
  const sel = document.getElementById("display-zone").value;
  const dz = sel === "LOCAL" ? (document.getElementById("zone").value || "Asia/Kolkata") : sel;
  const res = await fetch(
    `/v1/kundali/report.pdf?lang=${LANG}&devanagari_digits=${DEV_DIGITS}&display_zone=${encodeURIComponent(dz)}&extended=true`,
    {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload())
  });
  if (!res.ok) return;
  const blob = await res.blob();
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "kundali-report.pdf";
  a.click();
}

const LIB_SECTIONS = [
  ["birth_panchang", "Birth Details & Panchanga", "जन्म विवरण एवं पंचांग"],
  ["core_charts", "D1, D9 & Chandra Kundali", "लग्न, नवांश एवं चंद्र कुंडली"],
  ["varga_charts", "All Divisional Charts", "समस्त विभागीय कुंडलियाँ"],
  ["planets_shadbala", "Planetary Positions & Shadbala", "ग्रह स्थिति एवं षड्बल"],
  ["bhava_analysis", "All 12 Bhava Analysis", "द्वादश भाव विश्लेषण"],
  ["yogas_doshas", "Yogas & Doshas", "प्रमुख योग एवं दोष"],
  ["ashtakavarga", "Ashtakavarga", "अष्टकवर्ग तालिका"],
  ["dasha_md_ad", "Vimshottari MD / AD", "विंशोत्तरी महादशा व अंतर्दशा"],
  ["dasha_pd_sookshma", "Pratyantar & Sookshma", "प्रत्यंतर एवं सूक्ष्म दशा"],
  ["dasha_yogini_chara", "Yogini & Chara Dasha", "योगिनी एवं चर दशा"],
  ["yearly_outlook", "Year-wise Predictions", "वार्षिक फलादेश (१० वर्ष)"],
  ["life_profile", "Marriage, Career & Life Profile", "जीवन विवरण (विवाह, करियर)"],
  ["jaimini", "Jaimini Analysis", "जैमिनी विश्लेषण"],
  ["remedies", "Remedies & Traditional Upaya", "शास्त्रीय उपाय"],
  ["provenance", "Detailed Source Provenance", "शास्त्र संदर्भ"]
];
let LIB_SUB = "kundalis";
let LIB_PRESETS = [];
let LIB_KUNDALIS = [];
let LIB_REPORTS = [];

function showLibSub(sub) {
  LIB_SUB = sub;
  for (const s of ["kundalis", "reports", "settings"]) {
    const el = document.getElementById("lib-sub-" + s);
    if (el) el.style.display = s === sub ? "block" : "none";
  }
}

function initLibraryShell() {
  const host = document.getElementById("tab-library");
  if (!host || host.dataset.lang === LANG) return;
  host.dataset.lang = LANG;
  const secBoxes = LIB_SECTIONS.map(([k, en, hi]) =>
    `<label style="display:flex; gap:6px; align-items:center; font-size:12px;"><input type="checkbox" class="lib-sec-cb" value="${k}" checked /> ${esc(LANG === "hi" ? hi : en)}</label>`
  ).join("");
  host.innerHTML = `
    <div style="display:flex; gap:8px; margin-bottom:12px; flex-wrap:wrap;">
      <button type="button" class="tab active" onclick="showLibSub('kundalis')">${LANG === "hi" ? "सहेजी गई कुंडलियाँ (Saved Kundalis)" : "Saved Kundalis"}</button>
      <button type="button" class="tab" onclick="showLibSub('reports')">${LANG === "hi" ? "बनाई गई रिपोर्ट (Generated Reports)" : "Generated Reports"}</button>
      <button type="button" class="tab" onclick="showLibSub('settings')">${LANG === "hi" ? "टेम्पलेट व PDF सेटिंग्स (Templates & Settings)" : "Templates & Settings"}</button>
    </div>
    <div id="lib-sub-kundalis">
      <div class="card" style="margin-bottom:10px;">
        <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center;">
          <input id="lib-save-name" type="text" placeholder="${LANG === "hi" ? "प्रोफ़ाइल नाम (जैसे: Client ABC)" : "Profile Name (e.g. Personal / Client)"}" style="min-width:180px;" />
          <input id="lib-save-mobile" type="text" placeholder="${LANG === "hi" ? "मोबाइल (वैकल्पिक)" : "Mobile (optional)"}" style="width:130px;" />
          <select id="lib-save-tag"><option value="Personal">Personal</option><option value="Family">Family</option><option value="Client">Client</option><option value="Research">Research</option></select>
          <button type="button" onclick="saveCurrentKundali()">${LANG === "hi" ? "वर्तमान कुंडली सहेजें" : "Save Current Kundali"}</button>
        </div>
      </div>
      <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center; margin-bottom:10px;">
        <input id="lib-search-q" type="text" placeholder="${LANG === "hi" ? "नाम, मोबाइल, DOB या ID खोजें..." : "Search name, mobile, DOB, ID..."}" oninput="loadLibrary()" style="flex:1; min-width:200px;" />
        <select id="lib-filter-tag" onchange="loadLibrary()"><option value="">All Tags</option><option value="Personal">Personal</option><option value="Family">Family</option><option value="Client">Client</option><option value="Research">Research</option></select>
        <label style="font-size:12px;"><input id="lib-show-arch" type="checkbox" onchange="loadLibrary()" /> ${LANG === "hi" ? "संग्रहीत दिखाएँ" : "Show Archived"}</label>
      </div>
      <div id="lib-kundali-list"></div>
      <div class="card" style="margin-top:10px;">
        <b>${LANG === "hi" ? "दो सहेजी गई कुंडलियों की तुलना" : "Compare Two Saved Kundalis"}</b>
        <div style="display:flex; gap:8px; flex-wrap:wrap; margin-top:6px;">
          <select id="cmp-a"></select><select id="cmp-b"></select>
          <button type="button" class="btn-sec" onclick="compareKundalis()">${LANG === "hi" ? "तुलना करें" : "Compare"}</button>
        </div>
        <div id="cmp-result" style="margin-top:8px;"></div>
      </div>
    </div>
    <div id="lib-sub-reports" style="display:none;">
      <div id="lib-report-list"></div>
      <div id="lib-report-detail" style="margin-top:10px;"></div>
    </div>
    <div id="lib-sub-settings" style="display:none;">
      <div class="card" style="margin-bottom:10px;">
        <b>${LANG === "hi" ? "PDF प्रीसेट चुनें" : "PDF Presets"}</b>
        <div style="display:flex; gap:8px; flex-wrap:wrap; margin-top:6px;">
          <select id="lib-preset-sel" onchange="applyPreset(this.value)"></select>
          <input id="lib-preset-name" type="text" placeholder="${LANG === "hi" ? "नया प्रीसेट नाम" : "New preset name"}" />
          <button type="button" class="btn-sec" onclick="saveCustomPreset()">${LANG === "hi" ? "प्रीसेट सहेजें" : "Save Preset"}</button>
        </div>
      </div>
      <div class="card" style="margin-bottom:10px;">
        <b>${LANG === "hi" ? "रिपोर्ट पहचान व श्रेय (Attribution)" : "Report Identity & Attribution"}</b>
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px; margin-top:6px;">
          <input id="cfg-title" type="text" value="Comprehensive Vedic Birth Horoscope" placeholder="Report Title" />
          <select id="cfg-type"><option>Complete Birth Horoscope</option><option>Quick Kundali</option><option>Professional Astrologer Report</option><option>Marriage and Compatibility</option><option>Career and Wealth</option><option>Education</option><option>Annual Outlook</option><option>Detailed Dasha Report</option></select>
          <input id="cfg-prep" type="text" value="Astrologer" placeholder="Prepared By" />
          <input id="cfg-rev" type="text" value="" placeholder="Reviewed By (Optional)" />
          <input id="cfg-org" type="text" value="ParasharChakshu Practice" placeholder="Organization / Practice" />
          <input id="cfg-wm" type="text" value="" placeholder="Watermark (e.g. DRAFT / CONFIDENTIAL)" />
        </div>
        <label style="font-size:12px; display:inline-flex; gap:6px; margin-top:8px;"><input id="cfg-print" type="checkbox" /> ${LANG === "hi" ? "प्रिंट-अनुकूल (कम स्याही)" : "Print-friendly (Reduced ink)"}</label>
      </div>
      <div class="card">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
          <b>${LANG === "hi" ? "रिपोर्ट अनुभाग चुनें (Dynamic Sections)" : "Select Report Contents"}</b>
          <div>
            <button type="button" class="btn-sec" style="font-size:11px; padding:3px 8px;" onclick="document.querySelectorAll('.lib-sec-cb').forEach(c=>c.checked=true)">Select All</button>
            <button type="button" class="btn-sec" style="font-size:11px; padding:3px 8px;" onclick="document.querySelectorAll('.lib-sec-cb').forEach(c=>c.checked=false)">Clear All</button>
          </div>
        </div>
        <div style="display:grid; grid-template-columns:repeat(auto-fill, minmax(220px, 1fr)); gap:6px;">${secBoxes}</div>
      </div>
    </div>`;
}

function getSelectedConfig() {
  const secs = Array.from(document.querySelectorAll(".lib-sec-cb:checked")).map(c => c.value);
  return {
    report_type: document.getElementById("cfg-type")?.value || "Complete Birth Horoscope",
    language: LANG,
    sections: secs,
    print_friendly: !!document.getElementById("cfg-print")?.checked,
    watermark: document.getElementById("cfg-wm")?.value || "",
  };
}

async function loadLibrary() {
  initLibraryShell();
  showLibSub(LIB_SUB);
  const q = encodeURIComponent(document.getElementById("lib-search-q")?.value || "");
  const tag = encodeURIComponent(document.getElementById("lib-filter-tag")?.value || "");
  const arch = !!document.getElementById("lib-show-arch")?.checked;
  const [kRes, rRes, pRes] = await Promise.all([
    fetch(`/v1/library/kundalis?q=${q}&tag=${tag}&include_archived=${arch}`),
    fetch("/v1/library/reports"),
    fetch("/v1/library/presets"),
  ]);
  LIB_KUNDALIS = kRes.ok ? await kRes.json() : [];
  LIB_REPORTS = rRes.ok ? await rRes.json() : [];
  LIB_PRESETS = pRes.ok ? await pRes.json() : [];

  const pSel = document.getElementById("lib-preset-sel");
  if (pSel) {
    pSel.innerHTML = LIB_PRESETS.map(p => `<option value="${esc(p.id)}">${esc(p.name)}</option>`).join("");
  }
  const opts = LIB_KUNDALIS.map(k => `<option value="${esc(k.id)}">${esc(k.name)} (${esc(k.dob)})</option>`).join("");
  const cmpA = document.getElementById("cmp-a");
  const cmpB = document.getElementById("cmp-b");
  if (cmpA) cmpA.innerHTML = opts;
  if (cmpB) cmpB.innerHTML = opts;

  const kBox = document.getElementById("lib-kundali-list");
  if (kBox) {
    kBox.innerHTML = LIB_KUNDALIS.length ? LIB_KUNDALIS.map(k => `
      <div class="card" style="margin-bottom:8px; display:flex; justify-content:space-between; flex-wrap:wrap; gap:8px; align-items:center;">
        <div>
          <b>${k.favourite ? "★ " : ""}${esc(k.name)}</b> <span class="muted">${esc(k.id)} · ${esc(k.dob)}</span>
          <div><span class="badge">${(k.tags || []).map(t => esc(t)).join(", ")}</span> ${k.archived ? '<span class="badge">Archived</span>' : ""}</div>
        </div>
        <div style="display:flex; gap:6px; flex-wrap:wrap;">
          <button type="button" class="btn-sec" onclick="loadKundaliIntoForm('${esc(k.id)}')">Open</button>
          <button type="button" onclick="generateReportFor('${esc(k.id)}')">${LANG === "hi" ? "रिपोर्ट बनाएँ" : "Generate Report"}</button>
          <button type="button" class="btn-sec" onclick="toggleFavKundali('${esc(k.id)}', ${!k.favourite})">★</button>
          <button type="button" class="btn-sec" onclick="dupKundali('${esc(k.id)}')">Duplicate</button>
          <button type="button" class="btn-sec" onclick="archiveKundali('${esc(k.id)}', ${!k.archived})">${k.archived ? "Unarchive" : "Archive"}</button>
          <button type="button" class="btn-sec" onclick="delKundali('${esc(k.id)}')">Delete</button>
        </div>
      </div>`).join("") : `<p class="muted">${LANG === "hi" ? "कोई सहेजी गई कुंडली नहीं। ऊपर 'वर्तमान कुंडली सहेजें' पर क्लिक करें।" : "No saved Kundalis yet. Click 'Save Current Kundali' above."}</p>`;
  }

  const rBox = document.getElementById("lib-report-list");
  if (rBox) {
    rBox.innerHTML = LIB_REPORTS.length ? LIB_REPORTS.map(r => `
      <div class="card" style="margin-bottom:8px; display:flex; justify-content:space-between; flex-wrap:wrap; gap:8px; align-items:center;">
        <div>
          <b>${esc(r.title)}</b> <span class="badge">v${esc(r.current_version)} · ${esc(r.status)}</span>
          <div class="muted">${esc(r.id)} · Profile: ${esc(r.kundali_id)} · ${esc(r.report_type)}</div>
        </div>
        <div style="display:flex; gap:6px; flex-wrap:wrap;">
          <a class="btn-sec" style="padding:5px 9px; text-decoration:none;" href="/v1/library/reports/${esc(r.id)}/pdf" target="_blank">Download PDF</a>
          <button type="button" class="btn-sec" onclick="viewReportHistory('${esc(r.id)}')">History</button>
          <button type="button" class="btn-sec" onclick="editEditorial('${esc(r.id)}')">Edit Notes</button>
          <button type="button" class="btn-sec" onclick="regenerateReport('${esc(r.id)}')">Regenerate</button>
          <button type="button" class="btn-sec" onclick="duplicateReport('${esc(r.id)}')">Duplicate</button>
          <button type="button" class="btn-sec" onclick="verifyReport('${esc(r.id)}')">Verify</button>
        </div>
      </div>`).join("") : `<p class="muted">${LANG === "hi" ? "अभी कोई रिपोर्ट नहीं बनी है।" : "No generated reports yet."}</p>`;
  }
}

async function saveCurrentKundali() {
  const b = payload();
  const name = document.getElementById("lib-save-name")?.value?.trim() || b.name || "Personal Kundali";
  const mobile = document.getElementById("lib-save-mobile")?.value?.trim() || "";
  const tag = document.getElementById("lib-save-tag")?.value || "Personal";
  await fetch("/v1/library/kundalis", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, mobile, birth: b, calc_config: { ayanamsa: b.ayanamsa, bhava_system: b.bhava_system }, tags: [tag] }),
  });
  await loadLibrary();
}

async function loadKundaliIntoForm(kid) {
  const k = LIB_KUNDALIS.find(x => x.id === kid);
  if (!k) return;
  const b = k.birth;
  document.getElementById("local").value = String(b.local || "").slice(0, 16);
  document.getElementById("lat").value = b.latitude;
  document.getElementById("lon").value = b.longitude;
  document.getElementById("zone").value = b.zone || "Asia/Kolkata";
  if (b.name) document.getElementById("name").value = b.name;
  await computeAll();
}

async function toggleFavKundali(kid, fav) {
  await fetch(`/v1/library/kundalis/${kid}`, { method: "PATCH", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ favourite: fav }) });
  await loadLibrary();
}
async function dupKundali(kid) {
  await fetch(`/v1/library/kundalis/${kid}/duplicate`, { method: "POST" });
  await loadLibrary();
}
async function archiveKundali(kid, arch) {
  await fetch(`/v1/library/kundalis/${kid}`, { method: "PATCH", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ archived: arch }) });
  await loadLibrary();
}
async function delKundali(kid) {
  if (!confirm("Delete this Kundali profile?")) return;
  await fetch(`/v1/library/kundalis/${kid}`, { method: "DELETE" });
  await loadLibrary();
}
async function compareKundalis() {
  const a = document.getElementById("cmp-a")?.value;
  const b = document.getElementById("cmp-b")?.value;
  if (!a || !b) return;
  const res = await fetch("/v1/library/kundalis/compare", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ kundali_id_a: a, kundali_id_b: b }) });
  const d = await res.json();
  document.getElementById("cmp-result").innerHTML = `<p><b>${esc(d.profile_a?.name)} vs ${esc(d.profile_b?.name)}</b>: ${esc(d.synastry?.summary?.[LANG] || d.synastry?.summary?.en || "")}</p>`;
}

async function generateReportFor(kid) {
  const cfg = getSelectedConfig();
  await fetch("/v1/library/reports", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      kundali_id: kid,
      title: document.getElementById("cfg-title")?.value || "Comprehensive Vedic Birth Horoscope",
      report_type: cfg.report_type,
      language: LANG,
      created_by: { name: document.getElementById("cfg-prep")?.value || "Astrologer" },
      reviewed_by: { name: document.getElementById("cfg-rev")?.value || null },
      organization: { name: document.getElementById("cfg-org")?.value || "ParasharChakshu Practice" },
      config: cfg,
    }),
  });
  showLibSub("reports");
  await loadLibrary();
}

async function viewReportHistory(rid) {
  const res = await fetch(`/v1/library/reports/${rid}`);
  const r = await res.json();
  const rows = (r.versions || []).map(v => `<li><b>v${esc(v.version)}</b> [${esc(v.mode)}] — ${esc(v.created_at.slice(0, 19))} · <code>${esc(v.data_hash.slice(0, 16))}</code></li>`).join("");
  document.getElementById("lib-report-detail").innerHTML = `<div class="card"><b>${esc(r.title)} (${esc(r.id)}) — Version History</b><ul>${rows}</ul></div>`;
}
async function editEditorial(rid) {
  const summary = prompt("Executive Summary / Editorial Note:");
  if (summary === null) return;
  await fetch(`/v1/library/reports/${rid}/edit-editorial`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ editorial: { executive_summary: summary } }),
  });
  await loadLibrary();
}
async function regenerateReport(rid) {
  await fetch(`/v1/library/reports/${rid}/regenerate`, { method: "POST" });
  await loadLibrary();
}
async function duplicateReport(rid) {
  await fetch(`/v1/library/reports/${rid}/duplicate`, { method: "POST" });
  await loadLibrary();
}
async function verifyReport(rid) {
  const res = await fetch(`/v1/reports/verify/${rid}`);
  const d = await res.json();
  document.getElementById("lib-report-detail").innerHTML = `<div class="card"><b>Authenticity Verified:</b> ${esc(d.report_id)} v${esc(d.version)} · Hash: <code>${esc(d.data_hash)}</code></div>`;
}
function applyPreset(pid) {
  const p = LIB_PRESETS.find(x => x.id === pid);
  if (!p) return;
  const secs = new Set(p.config?.sections || []);
  document.querySelectorAll(".lib-sec-cb").forEach(cb => { cb.checked = secs.has(cb.value); });
  if (p.config?.report_type && document.getElementById("cfg-type")) document.getElementById("cfg-type").value = p.config.report_type;
  if (document.getElementById("cfg-print")) document.getElementById("cfg-print").checked = !!p.config?.print_friendly;
}
async function saveCustomPreset() {
  const name = document.getElementById("lib-preset-name")?.value?.trim();
  if (!name) return;
  await fetch("/v1/library/presets", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ name, config: getSelectedConfig() }) });
  await loadLibrary();
}

applyLabels();
computeAll();
</script>
</body>
</html>
"""
