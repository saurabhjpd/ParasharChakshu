"""Bilingual (en/hi) single-page UI for Parashar Chakshu (FR-701..710)."""

UI_HTML = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Parashar Chakshu — पराशर चक्षु</title>
  <style>
    :root { --bg: #0f172a; --card: #1e293b; --ink: #f8fafc; --muted: #94a3b8; --accent: #f59e0b; --border: #334155; }
    * { box-sizing: border-box; }
    body { margin: 0; font-family: system-ui, -apple-system, sans-serif; background: var(--bg); color: var(--ink); }
    header { display: flex; justify-content: space-between; align-items: center; padding: 14px 24px; border-bottom: 1px solid var(--border); background: #0b1220; }
    h1 { margin: 0; font-size: 1.2rem; color: var(--accent); }
    .wrap { max-width: 1200px; margin: 0 auto; padding: 20px; display: grid; grid-template-columns: 340px 1fr; gap: 20px; }
    @media (max-width: 900px) { .wrap { grid-template-columns: 1fr; } }
    .card { background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 16px; }
    label { display: block; font-size: 0.8rem; color: var(--muted); margin: 10px 0 4px; }
    input, select, button { width: 100%; padding: 8px 10px; border-radius: 6px; border: 1px solid var(--border); background: #0f172a; color: var(--ink); font-size: 0.9rem; }
    button { background: var(--accent); color: #0f172a; font-weight: 600; border: none; cursor: pointer; margin-top: 12px; }
    button.secondary { background: #334155; color: var(--ink); margin-top: 8px; }
    .row { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
    .tabs { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 12px; }
    .tab { width: auto; margin: 0; padding: 6px 12px; background: #0f172a; color: var(--muted); border: 1px solid var(--border); }
    .tab.active { background: var(--accent); color: #0f172a; border-color: var(--accent); }
    table { width: 100%; border-collapse: collapse; font-size: 0.85rem; }
    th, td { text-align: left; padding: 6px 8px; border-bottom: 1px solid var(--border); }
    th { color: var(--muted); font-weight: 600; }
    .svg-box { background: #fff; border-radius: 8px; padding: 12px; max-width: 460px; margin: 0 auto; }
    .badge { display: inline-block; padding: 2px 6px; border-radius: 4px; font-size: 0.75rem; background: #334155; margin-right: 4px; }
    .places { position: relative; }
    .place-list { position: absolute; z-index: 10; width: 100%; background: #0f172a; border: 1px solid var(--border); border-radius: 6px; max-height: 160px; overflow: auto; }
    .place-item { padding: 6px 10px; cursor: pointer; font-size: 0.85rem; }
    .place-item:hover { background: #334155; }
    .muted { color: var(--muted); font-size: 0.82rem; }
  </style>
</head>
<body>
<header>
  <h1 id="app-title">Parashar Chakshu</h1>
  <div style="display:flex;gap:8px;align-items:center;">
    <button id="lang-btn" class="tab active" onclick="toggleLang()">EN / हिन्दी</button>
  </div>
</header>
<div class="wrap">
  <div class="card">
    <div class="places">
      <label id="lbl-place">Place Search (Offline Gazetteer)</label>
      <input id="place-q" placeholder="Delhi, Mumbai, London..." oninput="searchPlaces(this.value)" />
      <div id="place-list" class="place-list" style="display:none;"></div>
    </div>
    <label id="lbl-local">Birth Date &amp; Time (Local)</label>
    <input id="local" type="datetime-local" value="1990-05-15T10:30" />
    <div class="row">
      <div><label id="lbl-lat">Latitude</label><input id="lat" type="number" step="0.0001" value="28.6139" /></div>
      <div><label id="lbl-lon">Longitude</label><input id="lon" type="number" step="0.0001" value="77.2090" /></div>
    </div>
    <label id="lbl-zone">Timezone (IANA)</label>
    <input id="zone" value="Asia/Kolkata" />
    <div class="row">
      <div>
        <label id="lbl-ay">Ayanamsa</label>
        <select id="ayanamsa">
          <option value="LAHIRI">LAHIRI</option>
          <option value="RAMAN">RAMAN</option>
          <option value="KP">KP</option>
          <option value="FAGAN_BRADLEY">FAGAN_BRADLEY</option>
          <option value="TRUE_CHITRAPAKSHA">TRUE_CHITRAPAKSHA</option>
        </select>
      </div>
      <div>
        <label id="lbl-bhava">Bhava System</label>
        <select id="bhava">
          <option value="SRIPATI">SRIPATI</option>
          <option value="EQUAL">EQUAL</option>
          <option value="PLACIDUS">PLACIDUS</option>
        </select>
      </div>
    </div>
    <label id="lbl-name">Name (Validation only, never stored)</label>
    <input id="name" placeholder="Optional" />
    <button id="btn-gen" onclick="computeAll()">Compute Kundali</button>
    <button id="btn-pdf" class="secondary" onclick="downloadPdf()">Download PDF Report</button>
    <p id="status" class="muted"></p>
  </div>

  <div class="card">
    <div class="tabs">
      <button class="tab active" onclick="showTab('charts', this)" id="t-charts">Charts</button>
      <button class="tab" onclick="showTab('planets', this)" id="t-planets">Planets &amp; Dasha</button>
      <button class="tab" onclick="showTab('panchang', this)" id="t-panchang">Panchang &amp; Avakhada</button>
      <button class="tab" onclick="showTab('kb', this)" id="t-kb">Knowledge Bank</button>
      <button class="tab" onclick="showTab('forecast', this)" id="t-forecast">Forecast (1 yr)</button>
    </div>
    <div id="tab-charts">
      <div class="tabs">
        <button class="tab active" onclick="selectChart('D1', this)">D1</button>
        <button class="tab" onclick="selectChart('CHANDRA', this)">CHANDRA</button>
        <button class="tab" onclick="selectChart('D9', this)">D9</button>
        <button class="tab" onclick="selectChart('CHALIT', this)">CHALIT</button>
      </div>
      <div id="svg-box" class="svg-box"></div>
      <p id="manifest-line" class="muted"></p>
    </div>
    <div id="tab-planets" style="display:none;"></div>
    <div id="tab-panchang" style="display:none;"></div>
    <div id="tab-kb" style="display:none;"></div>
    <div id="tab-forecast" style="display:none;"></div>
  </div>
</div>

<script>
const I18N = {
  en: {
    title: "Parashar Chakshu — Bilingual Kundali Engine",
    place: "Place Search (Offline Gazetteer)",
    local: "Birth Date & Time (Local)",
    lat: "Latitude", lon: "Longitude", zone: "Timezone (IANA)",
    ay: "Ayanamsa", bhava: "Bhava System", name: "Name (Validation only)",
    gen: "Compute Kundali", pdf: "Download PDF Report",
    charts: "Charts", planets: "Planets & Dasha", panchang: "Panchang & Avakhada",
    kb: "Knowledge Bank", forecast: "Forecast (1 yr)"
  },
  hi: {
    title: "पराशर चक्षु — द्विभाषी कुंडली इंजन",
    place: "स्थान खोजें (ऑफ़लाइन गज़ेटियर)",
    local: "जन्म तिथि और समय (स्थानीय)",
    lat: "अक्षांश", lon: "देशांतर", zone: "समय क्षेत्र (IANA)",
    ay: "अयनांश", bhava: "भाव प्रणाली", name: "नाम (केवल सत्यापन)",
    gen: "कुंडली बनाएँ", pdf: "PDF रिपोर्ट डाउनलोड करें",
    charts: "कुंडली चक्र", planets: "ग्रह एवं दशा", panchang: "पंचांग एवं अवकहड़ा",
    kb: "ज्ञान कोश (BPHS)", forecast: "गोचर पूर्वानुमान (1 वर्ष)"
  }
};
let LANG = "en", CHART = "D1", DATA = null, KB = null, SVGS = {}, FORECAST = null;

function payload() {
  const localVal = document.getElementById("local").value;
  return {
    local: localVal.length === 16 ? localVal + ":00" : localVal,
    latitude: parseFloat(document.getElementById("lat").value),
    longitude: parseFloat(document.getElementById("lon").value),
    zone: document.getElementById("zone").value,
    ayanamsa: document.getElementById("ayanamsa").value,
    bhava_system: document.getElementById("bhava").value,
    name: document.getElementById("name").value || null
  };
}

async function searchPlaces(q) {
  const box = document.getElementById("place-list");
  if (!q || q.length < 2) { box.style.display = "none"; return; }
  const res = await fetch("/v1/places?q=" + encodeURIComponent(q));
  const list = await res.json();
  box.innerHTML = list.map((p, i) => `<div class="place-item" onclick='pickPlace(${JSON.stringify(p)})'>${p.name}, ${p.region} (${p.country})</div>`).join("");
  box.style.display = list.length ? "block" : "none";
}

function pickPlace(p) {
  document.getElementById("place-q").value = `${p.name}, ${p.country}`;
  document.getElementById("lat").value = p.latitude;
  document.getElementById("lon").value = p.longitude;
  document.getElementById("zone").value = p.zone;
  document.getElementById("place-list").style.display = "none";
}

function toggleLang() {
  LANG = LANG === "en" ? "hi" : "en";
  const t = I18N[LANG];
  document.getElementById("app-title").textContent = t.title;
  document.getElementById("lbl-place").textContent = t.place;
  document.getElementById("lbl-local").textContent = t.local;
  document.getElementById("lbl-lat").textContent = t.lat;
  document.getElementById("lbl-lon").textContent = t.lon;
  document.getElementById("lbl-zone").textContent = t.zone;
  document.getElementById("lbl-ay").textContent = t.ay;
  document.getElementById("lbl-bhava").textContent = t.bhava;
  document.getElementById("lbl-name").textContent = t.name;
  document.getElementById("btn-gen").textContent = t.gen;
  document.getElementById("btn-pdf").textContent = t.pdf;
  document.getElementById("t-charts").textContent = t.charts;
  document.getElementById("t-planets").textContent = t.planets;
  document.getElementById("t-panchang").textContent = t.panchang;
  document.getElementById("t-kb").textContent = t.kb;
  document.getElementById("t-forecast").textContent = t.forecast;
  renderAll(); // FR-710: switch language without recomputing
}

function showTab(name, btn) {
  for (const id of ["charts", "planets", "panchang", "kb", "forecast"]) {
    document.getElementById("tab-" + id).style.display = id === name ? "block" : "none";
  }
  btn.parentElement.querySelectorAll(".tab").forEach(b => b.classList.remove("active"));
  btn.classList.add("active");
}

function selectChart(kind, btn) {
  CHART = kind;
  btn.parentElement.querySelectorAll(".tab").forEach(b => b.classList.remove("active"));
  btn.classList.add("active");
  renderChart();
}

function renderChart() {
  if (!DATA) return;
  document.getElementById("svg-box").innerHTML = SVGS[`${CHART}_${LANG}`] || "";
  document.getElementById("manifest-line").textContent =
    `Fingerprint: ${DATA.manifest.fingerprint.slice(0, 16)}... | Ayanamsa: ${DATA.manifest.config.ayanamsa} (${DATA.manifest.config.ayanamsa_value}°) | Bhava: ${DATA.manifest.config.bhava_system}`;
}

function renderAll() {
  if (!DATA) return;
  renderChart();
  const pRows = DATA.planets.map(p => `<tr><td>${p.id}</td><td>${p.sign_name}</td><td>${p.degree}</td><td>${p.nakshatra_name} (${p.pada})</td><td>H${p.house_whole} / C${p.house_chalit}</td><td>${p.dignity}${p.retrograde ? " (R)" : ""}${p.combust ? " (C)" : ""}</td></tr>`).join("");
  const dRows = DATA.dasha.periods.filter(r => r.level === 1).map(r => `<tr><td>${r.lords[0]}</td><td>${r.start.slice(0,10)}</td><td>${r.end.slice(0,10)}</td></tr>`).join("");
  document.getElementById("tab-planets").innerHTML =
    `<table><tr><th>Body</th><th>Sign</th><th>Deg</th><th>Nakshatra</th><th>House</th><th>Status</th></tr>${pRows}</table>` +
    `<h3 style="margin-top:14px;">Vimshottari Mahadasha (${DATA.dasha.birth_lord}, bal ${DATA.dasha.balance_years}y)</h3><table><tr><th>Lord</th><th>Start</th><th>End</th></tr>${dRows}</table>`;

  const pan = DATA.panchang, av = DATA.avakhada;
  document.getElementById("tab-panchang").innerHTML =
    `<p><b>Vara:</b> ${pan.vara.name[LANG]} | <b>Tithi:</b> ${pan.tithi.name[LANG]} | <b>Yoga:</b> ${pan.yoga.name[LANG]} | <b>Karana:</b> ${pan.karana.name[LANG]}</p>` +
    `<p><b>Naam Akshar:</b> ${DATA.naam_akshar[LANG]}</p>` +
    `<table><tr><th>Rashi</th><td>${av.rashi[LANG]}</td><th>Lord</th><td>${av.rashi_lord[LANG]}</td></tr>` +
    `<tr><th>Varna</th><td>${av.varna[LANG]}</td><th>Vashya</th><td>${av.vashya[LANG]}</td></tr>` +
    `<tr><th>Yoni</th><td>${av.yoni[LANG]}</td><th>Gana</th><td>${av.gana[LANG]}</td></tr>` +
    `<tr><th>Nadi</th><td>${av.nadi[LANG]}</td><th>Tatva</th><td>${av.tatva[LANG]}</td></tr>` +
    `<tr><th>Paya</th><td>${av.paya[LANG]}</td><th>Yunja</th><td>${av.yunja[LANG]}</td></tr></table>`;

  if (KB) {
    document.getElementById("tab-kb").innerHTML =
      `<p class="muted">KB Release: ${KB.kb_release_hash.slice(0, 16)}... | School: ${KB.school_precedence.join(" > ")}</p>` +
      KB.statements.map(s => `<div style="margin:8px 0;padding:8px;border:1px solid var(--border);border-radius:6px;"><span class="badge">${s.rule_id}</span><span class="badge">${s.tier}</span> ${s.text[LANG]}</div>`).join("");
  }
  if (FORECAST) {
    const evRows = FORECAST.events.slice(0, 40).map(e => `<tr><td>${e.utc.slice(0,16)}</td><td>${e.body}</td><td>${e.type}</td><td>${e.sign || ""}</td><td>${e.house_from_lagna || ""}</td></tr>`).join("");
    document.getElementById("tab-forecast").innerHTML =
      `<p class="muted">Events: ${FORECAST.events.length} | Sade Sati intervals: ${FORECAST.sade_sati_intervals.length} | Double transit windows: ${FORECAST.double_transit_windows.length}</p>` +
      `<table><tr><th>UTC</th><th>Body</th><th>Type</th><th>Sign</th><th>House</th></tr>${evRows}</table>`;
  }
}

async function computeAll() {
  const st = document.getElementById("status");
  st.textContent = "Computing...";
  const body = JSON.stringify(payload());
  const hdr = { "Content-Type": "application/json" };
  const [kRes, kbRes, fRes] = await Promise.all([
    fetch("/v1/kundali", { method: "POST", headers: hdr, body }),
    fetch("/v1/kundali/interpret", { method: "POST", headers: hdr, body }),
    fetch("/v1/forecast", { method: "POST", headers: hdr, body }),
  ]);
  if (!kRes.ok) { st.textContent = "Error: " + await kRes.text(); return; }
  DATA = await kRes.json();
  KB = await kbRes.json();
  FORECAST = await fRes.json();
  // Pre-fetch both EN & HI SVGs so FR-710 language toggle needs zero recompute
  const charts = ["D1", "CHANDRA", "D9", "CHALIT"];
  await Promise.all(charts.flatMap(ch => ["en", "hi"].map(async l => {
    const r = await fetch(`/v1/kundali/chart.svg?chart=${ch}&lang=${l}&devanagari_digits=${l === "hi"}`, { method: "POST", headers: hdr, body });
    SVGS[`${ch}_${l}`] = await r.text();
  })));
  st.textContent = "Ready.";
  renderAll();
}

async function downloadPdf() {
  const res = await fetch("/v1/kundali/report.pdf", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload())
  });
  const blob = await res.blob();
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "kundali-report.pdf";
  a.click();
}

computeAll();
</script>
</body>
</html>
"""
