"""Bilingual (en/hi) light-theme Jyotish Intelligence Workspace UI for Parashar Chakshu (FR-701..710)."""

from __future__ import annotations

UI_HTML = """<!doctype html>
<html lang="hi">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>पराशर चक्षु — Parashar Chakshu</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <style>
    :root {
      --surface: #FFFFFF;
      --workspace: #F5F7FA;
      --surface-subtle: #F8FAFC;
      --ink: #172033;
      --muted: #64748B;
      --border: #E2E8F0;
      --border-strong: #CBD5E1;
      --accent: #8F5D0A;
      --accent-hover: #734A08;
      --accent-soft: rgba(143, 93, 10, 0.10);
      --accent-border: rgba(143, 93, 10, 0.45);
      --ok: #15803D;
      --ok-bg: #DCFCE7;
      --warn: #B45309;
      --warn-bg: #FEF3C7;
      --err: #B91C1C;
      --err-bg: #FEE2E2;
      --radius-sm: 8px;
      --radius-md: 10px;
      --radius-lg: 12px;
      --space-1: 8px;
      --space-2: 16px;
      --space-3: 24px;
    }

    * { box-sizing: border-box; }
    html, body { height: 100%; overflow-x: clip; }
    body {
      margin: 0;
      font-family: "Noto Sans Devanagari", -apple-system, BlinkMacSystemFont, "SF Pro Text", "Segoe UI", system-ui, sans-serif;
      background: var(--workspace);
      color: var(--ink);
      line-height: 1.5;
      font-size: 14px;
      -webkit-font-smoothing: antialiased;
    }

    /* Header & Primary Navigation */
    .topbar {
      position: sticky;
      top: 0;
      z-index: 30;
      background: var(--surface);
      border-bottom: 1px solid var(--border);
      padding: 10px 20px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      flex-wrap: wrap;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 12px;
      min-width: 0;
    }
    .brand-mark {
      width: 32px;
      height: 32px;
      border-radius: var(--radius-sm);
      border: 1px solid var(--accent-border);
      background: var(--accent-soft);
      color: var(--accent);
      display: inline-flex;
      align-items: center;
      justify-content: center;
      font-weight: 700;
      font-size: 15px;
      flex-shrink: 0;
    }
    .brand-text h1 {
      margin: 0;
      font-size: 15px;
      font-weight: 700;
      letter-spacing: -0.01em;
      color: var(--ink);
      line-height: 1.2;
    }
    .brand-sub {
      font-size: 11px;
      color: var(--muted);
      display: block;
    }

    .primary-nav {
      display: flex;
      align-items: center;
      gap: 4px;
      flex-wrap: wrap;
      background: var(--workspace);
      padding: 4px;
      border-radius: var(--radius-md);
      border: 1px solid var(--border);
    }
    .mod-btn {
      appearance: none;
      border: 1px solid transparent;
      background: transparent;
      color: var(--muted);
      font-family: inherit;
      font-size: 13px;
      font-weight: 500;
      padding: 6px 12px;
      border-radius: 7px;
      cursor: pointer;
      transition: background 0.15s, color 0.15s, border-color 0.15s;
      white-space: nowrap;
      width: auto;
      margin: 0;
    }
    .mod-btn:hover {
      color: var(--ink);
      background: rgba(255, 255, 255, 0.7);
    }
    .mod-btn.active {
      background: var(--surface);
      color: var(--ink);
      border-color: var(--border);
      font-weight: 600;
    }
    .mod-btn.active::before {
      content: "";
      display: inline-block;
      width: 6px;
      height: 6px;
      border-radius: 50%;
      background: var(--accent);
      margin-right: 6px;
      vertical-align: middle;
    }

    .hdr-actions {
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }
    .status-pill {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 4px 10px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: var(--surface-subtle);
      font-size: 11px;
      color: var(--muted);
      white-space: nowrap;
    }
    .status-dot {
      width: 7px;
      height: 7px;
      border-radius: 50%;
      background: var(--muted);
    }
    .status-dot.ok { background: var(--ok); }
    .status-dot.warn { background: var(--warn); }
    .status-dot.err { background: var(--err); }

    .seg {
      display: inline-flex;
      background: var(--workspace);
      border: 1px solid var(--border);
      border-radius: var(--radius-sm);
      padding: 2px;
    }
    .seg button {
      width: auto;
      margin: 0;
      padding: 4px 10px;
      border: none;
      background: transparent;
      color: var(--muted);
      font-size: 12px;
      font-weight: 500;
      border-radius: 6px;
      cursor: pointer;
    }
    .seg button.active {
      background: var(--surface);
      color: var(--ink);
      font-weight: 600;
      border: 1px solid var(--border);
    }

    .hdr-btn, .hdr-select {
      width: auto;
      margin: 0;
      padding: 5px 10px;
      border-radius: var(--radius-sm);
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--ink);
      font-size: 12px;
      font-weight: 500;
      cursor: pointer;
    }
    .hdr-btn.active {
      border-color: var(--accent-border);
      background: var(--accent-soft);
      color: var(--ink);
      font-weight: 600;
    }

    /* Three-Zone Desktop Workspace */
    .workspace {
      max-width: 1560px;
      margin: 0 auto;
      padding: var(--space-2);
      display: grid;
      grid-template-columns: 312px minmax(0, 1fr) 324px;
      gap: var(--space-2);
      align-items: start;
    }
    .workspace.hide-left { grid-template-columns: minmax(0, 1fr) 324px; }
    .workspace.hide-right { grid-template-columns: 312px minmax(0, 1fr); }
    .workspace.hide-left.hide-right { grid-template-columns: minmax(0, 1fr); }
    .workspace.hide-left .left-pane { display: none; }
    .workspace.hide-right .right-pane { display: none; }

    @media (max-width: 1220px) {
      .workspace,
      .workspace.hide-right { grid-template-columns: 300px minmax(0, 1fr); }
      .right-pane { grid-column: 1 / -1; }
    }
    @media (max-width: 860px) {
      .topbar { padding: 10px 12px; }
      .workspace,
      .workspace.hide-left,
      .workspace.hide-right,
      .workspace.hide-left.hide-right { grid-template-columns: 1fr; padding: 8px; gap: 12px; }
      .left-pane { order: 0; }
      .center-pane { order: 1; padding: 12px; }
      .right-pane { order: 2; }
      .canvas-stage { padding: 8px; }
      .svg-box { padding: 8px; max-width: 100%; }
    }

    .panel {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-lg);
      padding: var(--space-2);
    }
    .pane-hdr {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      padding-bottom: 10px;
      margin-bottom: 12px;
      border-bottom: 1px solid var(--border);
    }
    .pane-title {
      margin: 0;
      font-size: 14px;
      font-weight: 700;
      color: var(--ink);
    }
    .icon-btn {
      width: auto;
      margin: 0;
      padding: 4px 8px;
      border-radius: 6px;
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--muted);
      font-size: 12px;
      cursor: pointer;
    }
    .icon-btn:hover { color: var(--ink); background: var(--workspace); }

    /* Form Controls */
    label {
      display: block;
      font-size: 12px;
      font-weight: 500;
      color: var(--muted);
      margin: 10px 0 4px;
    }
    .req::after { content: " *"; color: var(--accent); font-weight: 700; }
    input, select, button {
      font-family: inherit;
    }
    input, select {
      width: 100%;
      padding: 8px 10px;
      border-radius: var(--radius-sm);
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--ink);
      font-size: 13px;
      transition: border-color 0.15s;
    }
    input:focus, select:focus {
      outline: none;
      border-color: var(--accent);
    }
    input[type="checkbox"] { width: auto; margin-right: 6px; vertical-align: middle; }
    .chk-row { display: flex; align-items: center; gap: 6px; margin-top: 10px; font-size: 12px; color: var(--muted); }
    .chk-row label { margin: 0; display: inline; cursor: pointer; }
    .row { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
    .field-hint { font-size: 11px; color: var(--muted); margin-top: 4px; }

    button {
      width: 100%;
      padding: 9px 12px;
      border-radius: var(--radius-sm);
      border: 1px solid var(--accent);
      background: var(--accent);
      color: #FFFFFF;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      margin-top: 12px;
      transition: background 0.15s, border-color 0.15s;
    }
    button:hover { background: var(--accent-hover); border-color: var(--accent-hover); }
    button.secondary, .btn-sec {
      background: var(--surface);
      color: var(--ink);
      border: 1px solid var(--border);
      margin-top: 0;
      font-weight: 500;
    }
    button.secondary:hover, .btn-sec:hover { background: var(--workspace); border-color: var(--border-strong); }
    button:focus-visible, input:focus-visible, select:focus-visible, [tabindex]:focus-visible {
      outline: 2px solid var(--accent);
      outline-offset: 2px;
    }

    .btn-row {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 8px;
      margin-top: 8px;
    }
    .btn-row button { margin-top: 0; padding: 7px 8px; font-size: 12px; }

    details.acc {
      margin-top: 12px;
      border: 1px solid var(--border);
      border-radius: var(--radius-sm);
      background: var(--surface-subtle);
      padding: 8px 10px;
    }
    details.acc summary {
      cursor: pointer;
      font-size: 12px;
      font-weight: 600;
      color: var(--ink);
      list-style: none;
      display: flex;
      align-items: center;
      justify-content: space-between;
    }
    details.acc summary::-webkit-details-marker { display: none; }
    details.acc summary::after { content: "▾"; color: var(--muted); font-size: 11px; }
    details.acc[open] summary::after { content: "▴"; }
    details.acc .acc-body { padding-top: 6px; }

    .places { position: relative; }
    .place-list {
      position: absolute;
      z-index: 20;
      width: 100%;
      background: var(--surface);
      border: 1px solid var(--border-strong);
      border-radius: var(--radius-sm);
      max-height: 200px;
      overflow: auto;
      margin-top: 2px;
    }
    .place-item {
      padding: 8px 10px;
      cursor: pointer;
      font-size: 12px;
      border-bottom: 1px solid var(--border);
    }
    .place-item:last-child { border-bottom: none; }
    .place-item:hover { background: var(--workspace); }

    .dirty-banner {
      margin-top: 10px;
      padding: 8px 10px;
      border-radius: var(--radius-sm);
      background: var(--warn-bg);
      border: 1px solid #FDE68A;
      color: var(--warn);
      font-size: 12px;
      display: none;
    }
    .error-box {
      margin-top: 8px;
      padding: 8px 10px;
      border-radius: var(--radius-sm);
      background: var(--err-bg);
      border: 1px solid #FECACA;
      color: var(--err);
      font-size: 12px;
    }
    .muted { color: var(--muted); font-size: 12px; }

    /* Sub-tabs & Chart Selector */
    .subtabs {
      display: flex;
      align-items: center;
      gap: 6px;
      flex-wrap: wrap;
      margin-bottom: 14px;
      padding-bottom: 10px;
      border-bottom: 1px solid var(--border);
    }
    .tab {
      width: auto;
      margin: 0;
      padding: 6px 12px;
      border-radius: var(--radius-sm);
      background: var(--surface);
      color: var(--muted);
      border: 1px solid var(--border);
      font-size: 12px;
      font-weight: 500;
      cursor: pointer;
    }
    .tab:hover { color: var(--ink); background: var(--workspace); }
    .tab.active {
      background: var(--accent-soft);
      color: var(--ink);
      border-color: var(--accent);
      font-weight: 600;
    }

    .chart-toolbar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      flex-wrap: wrap;
      margin-bottom: 12px;
    }
    .chart-controls {
      display: flex;
      align-items: center;
      gap: 6px;
      flex-wrap: wrap;
    }
    .varga-select {
      width: auto;
      padding: 5px 10px;
      font-size: 12px;
    }

    /* Central Kundali Canvas */
    .canvas-stage {
      background: var(--surface-subtle);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      padding: var(--space-2);
      display: flex;
      flex-direction: column;
      align-items: center;
      overflow: auto;
    }
    .svg-box {
      background: var(--surface);
      color: var(--ink);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      padding: 16px;
      width: 100%;
      max-width: 540px;
      margin: 0 auto;
      transition: transform 0.15s ease;
      transform-origin: top center;
    }
    .svg-box svg {
      display: block;
      width: 100%;
      height: auto;
    }
    .svg-box svg polygon[data-house] {
      cursor: pointer;
      transition: fill 0.12s;
      fill: transparent;
      stroke: #334155;
      stroke-width: 1.75;
    }
    .svg-box svg polygon[data-house]:hover {
      fill: rgba(197, 139, 40, 0.08);
    }
    .svg-box svg polygon[data-house].selected-house {
      fill: rgba(197, 139, 40, 0.16);
      stroke: var(--accent);
      stroke-width: 2.4;
    }
    .svg-box svg text[data-rashi] {
      fill: var(--muted);
      font-size: 14px;
      font-weight: 700;
      cursor: pointer;
    }
    .svg-box svg text[data-planet] {
      fill: var(--ink);
      font-size: 17px;
      font-weight: 700;
      cursor: pointer;
    }
    .svg-box svg text[data-planet="AS"] {
      fill: var(--accent);
    }
    .svg-box svg text[data-planet]:hover {
      fill: var(--accent-hover);
    }

    .legend {
      margin-top: 12px;
      padding: 8px 12px;
      border: 1px solid var(--border);
      border-radius: var(--radius-sm);
      background: var(--surface);
      font-size: 12px;
      color: var(--muted);
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      width: 100%;
    }
    .legend strong { color: var(--ink); }

    .below-chart {
      margin-top: var(--space-2);
      display: grid;
      grid-template-columns: 1fr;
      gap: var(--space-2);
    }
    .section-box {
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      padding: 12px 14px;
      background: var(--surface);
    }
    .section-box h3 {
      margin: 0 0 10px;
      font-size: 13px;
      font-weight: 700;
      color: var(--ink);
    }

    /* Tables */
    .table-wrap { overflow-x: auto; }
    table { width: 100%; border-collapse: collapse; font-size: 13px; }
    th, td { text-align: left; padding: 7px 8px; border-bottom: 1px solid var(--border); }
    th { color: var(--muted); font-weight: 600; font-size: 12px; background: var(--surface-subtle); }
    tr.clickable { cursor: pointer; }
    tr.clickable:hover, tr.clickable.selected { background: var(--accent-soft); }

    /* Badges & Cards */
    .badge {
      display: inline-block;
      padding: 2px 8px;
      border-radius: 999px;
      font-size: 11px;
      font-weight: 600;
      background: var(--workspace);
      color: var(--ink);
      border: 1px solid var(--border);
      margin-right: 4px;
    }
    .badge.ok { background: var(--ok-bg); color: var(--ok); border-color: #BBF7D0; }
    .badge.warn { background: var(--warn-bg); color: var(--warn); border-color: #FDE68A; }
    .badge.err { background: var(--err-bg); color: var(--err); border-color: #FECACA; }
    .badge.accent { background: var(--accent-soft); color: var(--accent-hover); border-color: var(--accent-border); }

    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      padding: 14px;
    }
    .rule-card {
      margin: 8px 0;
      padding: 10px 12px;
      border: 1px solid var(--border);
      border-radius: var(--radius-sm);
      background: var(--surface);
    }
    .dasha-sub {
      margin-top: 12px;
      padding-left: 12px;
      border-left: 2px solid var(--accent);
    }

    /* Right Inspector */
    .house-pills {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 4px;
      margin-bottom: 12px;
    }
    .planet-pills {
      display: grid;
      grid-template-columns: repeat(5, 1fr);
      gap: 4px;
      margin-bottom: 12px;
    }
    .pill-btn {
      width: 100%;
      margin: 0;
      padding: 5px 4px;
      border-radius: 6px;
      border: 1px solid var(--border);
      background: var(--surface-subtle);
      color: var(--ink);
      font-size: 11px;
      font-weight: 500;
      cursor: pointer;
      text-align: center;
    }
    .pill-btn:hover { background: var(--workspace); }
    .pill-btn.active {
      background: var(--accent-soft);
      border-color: var(--accent);
      color: var(--ink);
      font-weight: 700;
    }
    .kv-list {
      display: grid;
      grid-template-columns: 1fr;
      gap: 6px;
    }
    .kv-item {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      gap: 8px;
      padding: 6px 0;
      border-bottom: 1px solid var(--border);
      font-size: 12px;
    }
    .kv-item:last-child { border-bottom: none; }
    .kv-k { color: var(--muted); }
    .kv-v { color: var(--ink); font-weight: 600; text-align: right; }

    /* Modal */
    .modal-backdrop {
      position: fixed;
      inset: 0;
      z-index: 50;
      background: rgba(23, 32, 51, 0.35);
      display: none;
      align-items: center;
      justify-content: center;
      padding: 16px;
    }
    .modal-backdrop.open { display: flex; }
    .modal {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-lg);
      padding: 20px;
      width: 100%;
      max-width: 460px;
    }
    .modal-hdr {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 12px;
      padding-bottom: 10px;
      border-bottom: 1px solid var(--border);
    }

    /* Pro-mode visibility */
    body.mode-standard .pro-only { display: none !important; }

    @media print {
      @page { size: auto; margin: 12mm; }
      body { background: #fff; color: #000; }
      .topbar, .left-pane, .right-pane, .subtabs, .chart-toolbar, .btn-row, #status, #error-box, .dirty-banner { display: none !important; }
      .workspace { display: block; padding: 0; max-width: none; }
      .panel, .card, .section-box { background: #fff; border: 1px solid #000; color: #000; }
      .canvas-stage { border: none; background: #fff; padding: 0; }
      .svg-box { border: 1px solid #000; max-width: none; width: 130mm; margin: 0 auto 10mm; transform: none !important; }
      .svg-box svg { width: 130mm; height: 130mm; color: #000; }
      .legend, th, td { color: #000; border-color: #000; }
      .legend strong, .muted { color: #000; }
    }
  </style>
</head>
<body class="mode-standard">

<header class="topbar">
  <div class="brand">
    <div class="brand-mark" aria-hidden="true">प</div>
    <div class="brand-text">
      <h1 id="app-title">Parashar Chakshu</h1>
      <span id="app-subtitle" class="brand-sub">Jyotish Intelligence Workspace</span>
    </div>
  </div>

  <nav class="primary-nav" role="tablist" aria-label="Workspace Modules">
    <button class="mod-btn" role="tab" aria-selected="false" id="m-dashboard" onclick="showModule('dashboard', this)">Dashboard</button>
    <button class="mod-btn active" role="tab" aria-selected="true" id="m-kundali" onclick="showModule('kundali', this)">Kundali</button>
    <button class="mod-btn" role="tab" aria-selected="false" id="m-analysis" onclick="showModule('analysis', this)">Analysis</button>
    <button class="mod-btn" role="tab" aria-selected="false" id="m-dasha" onclick="showModule('dasha', this)">Dasha &amp; Timing</button>
    <button class="mod-btn" role="tab" aria-selected="false" id="m-predictions" onclick="showModule('predictions', this)">Predictions</button>
    <button class="mod-btn" role="tab" aria-selected="false" id="m-tools" onclick="showModule('tools', this)">Varshaphal &amp; Tools</button>
    <button class="mod-btn" role="tab" aria-selected="false" id="m-workspace" onclick="showModule('workspace', this)">Workspace &amp; Lab</button>
    <button class="mod-btn" role="tab" aria-selected="false" id="m-reports" onclick="showModule('reports', this); loadLibrary();">Reports</button>
  </nav>

  <div class="hdr-actions">
    <div id="calc-pill" class="status-pill" aria-live="polite">
      <span id="calc-dot" class="status-dot"></span>
      <span id="calc-pill-text">Ready</span>
    </div>
    <div class="seg" role="group" aria-label="Experience Mode">
      <button id="mode-std" class="active" type="button" onclick="setMode('standard')">Standard</button>
      <button id="mode-pro" type="button" onclick="setMode('pro')">Professional</button>
    </div>
    <select id="display-zone" class="hdr-select" aria-label="Display Timezone" onchange="renderAll()">
      <option value="Asia/Kolkata" selected>IST (Asia/Kolkata)</option>
      <option value="UTC">UTC</option>
      <option value="LOCAL">Birth Zone</option>
    </select>
    <button id="digit-btn" class="hdr-btn" type="button" onclick="toggleDigits()" aria-pressed="true">अंक: ०-९</button>
    <button id="lang-btn" class="hdr-btn active" type="button" onclick="toggleLang()" aria-pressed="true">EN / हिन्दी</button>
  </div>
</header>

<div id="workspace" class="workspace">
  <!-- LEFT PANEL: Birth Details -->
  <aside class="panel left-pane" aria-label="Birth Details">
    <div class="pane-hdr">
      <h2 id="lbl-birth-hdr" class="pane-title">Birth Details</h2>
      <button type="button" class="icon-btn" onclick="toggleLeftPane()" title="Collapse Birth Panel">«</button>
    </div>

    <div>
      <label id="lbl-saved-quick" for="quick-saved-select">Saved Kundali</label>
      <select id="quick-saved-select" onchange="loadQuickSaved(this.value)">
        <option value="">-- Current / New Entry --</option>
      </select>
    </div>

    <div class="row">
      <div>
        <label id="lbl-name" for="name">Subject Name</label>
        <input id="name" value="Sample Reference" placeholder="Enter name" oninput="markDirty()" />
      </div>
      <div>
        <label id="lbl-gender" for="gender">Profile</label>
        <select id="gender" onchange="markDirty()">
          <option value="M">पुरुष (Male)</option>
          <option value="F">महिला (Female)</option>
          <option value="O" selected>अन्य / सामान्य</option>
        </select>
      </div>
    </div>

    <div>
      <label id="lbl-local" class="req" for="local">Birth Date &amp; Time (Local)</label>
      <input id="local" type="datetime-local" value="1990-01-01T12:00" oninput="markDirty()" />
      <div id="tz-hint" class="field-hint">Zone: Asia/Kolkata · 24h local time</div>
    </div>

    <div class="places">
      <label id="lbl-place" class="req" for="place-q">Birth Location</label>
      <input id="place-q" value="New Delhi, IN" placeholder="Search city (e.g. Delhi, Mumbai)..." oninput="searchPlaces(this.value)" autocomplete="off" />
      <div id="place-list" class="place-list" style="display:none;" role="listbox"></div>
      <div id="coord-hint" class="field-hint">28.6139° N, 77.2090° E</div>
    </div>

    <details id="adv-settings" class="acc">
      <summary id="lbl-adv-settings">Advanced Calculation Settings</summary>
      <div class="acc-body">
        <div class="row">
          <div><label id="lbl-lat" for="lat">Latitude</label><input id="lat" type="number" step="0.0001" value="28.6139" oninput="markDirty();updateCoordHint()" /></div>
          <div><label id="lbl-lon" for="lon">Longitude</label><input id="lon" type="number" step="0.0001" value="77.2090" oninput="markDirty();updateCoordHint()" /></div>
        </div>
        <label id="lbl-zone" for="zone">Timezone (IANA)</label>
        <input id="zone" value="Asia/Kolkata" oninput="markDirty();updateCoordHint()" />
        <div class="row">
          <div>
            <label id="lbl-ay" for="ayanamsa">Ayanamsa</label>
            <select id="ayanamsa" onchange="markDirty()">
              <option value="LAHIRI">LAHIRI (Chitrapaksha)</option>
              <option value="NC_LAHIRI">NC_LAHIRI</option>
              <option value="MOD_NCL">MOD_NCL</option>
              <option value="KP">KP (Krishnamurti)</option>
              <option value="RAMAN">RAMAN</option>
              <option value="BV_RAMAN">BV_RAMAN</option>
              <option value="FAGAN_BRADLEY">FAGAN_BRADLEY</option>
              <option value="TRUE_CHITRAPAKSHA">TRUE_CHITRAPAKSHA</option>
              <option value="YUKTESHWAR">YUKTESHWAR</option>
              <option value="JN_BHASIN">JN_BHASIN</option>
              <option value="VAKYA">VAKYA</option>
              <option value="CHANDRA_HARI">CHANDRA_HARI</option>
              <option value="DEVA_DATTA">DEVA_DATTA</option>
              <option value="SEPHARIAL">SEPHARIAL</option>
              <option value="MANU">MANU</option>
              <option value="NEWCOMBE">NEWCOMBE</option>
              <option value="AGENA">AGENA</option>
              <option value="SAYAN">SAYAN (Tropical)</option>
            </select>
          </div>
          <div>
            <label id="lbl-bhava" for="bhava">Bhava System</label>
            <select id="bhava" onchange="markDirty()">
              <option value="SRIPATI">SRIPATI</option>
              <option value="EQUAL">EQUAL</option>
              <option value="PLACIDUS">PLACIDUS</option>
            </select>
          </div>
          <div>
            <label for="chart-style">Chart Style</label>
            <select id="chart-style" onchange="if(DATA) renderChart()">
              <option value="NORTH">North Indian</option>
              <option value="SOUTH">South Indian</option>
              <option value="EAST">East Indian</option>
            </select>
          </div>
        </div>
        <div class="row">
          <div>
            <label id="lbl-node" for="node">Node</label>
            <select id="node" onchange="markDirty()">
              <option value="MEAN">MEAN</option>
              <option value="TRUE">TRUE</option>
            </select>
          </div>
          <div>
            <label id="lbl-year" for="year-length">Dasha Year</label>
            <select id="year-length" onchange="markDirty()">
              <option value="365.25">365.25</option>
              <option value="365.2425">365.2425</option>
              <option value="360">360</option>
            </select>
          </div>
        </div>
        <div class="row">
          <div>
            <label id="lbl-fold" for="fold">DST Fold</label>
            <select id="fold" onchange="markDirty()">
              <option value="">Auto</option>
              <option value="first">first</option>
              <option value="second">second</option>
            </select>
          </div>
          <div class="chk-row" style="padding-top:22px;">
            <input id="use-lmt" type="checkbox" onchange="markDirty()" />
            <label id="lbl-lmt" for="use-lmt">Use LMT</label>
          </div>
        </div>
      </div>
    </details>

    <details id="id-settings" class="acc">
      <summary id="lbl-id-settings">Family &amp; Identity Details</summary>
      <div class="acc-body">
        <div class="row">
          <div>
            <label for="father-name">Father's Name / पिता</label>
            <input id="father-name" value="" placeholder="Optional" oninput="markDirty()" />
          </div>
          <div>
            <label for="mother-name">Mother's Name / माता</label>
            <input id="mother-name" value="" placeholder="Optional" oninput="markDirty()" />
          </div>
        </div>
        <div class="row">
          <div>
            <label for="place-name">Display Place</label>
            <input id="place-name" value="New Delhi, India" placeholder="City, Country" oninput="markDirty()" />
          </div>
          <div>
            <label for="gotra">Gotra / गोत्र</label>
            <input id="gotra" value="" placeholder="Optional" oninput="markDirty()" />
          </div>
        </div>
      </div>
    </details>

    <div id="dirty-banner" class="dirty-banner">Inputs modified. Generate Kundali to update charts.</div>
    <button id="btn-gen" type="button" onclick="computeAll()">Generate Kundali</button>
    <div class="btn-row">
      <button id="btn-save-quick" class="secondary" type="button" onclick="saveQuickKundali()">Save</button>
      <button id="btn-pdf" class="secondary" type="button" onclick="openPdfModal()">PDF</button>
      <button id="btn-print" class="secondary" type="button" onclick="window.print()">Print</button>
    </div>
    <p id="status" class="muted" style="margin:8px 0 0;" aria-live="polite"></p>
    <div id="error-box" class="error-box" style="display:none;" role="alert"></div>
  </aside>

  <!-- CENTER PANEL: Main Workspace -->
  <main class="panel center-pane">
    <!-- MODULE 0: CEO / PERSONAL DASHBOARD -->
    <section id="mod-dashboard" style="display:none;">
      <div id="dashboard-overview"></div>
    </section>

    <!-- MODULE 1: KUNDALI -->
    <section id="mod-kundali">
      <div class="chart-toolbar">
        <div class="chart-controls" role="tablist" aria-label="Chart Type">
          <button class="tab active" role="tab" aria-selected="true" onclick="selectChart('D1', this)" id="c-D1">D1</button>
          <button class="tab" role="tab" aria-selected="false" onclick="selectChart('D9', this)" id="c-D9">D9</button>
          <button class="tab" role="tab" aria-selected="false" onclick="selectChart('CHANDRA', this)" id="c-CHANDRA">Chandra</button>
          <button class="tab" role="tab" aria-selected="false" onclick="selectChart('CHALIT', this)" id="c-CHALIT">Chalit</button>
          <button class="tab" role="tab" aria-selected="false" onclick="selectChart('SUDARSHAN', this)" id="c-SUDARSHAN">Sudarshan</button>
          <select id="varga-select" class="varga-select" aria-label="Varga Chart Selector" onchange="selectVarga(this.value)">
            <option value="">More Vargas (D2–D60)...</option>
            <option value="D2">D2 · Hora (Wealth)</option>
            <option value="D3">D3 · Drekkana (Siblings)</option>
            <option value="D4">D4 · Chaturthamsha (Assets)</option>
            <option value="D7">D7 · Saptamsha (Progeny)</option>
            <option value="D10">D10 · Dashamsha (Career)</option>
            <option value="D12">D12 · Dwadashamsha (Parents)</option>
            <option value="D24">D24 · Chaturvimshamsha (Education)</option>
            <option value="D60">D60 · Shashtiamsha (Karma)</option>
          </select>
          <select class="varga-select" aria-label="Quick Chart Style" onchange="document.getElementById('chart-style').value=this.value; if(DATA) renderChart();" id="quick-chart-style">
            <option value="NORTH">North Indian</option>
            <option value="SOUTH">South Indian</option>
            <option value="EAST">East Indian</option>
          </select>
        </div>
        <div class="chart-controls">
          <button type="button" class="icon-btn" onclick="toggleLeftPane()" id="btn-toggle-left" title="Toggle Birth Panel">Birth Form</button>
          <button type="button" class="icon-btn" onclick="zoomChart(-0.1)" title="Zoom Out">-</button>
          <span id="zoom-lbl" class="muted">100%</span>
          <button type="button" class="icon-btn" onclick="zoomChart(0.1)" title="Zoom In">+</button>
          <button type="button" class="icon-btn" onclick="resetZoom()">Reset</button>
          <button type="button" class="icon-btn" onclick="downloadSvg()">SVG</button>
          <button type="button" class="icon-btn" onclick="exportKundaliCsv()">CSV</button>
          <button type="button" class="icon-btn" onclick="toggleRightPane()" id="btn-toggle-right" title="Toggle Inspector">Inspector</button>
        </div>
      </div>

      <div class="canvas-stage">
        <div id="svg-box" class="svg-box"></div>
        <div id="chart-legend" class="legend"></div>
      </div>

      <div id="chalit-shifts" class="muted" style="margin-top:10px;"></div>

      <div class="below-chart">
        <div class="section-box">
          <h3 id="lbl-planet-summary">Planetary Positions (Click row to inspect)</h3>
          <div id="planet-summary-table" class="table-wrap"></div>
        </div>
        <div class="section-box">
          <h3 id="lbl-chart-table">House Data Table</h3>
          <div id="chart-table" class="table-wrap"></div>
        </div>
      </div>
      <p id="manifest-line" class="muted" style="margin-top:10px;"></p>
    </section>

    <!-- MODULE 2: ANALYSIS -->
    <section id="mod-analysis" style="display:none;">
      <div class="subtabs" role="tablist" aria-label="Analysis Submodules">
        <button class="tab active" role="tab" onclick="showSub('analysis', 'graha', this)">Graha &amp; Dignity</button>
        <button class="tab" role="tab" onclick="showSub('analysis', 'bhava', this)">Bhava &amp; Chalit</button>
        <button class="tab pro-only" role="tab" onclick="showSub('analysis', 'shadbala', this)">Shadbala &amp; Avastha</button>
        <button class="tab pro-only" role="tab" onclick="showSub('analysis', 'maitri', this)">Maitri (7×7)</button>
        <button class="tab" role="tab" onclick="showSub('analysis', 'yogas', this)">Yogas &amp; Doshas</button>
        <button class="tab pro-only" role="tab" onclick="showSub('analysis', 'ashtakavarga', this)">Ashtakavarga</button>
        <button class="tab pro-only" role="tab" onclick="showSub('analysis', 'jaimini', this)">Jaimini</button>
        <button class="tab pro-only" role="tab" onclick="showSub('analysis', 'kp', this)">KP System</button>
        <button class="tab" role="tab" onclick="showSub('analysis', 'panchang', this)">Panchanga &amp; Avakhada</button>
      </div>
      <div id="sub-analysis-graha"></div>
      <div id="sub-analysis-bhava" style="display:none;"></div>
      <div id="sub-analysis-shadbala" style="display:none;"></div>
      <div id="sub-analysis-maitri" style="display:none;"></div>
      <div id="sub-analysis-yogas" style="display:none;"></div>
      <div id="sub-analysis-ashtakavarga" style="display:none;"></div>
      <div id="sub-analysis-jaimini" style="display:none;"></div>
      <div id="sub-analysis-kp" style="display:none;"></div>
      <div id="sub-analysis-panchang" style="display:none;"></div>
    </section>

    <!-- MODULE 3: DASHA & TIMING -->
    <section id="mod-dasha" style="display:none;">
      <div class="subtabs" role="tablist" aria-label="Dasha and Timing Submodules">
        <button class="tab active" role="tab" onclick="showSub('dasha', 'vimshottari', this)">Vimshottari</button>
        <button class="tab pro-only" role="tab" onclick="showSub('dasha', 'yogini', this)">Yogini</button>
        <button class="tab pro-only" role="tab" onclick="showSub('dasha', 'ashtottari', this)">Ashtottari &amp; Tribhagi</button>
        <button class="tab pro-only" role="tab" onclick="showSub('dasha', 'chara', this)">Chara Dasha</button>
        <button class="tab" role="tab" onclick="showSub('dasha', 'forecast', this)">Gochara (1-Yr)</button>
        <button class="tab" role="tab" onclick="showSub('dasha', 'timeline', this)">10-Yr Timeline</button>
        <button class="tab" role="tab" onclick="showSub('dasha', 'sadesati', this)">Sade Sati (30-Yr)</button>
      </div>
      <div id="sub-dasha-vimshottari"></div>
      <div id="sub-dasha-yogini" style="display:none;"></div>
      <div id="sub-dasha-ashtottari" style="display:none;"></div>
      <div id="sub-dasha-chara" style="display:none;"></div>
      <div id="sub-dasha-forecast" style="display:none;"></div>
      <div id="sub-dasha-timeline" style="display:none;"></div>
      <div id="sub-dasha-sadesati" style="display:none;"></div>
    </section>

    <!-- MODULE 4: PREDICTIONS -->
    <section id="mod-predictions" style="display:none;">
      <div class="subtabs" role="tablist" aria-label="Predictions Submodules">
        <button class="tab active" role="tab" onclick="showSub('predictions', 'profile', this)">Life Profile</button>
        <button class="tab" role="tab" onclick="showSub('predictions', 'ask', this)">AI Astrologer</button>
        <button class="tab" role="tab" onclick="showSub('predictions', 'cross', this)">Cross-System &amp; Evidence</button>
        <button class="tab" role="tab" onclick="showSub('predictions', 'kb', this)">Knowledge Bank</button>
        <button class="tab pro-only" role="tab" onclick="showSub('predictions', 'evidence', this)">Evidence Trace</button>
      </div>
      <div id="sub-predictions-profile"></div>
      <div id="sub-predictions-ask" style="display:none;"></div>
      <div id="sub-predictions-cross" style="display:none;"></div>
      <div id="sub-predictions-kb" style="display:none;"></div>
      <div id="sub-predictions-evidence" style="display:none;"></div>
    </section>

    <!-- MODULE 5: VARSHAPHAL & TOOLS -->
    <section id="mod-tools" style="display:none;">
      <div class="subtabs" role="tablist" aria-label="Varshaphal and Tools Submodules">
        <button class="tab active" role="tab" onclick="showSub('tools', 'varshaphal', this)">Varshaphal</button>
        <button class="tab" role="tab" onclick="showSub('tools', 'muhurta', this)">Muhurta (118-Event)</button>
        <button class="tab" role="tab" onclick="showSub('tools', 'synastry', this)">Compatibility</button>
        <button class="tab" role="tab" onclick="showSub('tools', 'prashna', this)">Prashna</button>
        <button class="tab" role="tab" onclick="showSub('tools', 'btr', this)">BTR &amp; Notes</button>
        <button class="tab" role="tab" onclick="showSub('tools', 'chakras', this)">Chakras &amp; Numerology</button>
        <button class="tab" role="tab" onclick="showSub('tools', 'uncertainty', this)">Time Uncertainty</button>
      </div>
      <div id="sub-tools-varshaphal"></div>
      <div id="sub-tools-muhurta" style="display:none;"></div>
      <div id="sub-tools-synastry" style="display:none;"></div>
      <div id="sub-tools-prashna" style="display:none;"></div>
      <div id="sub-tools-btr" style="display:none;"></div>
      <div id="sub-tools-chakras" style="display:none;"></div>
      <div id="tab-uncertainty" style="display:none;"></div>
    </section>

    <!-- MODULE 6: WORKSPACE & RESEARCH LAB -->
    <section id="mod-workspace" style="display:none;">
      <div class="subtabs" role="tablist" aria-label="Workspace and Research Lab">
        <button class="tab active" role="tab" onclick="showSub('workspace', 'crm', this)">Client CRM &amp; Calendar</button>
        <button class="tab" role="tab" onclick="showSub('workspace', 'lab', this)">Research Lab</button>
      </div>
      <div id="sub-workspace-crm"></div>
      <div id="sub-workspace-lab" style="display:none;"></div>
    </section>

    <!-- MODULE 6: REPORTS -->
    <section id="mod-reports" style="display:none;">
      <div id="tab-library"></div>
    </section>
  </main>

  <!-- RIGHT PANEL: Contextual Bhava & Graha Inspector -->
  <aside class="panel right-pane" aria-label="Chart Inspector">
    <div class="pane-hdr">
      <h2 id="lbl-inspector-hdr" class="pane-title">Chart Inspector</h2>
      <div style="display:flex; gap:6px; align-items:center;">
        <div class="seg">
          <button id="insp-mode-bhava" class="active" type="button" onclick="setInspectorMode('bhava')">Bhava</button>
          <button id="insp-mode-graha" type="button" onclick="setInspectorMode('graha')">Graha</button>
        </div>
        <button type="button" class="icon-btn" onclick="toggleRightPane()" title="Collapse Inspector">»</button>
      </div>
    </div>

    <div id="inspector-selector"></div>
    <div id="inspector-body" class="muted">Click any house or planet in the chart to inspect details.</div>
  </aside>
</div>

<!-- PDF Export Modal -->
<div id="pdf-modal" class="modal-backdrop" role="dialog" aria-modal="true" aria-labelledby="pdf-modal-title">
  <div class="modal">
    <div class="modal-hdr">
      <h3 id="pdf-modal-title" style="margin:0;">Export Kundali PDF Report</h3>
      <button type="button" class="icon-btn" onclick="closePdfModal()">✕</button>
    </div>
    <label for="modal-pdf-lang">Report Language</label>
    <select id="modal-pdf-lang">
      <option value="hi">हिन्दी (Hindi)</option>
      <option value="en">English</option>
    </select>
    <label for="modal-pdf-dz">Display Timezone</label>
    <select id="modal-pdf-dz">
      <option value="Asia/Kolkata">IST (Asia/Kolkata)</option>
      <option value="UTC">UTC</option>
      <option value="LOCAL">Birth Zone</option>
    </select>
    <div class="chk-row">
      <input id="modal-pdf-ext" type="checkbox" checked />
      <label for="modal-pdf-ext">Include Extended Analysis (Vargas, Shadbala, Yogas, Dasha)</label>
    </div>
    <div style="display:flex; gap:8px; margin-top:16px;">
      <button type="button" onclick="confirmDownloadPdf()" style="margin:0;">Download PDF</button>
      <button type="button" class="secondary" onclick="closePdfModal(); showModule('reports', document.getElementById('m-reports')); loadLibrary(); showLibSub('settings');">Full Report Builder</button>
    </div>
  </div>
</div>

<script>
const I18N = {
  en: {
    title: "Parashar Chakshu",
    subtitle: "Jyotish Intelligence Workspace",
    birthHdr: "Birth Details",
    savedQuick: "Saved Kundali",
    place: "Birth Location",
    local: "Birth Date & Time (Local)",
    lat: "Latitude", lon: "Longitude", zone: "Timezone (IANA)",
    ay: "Ayanamsa", bhava: "Bhava System", node: "Node", year: "Dasha Year",
    fold: "DST Fold", lmt: "Use LMT", name: "Subject Name", gender: "Profile",
    advSettings: "Advanced Calculation Settings",
    idSettings: "Family & Identity Details",
    gen: "Generate Kundali", saveQuick: "Save", pdf: "PDF", print: "Print",
    mKundali: "Kundali", mAnalysis: "Analysis", mDasha: "Dasha & Timing",
    mPred: "Predictions", mTools: "Jyotish Tools", mReports: "Reports",
    inspectorHdr: "Chart Inspector",
    chartTable: "House Data Table",
    planetSummary: "Planetary Positions (Click row to inspect)",
    computing: "Calculating...", ready: "Calculated",
    legend: "<strong>As / ल</strong> Lagna &nbsp; <strong>(R)</strong> Retrograde &nbsp; <strong>(C)</strong> Combust &nbsp; <strong>H</strong> Whole-sign &nbsp; <strong>C</strong> Chalit &nbsp; <strong>1–12</strong> Rashi",
    digitsOn: "अंक: ०-९", digitsOff: "Digits: 0-9"
  },
  hi: {
    title: "पराशर चक्षु — Parashar Chakshu",
    subtitle: "ज्योतिष विश्लेषण कार्यक्षेत्र",
    birthHdr: "जन्म विवरण",
    savedQuick: "सहेजी गई कुंडली",
    place: "जन्म स्थान",
    local: "जन्म तिथि और समय (स्थानीय)",
    lat: "अक्षांश", lon: "देशांतर", zone: "समय क्षेत्र (IANA)",
    ay: "अयनांश", bhava: "भाव प्रणाली", node: "राहु/केतु", year: "दशा वर्ष",
    fold: "DST फ़ोल्ड", lmt: "स्थानीय माध्य समय (LMT)", name: "नाम", gender: "प्रोफ़ाइल",
    advSettings: "उन्नत गणना सेटिंग्स",
    idSettings: "पारिवारिक व अतिरिक्त विवरण",
    gen: "कुंडली बनाएँ", saveQuick: "सहेजें", pdf: "PDF", print: "प्रिंट",
    mKundali: "कुंडली", mAnalysis: "विश्लेषण", mDasha: "दशा एवं गोचर",
    mPred: "फलादेश", mTools: "ज्योतिष उपकरण", mReports: "रिपोर्ट व संग्रह",
    inspectorHdr: "भाव एवं ग्रह निरीक्षक",
    chartTable: "भाव डेटा तालिका",
    planetSummary: "ग्रह स्थिति (विवरण देखने के लिए पंक्ति पर क्लिक करें)",
    computing: "गणना हो रही है...", ready: "गणना पूर्ण",
    legend: "<strong>ल / As</strong> लग्न &nbsp; <strong>(R)</strong> वक्री &nbsp; <strong>(C)</strong> अस्त &nbsp; <strong>H</strong> राशि भाव &nbsp; <strong>C</strong> चलित भाव &nbsp; <strong>१–१२</strong> राशि",
    digitsOn: "अंक: ०-९", digitsOff: "Digits: 0-9"
  }
};

const RASHI_NAMES = {
  en: ["", "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"],
  hi: ["", "मेष", "वृषभ", "मिथुन", "कर्क", "सिंह", "कन्या", "तुला", "वृश्चिक", "धनु", "मकर", "कुंभ", "मीन"]
};
const RASHI_LORDS = ["", "MA", "VE", "ME", "MO", "SU", "ME", "VE", "MA", "JU", "SA", "SA", "JU"];
const PLANET_NAMES = {
  en: { AS: "Lagna", SU: "Sun", MO: "Moon", MA: "Mars", ME: "Mercury", JU: "Jupiter", VE: "Venus", SA: "Saturn", RA: "Rahu", KE: "Ketu" },
  hi: { AS: "लग्न", SU: "सूर्य", MO: "चंद्र", MA: "मंगल", ME: "बुध", JU: "गुरु", VE: "शुक्र", SA: "शनि", RA: "राहु", KE: "केतु" }
};
const PLANET_ABBR = {
  en: { AS: "As", SU: "Su", MO: "Mo", MA: "Ma", ME: "Me", JU: "Ju", VE: "Ve", SA: "Sa", RA: "Ra", KE: "Ke" },
  hi: { AS: "ल", SU: "सू", MO: "चं", MA: "मं", ME: "बु", JU: "गु", VE: "शु", SA: "श", RA: "रा", KE: "के" }
};
const HOUSE_THEMES = {
  en: ["", "Lagna", "Wealth", "Siblings", "Home", "Education", "Challenges", "Marriage", "Transformation", "Dharma", "Career", "Gains", "Expenditure"],
  hi: ["", "लग्न", "धन", "सहज", "सुख", "विद्या", "शत्रु", "दाम्पत्य", "आयु", "भाग्य", "कर्म", "लाभ", "व्यय"]
};
const HOUSE_POLYGONS = {
  1: [[100, 100], [200, 0], [300, 100], [200, 200]],
  2: [[0, 0], [200, 0], [100, 100]],
  3: [[0, 0], [100, 100], [0, 200]],
  4: [[0, 200], [100, 100], [200, 200], [100, 300]],
  5: [[0, 200], [100, 300], [0, 400]],
  6: [[0, 400], [100, 300], [200, 400]],
  7: [[100, 300], [200, 200], [300, 300], [200, 400]],
  8: [[200, 400], [300, 300], [400, 400]],
  9: [[400, 400], [300, 300], [400, 200]],
  10: [[300, 100], [400, 200], [300, 300], [200, 200]],
  11: [[400, 200], [300, 100], [400, 0]],
  12: [[400, 0], [300, 100], [200, 0]]
};

let LANG = "hi", DEV_DIGITS = true, CHART = "D1", MODE = "standard";
let ACTIVE_MOD = "kundali";
let DATA = null, KB = null, PRED = null, ANALYSIS = null, MASTER = null, FORECAST = null, UNCERTAINTY = null;
let SVGS = {}, PLACES_CACHE = [];
let SELECTED_MD = 0, SELECTED_AD = 0;
let INSPECTOR_MODE = "bhava", SELECTED_HOUSE = 1, SELECTED_PLANET = "SU";
let CHART_ZOOM = 1.0, IS_DIRTY = false;

function esc(v) {
  return String(v ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
}

function fmtDigits(v) {
  const s = String(v ?? "");
  return DEV_DIGITS ? s.replace(/[0-9]/g, d => "०१२३४५६७८९"[d]) : s;
}

function setMode(m) {
  MODE = m;
  document.body.classList.toggle("mode-standard", m === "standard");
  document.body.classList.toggle("mode-pro", m === "pro");
  document.getElementById("mode-std").classList.toggle("active", m === "standard");
  document.getElementById("mode-pro").classList.toggle("active", m === "pro");
  if (m === "pro") {
    document.getElementById("adv-settings").open = true;
  }
  renderAll();
}

function toggleLeftPane() {
  document.getElementById("workspace").classList.toggle("hide-left");
}

function toggleRightPane() {
  document.getElementById("workspace").classList.toggle("hide-right");
}

function zoomChart(delta) {
  CHART_ZOOM = Math.max(0.7, Math.min(1.5, +(CHART_ZOOM + delta).toFixed(2)));
  document.getElementById("svg-box").style.transform = `scale(${CHART_ZOOM})`;
  document.getElementById("zoom-lbl").textContent = fmtDigits(Math.round(CHART_ZOOM * 100)) + "%";
}

function resetZoom() {
  CHART_ZOOM = 1.0;
  document.getElementById("svg-box").style.transform = "scale(1)";
  document.getElementById("zoom-lbl").textContent = fmtDigits(100) + "%";
}

function markDirty() {
  if (!DATA) return;
  IS_DIRTY = true;
  document.getElementById("dirty-banner").style.display = "block";
  updateCalcPill("warn", LANG === "hi" ? "संशोधित — पुनः गणना करें" : "Modified — Recalculate");
}

function updateCoordHint() {
  const lat = parseFloat(document.getElementById("lat").value);
  const lon = parseFloat(document.getElementById("lon").value);
  const z = document.getElementById("zone").value || "Asia/Kolkata";
  if (!isNaN(lat) && !isNaN(lon)) {
    const ns = lat >= 0 ? "N" : "S";
    const ew = lon >= 0 ? "E" : "W";
    document.getElementById("coord-hint").textContent = `${Math.abs(lat).toFixed(4)}° ${ns}, ${Math.abs(lon).toFixed(4)}° ${ew} · ${z}`;
  }
  document.getElementById("tz-hint").textContent = `Zone: ${z} · 24h local time`;
}

function updateCalcPill(state, text) {
  const dot = document.getElementById("calc-dot");
  dot.className = "status-dot " + (state || "");
  document.getElementById("calc-pill-text").textContent = text;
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

let _PLACE_UNCONFIRMED = false;
let _PLACE_TIMER = null;

function validateForm() {
  const localVal = document.getElementById("local").value;
  const lat = parseFloat(document.getElementById("lat").value);
  const lon = parseFloat(document.getElementById("lon").value);
  const zone = document.getElementById("zone").value.trim();
  if (!localVal) return LANG === "hi" ? "कृपया जन्म तिथि और समय दर्ज करें।" : "Please enter birth date and time.";
  if (_PLACE_UNCONFIRMED) return LANG === "hi" ? "कृपया सूची में से जन्म स्थान चुनें ताकि सही अक्षांश/देशांतर उपयोग हों।" : "Please pick a location from the dropdown list so coordinates match your typed place.";
  if (isNaN(lat) || lat < -90 || lat > 90) return LANG === "hi" ? "अक्षांश -90 से 90 के बीच होना चाहिए।" : "Latitude must be between -90 and 90.";
  if (isNaN(lon) || lon < -180 || lon > 180) return LANG === "hi" ? "देशांतर -180 से 180 के बीच होना चाहिए।" : "Longitude must be between -180 and 180.";
  if (!zone) return LANG === "hi" ? "कृपया समय क्षेत्र (IANA) दर्ज करें।" : "Please enter a valid IANA timezone.";
  return null;
}

async function searchPlaces(q) {
  _PLACE_UNCONFIRMED = true;
  const box = document.getElementById("place-list");
  if (_PLACE_TIMER) clearTimeout(_PLACE_TIMER);
  if (!q || q.length < 2) { box.style.display = "none"; return; }
  _PLACE_TIMER = setTimeout(async () => {
    const res = await fetch("/v1/places?q=" + encodeURIComponent(q));
    if (!res.ok) { box.style.display = "none"; return; }
    PLACES_CACHE = await res.json();
    box.innerHTML = PLACES_CACHE.map((p, i) =>
      `<div class="place-item" role="option" tabindex="0" onclick="pickPlace(${i})" onkeydown="if(event.key==='Enter')pickPlace(${i})">${esc(p.name)}, ${esc(p.region)} (${esc(p.country)})</div>`
    ).join("");
    box.style.display = PLACES_CACHE.length ? "block" : "none";
  }, 250);
}

function pickPlace(idx) {
  const p = PLACES_CACHE[idx];
  if (!p) return;
  _PLACE_UNCONFIRMED = false;
  document.getElementById("place-q").value = `${p.name}, ${p.country}`;
  document.getElementById("place-name").value = `${p.name}, ${p.country}`;
  document.getElementById("lat").value = p.latitude;
  document.getElementById("lon").value = p.longitude;
  document.getElementById("zone").value = p.zone;
  document.getElementById("place-list").style.display = "none";
  updateCoordHint();
  markDirty();
}

function applyLabels() {
  const t = I18N[LANG];
  document.documentElement.lang = LANG;
  document.getElementById("app-title").textContent = t.title;
  document.getElementById("app-subtitle").textContent = t.subtitle;
  document.getElementById("lbl-birth-hdr").textContent = t.birthHdr;
  document.getElementById("lbl-saved-quick").textContent = t.savedQuick;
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
  document.getElementById("lbl-adv-settings").textContent = t.advSettings;
  document.getElementById("lbl-id-settings").textContent = t.idSettings;
  document.getElementById("btn-gen").textContent = t.gen;
  document.getElementById("btn-save-quick").textContent = t.saveQuick;
  document.getElementById("btn-pdf").textContent = t.pdf;
  document.getElementById("btn-print").textContent = t.print;
  document.getElementById("m-kundali").textContent = t.mKundali;
  document.getElementById("m-analysis").textContent = t.mAnalysis;
  document.getElementById("m-dasha").textContent = t.mDasha;
  document.getElementById("m-predictions").textContent = t.mPred;
  document.getElementById("m-tools").textContent = t.mTools;
  document.getElementById("m-reports").textContent = t.mReports;
  document.getElementById("lbl-inspector-hdr").textContent = t.inspectorHdr;
  document.getElementById("lbl-chart-table").textContent = t.chartTable;
  document.getElementById("lbl-planet-summary").textContent = t.planetSummary;
  document.getElementById("chart-legend").innerHTML = t.legend;
  const dBtn = document.getElementById("digit-btn");
  dBtn.textContent = DEV_DIGITS ? t.digitsOn : t.digitsOff;
  dBtn.setAttribute("aria-pressed", String(DEV_DIGITS));
  document.getElementById("lang-btn").setAttribute("aria-pressed", String(LANG === "hi"));
}

function toggleLang() {
  LANG = LANG === "en" ? "hi" : "en";
  applyLabels();
  renderAll();
}

async function toggleDigits() {
  DEV_DIGITS = !DEV_DIGITS;
  applyLabels();
  if (DATA) {
    if (["D1", "CHANDRA", "D9", "CHALIT"].includes(CHART)) {
      await ensureSvg(CHART, LANG, DEV_DIGITS);
    }
    renderAll();
  }
}

function showModule(mod, btn) {
  ACTIVE_MOD = mod;
  for (const id of ["dashboard", "kundali", "analysis", "dasha", "predictions", "tools", "workspace", "reports"]) {
    const el = document.getElementById("mod-" + id);
    if (el) el.style.display = id === mod ? "block" : "none";
  }
  document.querySelectorAll(".primary-nav .mod-btn").forEach(b => {
    b.classList.remove("active");
    b.setAttribute("aria-selected", "false");
  });
  if (btn) {
    btn.classList.add("active");
    btn.setAttribute("aria-selected", "true");
  }
  if (mod === "analysis" && !ANALYSIS && DATA) loadAnalysis();
  if (mod === "dasha" && !ANALYSIS && DATA) loadAnalysis();
}

function showSub(mod, sub, btn) {
  const container = document.getElementById("mod-" + mod);
  container.querySelectorAll("[id^='sub-'], #tab-uncertainty").forEach(el => {
    el.style.display = "none";
  });
  const target = sub === "uncertainty" ? document.getElementById("tab-uncertainty") : document.getElementById(`sub-${mod}-${sub}`);
  if (target) target.style.display = "block";
  if (btn && btn.parentElement) {
    btn.parentElement.querySelectorAll(".tab").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
  }
  if (sub === "forecast" && !FORECAST && DATA) loadForecast();
  if (sub === "uncertainty" && !UNCERTAINTY && DATA) loadUncertainty();
  if (["shadbala", "yogas", "ashtakavarga", "jaimini", "yogini"].includes(sub) && !ANALYSIS && DATA) loadAnalysis();
  if (["ashtottari", "chara", "jaimini"].includes(sub) && !MASTER && DATA) loadMaster();
}

async function selectChart(kind, btn) {
  CHART = kind;
  document.getElementById("varga-select").value = "";
  document.querySelectorAll("#mod-kundali .chart-controls .tab").forEach(b => {
    b.classList.remove("active");
    b.setAttribute("aria-selected", "false");
  });
  if (btn) {
    btn.classList.add("active");
    btn.setAttribute("aria-selected", "true");
  }
  if (DATA) {
    await ensureSvg(CHART, LANG, DEV_DIGITS);
    renderChart();
  }
}

async function selectVarga(varga) {
  if (!varga) return;
  CHART = varga;
  document.querySelectorAll("#mod-kundali .chart-controls .tab").forEach(b => {
    b.classList.remove("active");
    b.setAttribute("aria-selected", "false");
  });
  if (!ANALYSIS && DATA) await loadAnalysis();
  renderChart();
}

async function ensureSvg(chart, lang, devDigits) {
  if (!["D1", "CHANDRA", "D9", "CHALIT"].includes(chart)) return "";
  const style = document.getElementById("chart-style")?.value || "NORTH";
  const key = `${chart}_${lang}_${devDigits ? "dev" : "west"}_${style}`;
  if (SVGS[key]) return SVGS[key];
  const r = await fetch(`/v1/kundali/chart.svg?chart=${chart}&lang=${lang}&devanagari_digits=${devDigits}&style=${encodeURIComponent(style)}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload())
  });
  if (r.ok) SVGS[key] = await r.text();
  return SVGS[key] || "";
}

function polyCentroid(poly) {
  let area2 = 0, cx = 0, cy = 0;
  for (let i = 0; i < poly.length; i++) {
    const [x0, y0] = poly[i];
    const [x1, y1] = poly[(i + 1) % poly.length];
    const cross = x0 * y1 - x1 * y0;
    area2 += cross;
    cx += (x0 + x1) * cross;
    cy += (y0 + y1) * cross;
  }
  return [cx / (3 * area2), cy / (3 * area2)];
}

function numberAnchor(poly) {
  let best = poly[0], bestD = Infinity;
  for (const p of poly) {
    const d = (p[0] - 200) ** 2 + (p[1] - 200) ** 2;
    if (d < bestD) { bestD = d; best = p; }
  }
  const [cx, cy] = polyCentroid(poly);
  return [best[0] + (cx - best[0]) * 0.22, best[1] + (cy - best[1]) * 0.22];
}

function buildClientVargaSvg(cells, title) {
  const byHouse = {};
  for (const c of cells) byHouse[c.house] = c;
  const parts = [
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" font-family="Noto Sans Devanagari, sans-serif" role="img" lang="${LANG}">`,
    `<title>${esc(title)}</title>`
  ];
  for (let h = 1; h <= 12; h++) {
    const poly = HOUSE_POLYGONS[h];
    const pts = poly.map(p => `${p[0]},${p[1]}`).join(" ");
    const cell = byHouse[h] || { house: h, rashi: h, planets: [] };
    parts.push(`<polygon data-house="${h}" points="${pts}" fill="none" stroke="currentColor" stroke-width="2"/>`);
    const [nx, ny] = numberAnchor(poly);
    parts.push(`<text data-rashi="${h}" x="${nx.toFixed(2)}" y="${ny.toFixed(2)}" font-size="13" font-weight="700" text-anchor="middle" dominant-baseline="central">${fmtDigits(cell.rashi)}</text>`);
    const [cx, cy] = polyCentroid(poly);
    (cell.planets || []).forEach((pid, i) => {
      const y = cy + (i - (cell.planets.length - 1) / 2) * 18;
      const lbl = PLANET_ABBR[LANG][pid] || pid;
      parts.push(`<text data-planet="${esc(pid)}" x="${cx.toFixed(2)}" y="${y.toFixed(2)}" font-size="16" font-weight="600" text-anchor="middle" dominant-baseline="central">${esc(lbl)}</text>`);
    });
  }
  parts.push("</svg>");
  return parts.join("");
}

function wireSvgInteractions() {
  const box = document.getElementById("svg-box");
  box.querySelectorAll("polygon[data-house]").forEach(poly => {
    const h = parseInt(poly.getAttribute("data-house"), 10);
    poly.classList.toggle("selected-house", INSPECTOR_MODE === "bhava" && SELECTED_HOUSE === h);
    poly.addEventListener("click", () => inspectHouse(h));
  });
  box.querySelectorAll("text[data-rashi]").forEach(txt => {
    const h = parseInt(txt.getAttribute("data-rashi"), 10);
    txt.addEventListener("click", (e) => { e.stopPropagation(); inspectHouse(h); });
  });
  box.querySelectorAll("text[data-planet]").forEach(txt => {
    const pid = txt.getAttribute("data-planet");
    txt.addEventListener("click", (e) => {
      e.stopPropagation();
      if (pid === "AS") inspectHouse(1);
      else inspectPlanet(pid);
    });
  });
}

function downloadSvg() {
  const svg = document.getElementById("svg-box").innerHTML;
  if (!svg) return;
  const blob = new Blob([svg], { type: "image/svg+xml" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `parashar-${CHART.toLowerCase()}.svg`;
  a.click();
}

function renderChart() {
  if (!DATA) return;
  let cells = DATA.charts[CHART];
  let svgHtml = "";
  const style = document.getElementById("chart-style")?.value || "NORTH";
  if (CHART === "SUDARSHAN") {
    svgHtml = (MASTER && MASTER.sudarshan_svg) ? MASTER.sudarshan_svg : `<p class="muted">Loading Sudarshan Chakra...</p>`;
    if (!MASTER && DATA) loadMaster();
  } else if (["D1", "CHANDRA", "D9", "CHALIT"].includes(CHART)) {
    const key = `${CHART}_${LANG}_${DEV_DIGITS ? "dev" : "west"}_${style}`;
    svgHtml = SVGS[key] || "";
    if (!svgHtml) {
      ensureSvg(CHART, LANG, DEV_DIGITS).then(html => {
        if (html) {
          document.getElementById("svg-box").innerHTML = html;
          wireSvgInteractions();
        }
      });
    }
  } else if (ANALYSIS && ANALYSIS.vargas && ANALYSIS.vargas[CHART]) {
    cells = ANALYSIS.vargas[CHART];
    svgHtml = buildClientVargaSvg(cells, `${CHART} Chart`);
  }
  document.getElementById("svg-box").innerHTML = svgHtml;
  wireSvgInteractions();

  const rows = (cells || []).map(c => {
    const rName = RASHI_NAMES[LANG][c.rashi] || c.rashi;
    const pls = c.planets.length ? c.planets.map(pid => PLANET_NAMES[LANG][pid] || pid).join(", ") : "—";
    const aria = `House ${c.house}, ${rName}, ${pls}`;
    const sel = INSPECTOR_MODE === "bhava" && SELECTED_HOUSE === c.house ? "selected" : "";
    return `<tr class="clickable ${sel}" tabindex="0" aria-label="${esc(aria)}" onclick="inspectHouse(${c.house})" onkeydown="if(event.key==='Enter')inspectHouse(${c.house})"><td>H${fmtDigits(c.house)} · ${esc(HOUSE_THEMES[LANG][c.house])}</td><td>${fmtDigits(c.rashi)} (${esc(rName)})</td><td>${esc(pls)}</td></tr>`;
  }).join("");
  document.getElementById("chart-table").innerHTML =
    `<table><thead><tr><th>${LANG === "hi" ? "भाव" : "House"}</th><th>${LANG === "hi" ? "राशि" : "Rashi"}</th><th>${LANG === "hi" ? "ग्रह" : "Bodies"}</th></tr></thead><tbody>${rows}</tbody></table>`;

  const pRows = (DATA.planets || []).map(p => {
    const pName = PLANET_NAMES[LANG][p.id] || p.id;
    const sel = INSPECTOR_MODE === "graha" && SELECTED_PLANET === p.id ? "selected" : "";
    return `<tr class="clickable ${sel}" tabindex="0" onclick="inspectPlanet('${esc(p.id)}')" onkeydown="if(event.key==='Enter')inspectPlanet('${esc(p.id)}')"><td><strong>${esc(pName)}</strong> (${esc(p.id)})</td><td>${esc(p.sign_name)}</td><td>${fmtDigits(p.degree)}°</td><td>${esc(p.nakshatra_name)} (${fmtDigits(p.pada)})</td><td>H${fmtDigits(p.house_whole)} / C${fmtDigits(p.house_chalit)}</td><td>${esc(p.dignity)}${p.retrograde ? " (R)" : ""}${p.combust ? " (C)" : ""}</td></tr>`;
  }).join("");
  document.getElementById("planet-summary-table").innerHTML =
    `<table><thead><tr><th>${LANG === "hi" ? "ग्रह" : "Body"}</th><th>${LANG === "hi" ? "राशि" : "Sign"}</th><th>${LANG === "hi" ? "अंश" : "Deg"}</th><th>${LANG === "hi" ? "नक्षत्र" : "Nakshatra"}</th><th>${LANG === "hi" ? "भाव" : "House"}</th><th>${LANG === "hi" ? "स्थिति" : "Status"}</th></tr></thead><tbody>${pRows}</tbody></table>`;

  const shifts = DATA.chalit_shifts || [];
  document.getElementById("chalit-shifts").innerHTML = shifts.length
    ? `<strong>${LANG === "hi" ? "चलित परिवर्तन:" : "Chalit shifts:"}</strong> ` + shifts.map(s => `${esc(s.id)}: H${fmtDigits(s.house_whole)}→C${fmtDigits(s.house_chalit)}`).join(", ")
    : "";

  const cfg = DATA.manifest.config;
  document.getElementById("manifest-line").textContent =
    `Fingerprint: ${DATA.manifest.fingerprint.slice(0, 16)}... | Ayanamsa: ${cfg.ayanamsa} (${fmtDigits(cfg.ayanamsa_value)}°) | Bhava: ${cfg.bhava_system} | DE440s`;
}

/* RIGHT INSPECTOR */
function setInspectorMode(mode) {
  INSPECTOR_MODE = mode;
  document.getElementById("insp-mode-bhava").classList.toggle("active", mode === "bhava");
  document.getElementById("insp-mode-graha").classList.toggle("active", mode === "graha");
  renderInspector();
  if (DATA) wireSvgInteractions();
}

function inspectHouse(h) {
  SELECTED_HOUSE = h;
  INSPECTOR_MODE = "bhava";
  document.getElementById("insp-mode-bhava").classList.add("active");
  document.getElementById("insp-mode-graha").classList.remove("active");
  document.getElementById("workspace").classList.remove("hide-right");
  renderInspector();
  renderChart();
}

function inspectPlanet(pid) {
  SELECTED_PLANET = pid;
  INSPECTOR_MODE = "graha";
  document.getElementById("insp-mode-graha").classList.add("active");
  document.getElementById("insp-mode-bhava").classList.remove("active");
  document.getElementById("workspace").classList.remove("hide-right");
  renderInspector();
  renderChart();
}

function renderInspector() {
  const selEl = document.getElementById("inspector-selector");
  const bodyEl = document.getElementById("inspector-body");
  if (INSPECTOR_MODE === "bhava") {
    selEl.innerHTML = `<div class="house-pills">` + Array.from({length: 12}, (_, i) => i + 1).map(h =>
      `<button type="button" class="pill-btn ${SELECTED_HOUSE === h ? "active" : ""}" onclick="inspectHouse(${h})">${fmtDigits(h)} · ${esc(HOUSE_THEMES[LANG][h])}</button>`
    ).join("") + `</div>`;
    if (!DATA) { bodyEl.innerHTML = `<p class="muted">Generate a Kundali to inspect houses.</p>`; return; }
    const cells = DATA.charts[CHART] || DATA.charts.D1 || [];
    const cell = cells.find(c => c.house === SELECTED_HOUSE) || { house: SELECTED_HOUSE, rashi: 1, planets: [] };
    const rName = RASHI_NAMES[LANG][cell.rashi] || cell.rashi;
    const lordId = RASHI_LORDS[cell.rashi];
    const lordName = PLANET_NAMES[LANG][lordId] || lordId;
    const chalitPlanets = (DATA.charts.CHALIT || []).find(c => c.house === SELECTED_HOUSE)?.planets || [];
    const sav = ANALYSIS?.ashtakavarga?.sav?.[cell.rashi - 1];
    const occupants = cell.planets.filter(p => p !== "AS").map(p =>
      `<button type="button" class="badge accent" style="width:auto;margin:0;cursor:pointer;" onclick="inspectPlanet('${esc(p)}')">${esc(PLANET_NAMES[LANG][p] || p)}</button>`
    ).join("") || `<span class="muted">${LANG === "hi" ? "रिक्त" : "Empty"}</span>`;
    const fnObj = ANALYSIS?.functional_nature?.[lordId];
    const lordNature = fnObj ? `${fnObj.role || ""}${fnObj.maraka ? " · Maraka" : ""}${fnObj.badhaka ? " · Badhaka" : ""}` : "—";

    bodyEl.innerHTML = `
      <div style="margin-bottom:10px;">
        <span class="badge accent">${LANG === "hi" ? "भाव" : "House"} ${fmtDigits(SELECTED_HOUSE)}</span>
        <strong>${esc(HOUSE_THEMES[LANG][SELECTED_HOUSE])}</strong>
      </div>
      <div class="kv-list">
        <div class="kv-item"><span class="kv-k">${LANG === "hi" ? "राशि" : "Sign"}</span><span class="kv-v">${fmtDigits(cell.rashi)} · ${esc(rName)}</span></div>
        <div class="kv-item"><span class="kv-k">${LANG === "hi" ? "भावेश (स्वामी)" : "House Lord"}</span><span class="kv-v">${esc(lordName)} (${esc(lordNature)})</span></div>
        <div class="kv-item"><span class="kv-k">${LANG === "hi" ? "स्थित ग्रह (राशि)" : "Occupants (Rashi)"}</span><span class="kv-v">${occupants}</span></div>
        <div class="kv-item"><span class="kv-k">${LANG === "hi" ? "चलित स्थिति" : "Chalit Placement"}</span><span class="kv-v">${chalitPlanets.length ? esc(chalitPlanets.join(", ")) : "—"}</span></div>
        <div class="kv-item"><span class="kv-k">${LANG === "hi" ? "सर्वाष्टकवर्ग (SAV)" : "SAV Bindus"}</span><span class="kv-v">${sav != null ? fmtDigits(sav) + " / 56" : (MODE === "pro" ? "Loading..." : "Pro Mode")}</span></div>
      </div>
    `;
  } else {
    const pids = ["SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE"];
    selEl.innerHTML = `<div class="planet-pills">` + pids.map(pid =>
      `<button type="button" class="pill-btn ${SELECTED_PLANET === pid ? "active" : ""}" onclick="inspectPlanet('${pid}')">${esc(PLANET_ABBR[LANG][pid] || pid)}</button>`
    ).join("") + `</div>`;
    if (!DATA) { bodyEl.innerHTML = `<p class="muted">Generate a Kundali to inspect planets.</p>`; return; }
    const p = (DATA.planets || []).find(x => x.id === SELECTED_PLANET);
    if (!p) return;
    const pName = PLANET_NAMES[LANG][p.id] || p.id;
    const sb = ANALYSIS?.shadbala?.[p.id];
    const av = ANALYSIS?.avasthas?.[p.id];
    const fnObj = ANALYSIS?.functional_nature?.[p.id];
    const fnText = fnObj ? `${fnObj.role || ""}${fnObj.maraka ? " · Maraka" : ""}${fnObj.badhaka ? " · Badhaka" : ""}` : "—";
    const avText = av ? [av.baladi, av.jagradadi, av.deeptadi].filter(Boolean).join(" · ") : "";
    const dispId = RASHI_LORDS[p.sign];
    const dispName = PLANET_NAMES[LANG][dispId] || dispId;
    bodyEl.innerHTML = `
      <div style="margin-bottom:10px;">
        <span class="badge accent">${esc(p.id)}</span>
        <strong>${esc(pName)}</strong>
        ${p.retrograde ? '<span class="badge warn">Retrograde (R)</span>' : ''}
        ${p.combust ? '<span class="badge err">Combust (C)</span>' : ''}
      </div>
      <div class="kv-list">
        <div class="kv-item"><span class="kv-k">${LANG === "hi" ? "राशि व अंश" : "Sign & Degree"}</span><span class="kv-v">${esc(p.sign_name)} · ${fmtDigits(p.degree)}°</span></div>
        <div class="kv-item"><span class="kv-k">${LANG === "hi" ? "नक्षत्र / चरण" : "Nakshatra / Pada"}</span><span class="kv-v">${esc(p.nakshatra_name)} (${fmtDigits(p.pada)})</span></div>
        <div class="kv-item"><span class="kv-k">${LANG === "hi" ? "भाव (राशि / चलित)" : "House (Rashi / Chalit)"}</span><span class="kv-v">H${fmtDigits(p.house_whole)} / C${fmtDigits(p.house_chalit)}</span></div>
        <div class="kv-item"><span class="kv-k">${LANG === "hi" ? "अवस्था / बल" : "Dignity"}</span><span class="kv-v">${esc(p.dignity)}</span></div>
        <div class="kv-item"><span class="kv-k">${LANG === "hi" ? "राशि स्वामी" : "Dispositor"}</span><span class="kv-v">${esc(dispName)}</span></div>
        <div class="kv-item"><span class="kv-k">${LANG === "hi" ? "कारकत्व" : "Functional Nature"}</span><span class="kv-v">${esc(fnText)}</span></div>
        ${sb ? `<div class="kv-item"><span class="kv-k">Shadbala</span><span class="kv-v">${fmtDigits(Number(sb.rupas || 0).toFixed(2))} / ${fmtDigits(Number(sb.required_rupas || 0).toFixed(1))} Rupas</span></div>` : ""}
        ${avText ? `<div class="kv-item"><span class="kv-k">Avastha</span><span class="kv-v">${esc(avText)}</span></div>` : ""}
      </div>
    `;
  }
}

/* RENDER MODULES */
function renderDasha() {
  if (!DATA) return;
  const periods = DATA.dasha.periods || [];
  const mds = periods.filter(r => r.level === 1);
  const md = mds[SELECTED_MD] || mds[0];
  const ads = md ? periods.filter(r => r.level === 2 && r.lords[0] === md.lords[0] && r.start >= md.start && r.end <= md.end) : [];
  const ad = ads[SELECTED_AD] || ads[0];
  const pds = ad ? periods.filter(r => r.level === 3 && r.lords[0] === ad.lords[0] && r.lords[1] === ad.lords[1] && r.start >= ad.start && r.end <= ad.end) : [];

  const mdRows = mds.map((r, i) =>
    `<tr class="clickable ${i === SELECTED_MD ? "selected" : ""}" tabindex="0" onclick="SELECTED_MD=${i};SELECTED_AD=0;renderDasha()" onkeydown="if(event.key==='Enter'){SELECTED_MD=${i};SELECTED_AD=0;renderDasha()}"><td><b>${esc(PLANET_NAMES[LANG][r.lords[0]] || r.lords[0])}</b></td><td>${fmtDigits(r.start.slice(0, 10))}</td><td>${fmtDigits(r.end.slice(0, 10))}</td></tr>`
  ).join("");
  const adRows = ads.map((r, i) =>
    `<tr class="clickable ${i === SELECTED_AD ? "selected" : ""}" tabindex="0" onclick="SELECTED_AD=${i};renderDasha()" onkeydown="if(event.key==='Enter'){SELECTED_AD=${i};renderDasha()}"><td>${esc(r.lords.join(" / "))}</td><td>${fmtDigits(r.start.slice(0, 10))}</td><td>${fmtDigits(r.end.slice(0, 10))}</td></tr>`
  ).join("");
  const pdRows = pds.map(r =>
    `<tr><td>${esc(r.lords.join(" / "))}</td><td>${fmtDigits(r.start.slice(0, 10))}</td><td>${fmtDigits(r.end.slice(0, 10))}</td></tr>`
  ).join("");

  const ganttBars = mds.slice(0, 9).map((r, i) => {
    const activeCls = i === SELECTED_MD ? "background:var(--accent);color:#fff;" : "background:var(--panel-2,#f1f5f9);color:var(--ink);";
    return `<button type="button" onclick="SELECTED_MD=${i};SELECTED_AD=0;renderDasha()" style="flex:1;min-width:68px;padding:6px 4px;border:1px solid var(--border);border-radius:6px;cursor:pointer;font-size:11px;${activeCls}"><b>${esc(PLANET_ABBR[LANG][r.lords[0]] || r.lords[0])}</b><br/>${fmtDigits(r.start.slice(0, 4))}–${fmtDigits(r.end.slice(0, 4))}</button>`;
  }).join("");

  document.getElementById("sub-dasha-vimshottari").innerHTML =
    `<h3>Vimshottari Mahadasha (${esc(DATA.dasha.birth_lord)}, bal ${fmtDigits(DATA.dasha.balance_years)}y)</h3>` +
    `<div style="display:flex;gap:4px;flex-wrap:wrap;margin:8px 0 12px;">${ganttBars}</div>` +
    `<p class="muted">Click any timeline bar or Mahadasha row to drill down.</p>` +
    `<div class="table-wrap"><table><thead><tr><th>Lord</th><th>Start</th><th>End</th></tr></thead><tbody>${mdRows}</tbody></table></div>` +
    (ads.length ? `<div class="dasha-sub"><h4>Antardasha (${esc(md.lords[0])})</h4><div class="table-wrap"><table><thead><tr><th>Lords</th><th>Start</th><th>End</th></tr></thead><tbody>${adRows}</tbody></table></div></div>` : "") +
    (pds.length ? `<div class="dasha-sub"><h4>Pratyantardasha (${esc(ad.lords.join(" / "))})</h4><div class="table-wrap"><table><thead><tr><th>Lords</th><th>Start</th><th>End</th></tr></thead><tbody>${pdRows}</tbody></table></div></div>` : "");
}

function renderAnalysis() {
  if (!DATA) return;
  const nc = DATA.name_check
    ? `<p><span class="badge ${DATA.name_check.matches ? "ok" : "warn"}">${DATA.name_check.matches ? "Name matches Naam-akshar" : "Name differs from Naam-akshar"}</span> (${esc(DATA.name_check.expected_syllable[LANG])})</p>`
    : "";
  const pRows = DATA.planets.map(p =>
    `<tr class="clickable" onclick="inspectPlanet('${esc(p.id)}')"><td><b>${esc(PLANET_NAMES[LANG][p.id] || p.id)}</b></td><td>${esc(p.sign_name)}</td><td>${fmtDigits(p.degree)}°</td><td>${esc(p.nakshatra_name)} (${fmtDigits(p.pada)})</td><td>H${fmtDigits(p.house_whole)} / C${fmtDigits(p.house_chalit)}</td><td>${esc(p.dignity)}${p.retrograde ? " (R)" : ""}${p.combust ? " (C)" : ""}</td></tr>`
  ).join("");
  document.getElementById("sub-analysis-graha").innerHTML =
    nc + `<div class="table-wrap"><table><thead><tr><th>Body</th><th>Sign</th><th>Deg</th><th>Nakshatra</th><th>House</th><th>Status</th></tr></thead><tbody>${pRows}</tbody></table></div>`;

  const bhavaRows = (DATA.charts.D1 || []).map(c =>
    `<tr class="clickable" onclick="inspectHouse(${c.house})"><td>H${fmtDigits(c.house)} · ${esc(HOUSE_THEMES[LANG][c.house])}</td><td>${esc(RASHI_NAMES[LANG][c.rashi])}</td><td>${esc(PLANET_NAMES[LANG][RASHI_LORDS[c.rashi]])}</td><td>${esc(c.planets.join(", ") || "—")}</td></tr>`
  ).join("");
  document.getElementById("sub-analysis-bhava").innerHTML =
    `<div class="table-wrap"><table><thead><tr><th>House</th><th>Sign</th><th>Lord</th><th>Occupants</th></tr></thead><tbody>${bhavaRows}</tbody></table></div>`;

  const pan = DATA.panchang, av = DATA.avakhada;
  const ikTxt = pan.ishta_kala && pan.ishta_kala.status === "OK" ? pan.ishta_kala.formatted : (pan.ishta_kala?.reason || "—");
  const bhayatTxt = pan.bhayat ? pan.bhayat.formatted : "—";
  const bhabhogTxt = pan.bhabhog ? pan.bhabhog.formatted : "—";
  const bhogyaTxt = pan.bhogya ? pan.bhogya.formatted : "—";
  const nakEl = pan.nakshatra?.elapsed_gpv?.formatted || "—";
  const nakRem = pan.nakshatra?.remaining_gpv?.formatted || "—";
  const nakPct = pan.nakshatra?.elapsed_pct ?? "—";
  const titEl = pan.tithi?.elapsed_gpv?.formatted || "—";
  const titRem = pan.tithi?.remaining_gpv?.formatted || "—";
  const titPct = pan.tithi?.elapsed_pct ?? "—";
  document.getElementById("sub-analysis-panchang").innerHTML =
    `<div class="rule-card"><b>Vara:</b> ${esc(pan.vara.name[LANG])} · <b>Tithi:</b> ${esc(pan.tithi.name[LANG])} · <b>Nakshatra:</b> ${esc(pan.nakshatra.name[LANG])} · <b>Yoga:</b> ${esc(pan.yoga.name[LANG])} · <b>Karana:</b> ${esc(pan.karana.name[LANG])} · <b>Naam Akshar:</b> ${esc(DATA.naam_akshar[LANG])}</div>` +
    `<div class="table-wrap" style="margin-bottom:12px;"><table><tbody>` +
    `<tr><th>${LANG === "hi" ? "इष्टकाल (घटी:पल:विघटी)" : "Ishta Kala (G:P:V)"}</th><td><code>${fmtDigits(ikTxt)}</code></td><th>${LANG === "hi" ? "भयात् (घटी:पल:विघटी)" : "Bhayat (G:P:V)"}</th><td><code>${fmtDigits(bhayatTxt)}</code></td></tr>` +
    `<tr><th>${LANG === "hi" ? "भभोग (घटी:पल:विघटी)" : "Bhabhog (G:P:V)"}</th><td><code>${fmtDigits(bhabhogTxt)}</code></td><th>${LANG === "hi" ? "भोग्य (घटी:पल:विघटी)" : "Bhogya (G:P:V)"}</th><td><code>${fmtDigits(bhogyaTxt)}</code></td></tr>` +
    `<tr><th>${LANG === "hi" ? "नक्षत्र भुक्त / शेष" : "Nakshatra Elapsed / Rem."}</th><td>${fmtDigits(nakEl)} (${fmtDigits(nakPct)}%) / ${fmtDigits(nakRem)}</td><th>${LANG === "hi" ? "तिथि भुक्त / शेष" : "Tithi Elapsed / Rem."}</th><td>${fmtDigits(titEl)} (${fmtDigits(titPct)}%) / ${fmtDigits(titRem)}</td></tr>` +
    `</tbody></table></div>` +
    `<div class="table-wrap"><table><tbody>` +
    `<tr><th>Rashi</th><td>${esc(av.rashi[LANG])}</td><th>Lord</th><td>${esc(av.rashi_lord[LANG])}</td></tr>` +
    `<tr><th>Varna</th><td>${esc(av.varna[LANG])}</td><th>Vashya</th><td>${esc(av.vashya[LANG])}</td></tr>` +
    `<tr><th>Yoni</th><td>${esc(av.yoni[LANG])}</td><th>Gana</th><td>${esc(av.gana[LANG])}</td></tr>` +
    `<tr><th>Nadi</th><td>${esc(av.nadi[LANG])}</td><th>Tatva</th><td>${esc(av.tatva[LANG])}</td></tr>` +
    `<tr><th>Paya</th><td>${esc(av.paya[LANG])}</td><th>Yunja</th><td>${esc(av.yunja[LANG])}</td></tr>` +
    `</tbody></table></div>`;

  if (ANALYSIS) {
    const sbRows = Object.entries(ANALYSIS.shadbala || {}).map(([pid, s]) =>
      `<tr><td><b>${esc(PLANET_NAMES[LANG][pid] || pid)}</b></td><td>${fmtDigits(Number(s.total_rupas || s.rupas || 0).toFixed(2))}</td><td>${fmtDigits(Number(s.sthana || 0).toFixed(1))}</td><td>${fmtDigits(Number(s.dig || 0).toFixed(1))}</td><td>${fmtDigits(Number(s.kala || 0).toFixed(1))}</td><td>${fmtDigits(Number(s.cheshta || 0).toFixed(1))}</td></tr>`
    ).join("");
    document.getElementById("sub-analysis-shadbala").innerHTML =
      `<h3>Shadbala Strength (Rupas)</h3><div class="table-wrap"><table><thead><tr><th>Graha</th><th>Total Rupas</th><th>Sthana</th><th>Dig</th><th>Kala</th><th>Cheshta</th></tr></thead><tbody>${sbRows}</tbody></table></div>`;

    const yList = Array.isArray(ANALYSIS.yogas) ? ANALYSIS.yogas : [];
    const yCards = yList.map(y => {
      const yName = typeof y.name === "object" ? (y.name?.[LANG] || y.name?.en || y.id) : (y.name || y.id || "");
      const yPls = Array.isArray(y.planets) ? y.planets.map(pid => PLANET_NAMES[LANG][pid] || pid).join(", ") : "";
      return `<div class="rule-card"><span class="badge ok">Yoga</span> <strong>${esc(yName)}</strong>${yPls ? ` <span class="muted">(${esc(yPls)})</span>` : ""}</div>`;
    }).join("") || `<p class="muted">No major classical yogas flagged.</p>`;

    const dObj = ANALYSIS.doshas || {};
    const m = dObj.manglik || {};
    const dCards = [
      `<div class="rule-card"><span class="badge ${m.present ? "warn" : "ok"}">Manglik</span> ${m.present ? (m.cancelled ? "Present (Cancelled)" : "Present") : "Not Present"} <span class="muted">(Lagna: ${m.from_lagna ? "Yes" : "No"}, Moon: ${m.from_moon ? "Yes" : "No"})</span></div>`,
      `<div class="rule-card"><span class="badge ${dObj.kaal_sarpa ? "warn" : "ok"}">Kaal Sarpa</span> ${dObj.kaal_sarpa ? "Present" : "Not Present"}</div>`,
      `<div class="rule-card"><span class="badge ${(dObj.graha_yuddha || []).length ? "warn" : "ok"}">Graha Yuddha</span> ${(dObj.graha_yuddha || []).length ? esc(JSON.stringify(dObj.graha_yuddha)) : "None"}</div>`
    ].join("");
    document.getElementById("sub-analysis-yogas").innerHTML = `<h3>Yogas</h3>${yCards}<h3>Doshas</h3>${dCards}`;

    const sav = ANALYSIS.ashtakavarga?.sav || [];
    const savRow = sav.map((v, i) => `<td><b>${fmtDigits(i + 1)}</b> (${esc(RASHI_NAMES[LANG][i + 1])}): ${fmtDigits(v)}</td>`).join("");
    document.getElementById("sub-analysis-ashtakavarga").innerHTML =
      `<h3>Sarvashtakavarga (SAV)</h3><div class="table-wrap"><table><tbody><tr>${savRow.slice(0, savRow.length / 2)}</tr></tbody></table></div>` +
      `<div style="display:grid; grid-template-columns:repeat(auto-fill,minmax(130px,1fr)); gap:8px;">` +
      sav.map((v, i) => `<div class="rule-card" style="margin:0;"><b>${esc(RASHI_NAMES[LANG][i + 1])}</b><div style="font-size:18px;font-weight:700;color:var(--accent);">${fmtDigits(v)}</div></div>`).join("") +
      `</div>`;

    const j = ANALYSIS.jaimini || {};
    const ckRows = (j.chara_karakas || []).map(k =>
      `<tr><td><b>${esc(k.karaka)}</b></td><td>${esc(PLANET_NAMES[LANG][k.planet] || k.planet)}</td><td>${fmtDigits(k.deg_in_sign ?? k.degree ?? "-")}°</td></tr>`
    ).join("");
    document.getElementById("sub-analysis-jaimini").innerHTML =
      `<h3>Chara Karakas</h3><div class="table-wrap"><table><thead><tr><th>Karaka</th><th>Planet</th><th>Deg</th></tr></thead><tbody>${ckRows}</tbody></table></div>` +
      (j.arudha_lagna ? `<p class="muted" style="margin-top:8px;">Arudha Lagna: Rashi ${fmtDigits(j.arudha_lagna)} | Upapada: Rashi ${fmtDigits(j.upapada_lagna)}</p>` : "");

    const pm = ANALYSIS.panchadha_maitri || {};
    const g7 = ["SU", "MO", "MA", "ME", "JU", "VE", "SA"];
    if (Object.keys(pm).length) {
      const pmHdr = g7.map(g => `<th>${esc(PLANET_ABBR[LANG][g] || g)}</th>`).join("");
      const pmRows = g7.map(g1 =>
        `<tr><td><b>${esc(PLANET_ABBR[LANG][g1] || g1)}</b></td>` +
        g7.map(g2 => `<td>${g1 === g2 ? "—" : esc(String(pm[g1]?.[g2] || "—"))}</td>`).join("") +
        `</tr>`
      ).join("");
      const mEl = document.getElementById("sub-analysis-maitri");
      if (mEl) mEl.innerHTML = `<h3>Panchadha Maitri (7×7 Planetary Friendship)</h3><div class="table-wrap"><table><thead><tr><th></th>${pmHdr}</tr></thead><tbody>${pmRows}</tbody></table></div>`;
    }

    const yog = ANALYSIS.yogini_dasha?.periods || ANALYSIS.yogini_dasha || [];
    const yogRows = (Array.isArray(yog) ? yog.slice(0, 16) : []).map(r =>
      `<tr><td><b>${esc(r.yogini || r.lord || "")}</b></td><td>${fmtDigits(String(r.start || "").slice(0, 10))}</td><td>${fmtDigits(String(r.end || "").slice(0, 10))}</td></tr>`
    ).join("");
    document.getElementById("sub-dasha-yogini").innerHTML =
      `<h3>Yogini Dasha</h3><div class="table-wrap"><table><thead><tr><th>Yogini</th><th>Start</th><th>End</th></tr></thead><tbody>${yogRows}</tbody></table></div>`;
  }

  if (MASTER) {
    const ch = MASTER.jaimini?.chara_dasha || [];
    const chRows = (Array.isArray(ch) ? ch.slice(0, 16) : []).map(r =>
      `<tr><td><b>${esc(RASHI_NAMES[LANG][r.sign] || r.sign)}</b></td><td>${fmtDigits(String(r.start || "").slice(0, 10))}</td><td>${fmtDigits(String(r.end || "").slice(0, 10))}</td></tr>`
    ).join("");
    document.getElementById("sub-dasha-chara").innerHTML =
      `<h3>Jaimini Chara Dasha</h3><div class="table-wrap"><table><thead><tr><th>Rashi</th><th>Start</th><th>End</th></tr></thead><tbody>${chRows}</tbody></table></div>`;
    const ash = MASTER.ashtottari_dasha?.periods || MASTER.ashtottari_dasha || [];
    const ashRows = (Array.isArray(ash) ? ash.slice(0, 12) : []).map(r =>
      `<tr><td><b>${esc(r.lord || "")}</b></td><td>${fmtDigits(String(r.start || "").slice(0, 10))}</td><td>${fmtDigits(String(r.end || "").slice(0, 10))}</td></tr>`
    ).join("");
    const trib = MASTER.tribhagi_dasha || [];
    const tribRows = (Array.isArray(trib) ? trib.slice(0, 9) : []).map(r =>
      `<tr><td><b>${esc(PLANET_NAMES[LANG][r.lord] || r.lord)}</b></td><td>${fmtDigits(r.years)}y</td><td>${fmtDigits(String(r.start || "").slice(0, 10))}</td><td>${fmtDigits(String(r.end || "").slice(0, 10))}</td></tr>`
    ).join("");
    document.getElementById("sub-dasha-ashtottari").innerHTML =
      `<h3>Ashtottari Dasha</h3><div class="table-wrap"><table><thead><tr><th>Lord</th><th>Start</th><th>End</th></tr></thead><tbody>${ashRows}</tbody></table></div>` +
      (tribRows ? `<h3 style="margin-top:14px;">Tribhagi Dasha (80-Yr)</h3><div class="table-wrap"><table><thead><tr><th>Lord</th><th>Years</th><th>Start</th><th>End</th></tr></thead><tbody>${tribRows}</tbody></table></div>` : "");

    const kp = MASTER.kp || {};
    const kpEl = document.getElementById("sub-analysis-kp");
    if (kpEl && (kp.planets || kp.cusps)) {
      const kpPRows = (kp.planets || []).map(r =>
        `<tr><td><b>${esc(PLANET_NAMES[LANG][r.id] || r.id)}</b></td><td>${fmtDigits(r.longitude)}°</td><td>${esc(r.sign_lord)}</td><td>${esc(r.star_lord)}</td><td>${esc(r.sub_lord)}</td><td>${esc(r.sub_sub_lord)}</td></tr>`
      ).join("");
      const kpCRows = (kp.cusps || []).map(r =>
        `<tr><td><b>H${fmtDigits(r.house)}</b></td><td>${esc(r.sign_lord)} / ${esc(r.star_lord)} / ${esc(r.sub_lord)}</td><td>${esc((kp.significators?.[r.house] || []).join(", "))}</td></tr>`
      ).join("");
      kpEl.innerHTML =
        `<h3>KP Planetary Star / Sub / Sub-Sub Lords (KPLONG)</h3><div class="table-wrap"><table><thead><tr><th>Body</th><th>Lon</th><th>SL</th><th>NL</th><th>Sub</th><th>SS</th></tr></thead><tbody>${kpPRows}</tbody></table></div>` +
        `<h3 style="margin-top:14px;">KP Cuspal Sub-Lords &amp; 4-Step Significators (KPSIGN)</h3><div class="table-wrap"><table><thead><tr><th>Cusp</th><th>SL / NL / Sub</th><th>Significators</th></tr></thead><tbody>${kpCRows}</tbody></table></div>`;
    }
    const ex = MASTER.jaimini?.extended_special_lagnas || {};
    const avMap = MASTER.avasthas || {};
    const avRows = Object.entries(avMap).map(([pid, av]) =>
      `<tr><td><b>${esc(PLANET_NAMES[LANG][pid] || pid)}</b></td><td>${esc(av.baladi)}</td><td>${esc(av.jagradadi)}</td><td>${esc(av.deeptadi)}</td><td>${esc(av.lajjitadi || "-")}</td><td>${esc(av.shayanadi || "-")}</td></tr>`
    ).join("");
    const up17 = MASTER.upagrahas_17 || {};
    const upHtml = Object.entries(up17).map(([n, v]) => `<span class="badge">${esc(n)}: ${esc(RASHI_NAMES[LANG][v.sign] || v.sign)}</span>`).join(" ");
    const jEl = document.getElementById("sub-analysis-jaimini");
    if (jEl && (Object.keys(ex).length || avRows)) {
      jEl.innerHTML +=
        `<p class="muted" style="margin-top:8px;">Indu Lagna: ${esc(RASHI_NAMES[LANG][ex.indu_lagna_sign] || ex.indu_lagna_sign || "-")} · Bhava Lagna: ${esc(RASHI_NAMES[LANG][ex.bhava_lagna_sign] || ex.bhava_lagna_sign || "-")} · Sree Lagna: ${esc(RASHI_NAMES[LANG][ex.sree_lagna_sign] || ex.sree_lagna_sign || "-")}</p>` +
        (avRows ? `<h4 style="margin-top:12px;">5-Fold Planetary Avasthas (Baladi / Jagradadi / Deeptadi / Lajjitadi / Shayanadi)</h4><div class="table-wrap"><table><thead><tr><th>Graha</th><th>Baladi</th><th>Jagradadi</th><th>Deeptadi</th><th>Lajjitadi</th><th>Shayanadi</th></tr></thead><tbody>${avRows}</tbody></table></div>` : "") +
        (upHtml ? `<h4 style="margin-top:12px;">17 Upagrahas</h4><div style="display:flex;flex-wrap:wrap;gap:6px;">${upHtml}</div>` : "");
    }
  }
}

function renderDashboard() {
  const el = document.getElementById("dashboard-overview");
  if (!el || !DATA) return;
  const mo = DATA.planets.find(p => p.id === "MO") || {};
  const doms = (PRED?.domains || []).map(d => {
    const sc = Number(d.score || 50);
    return `<div class="rule-card" style="margin:0;">` +
      `<div style="display:flex;justify-content:space-between;"><b>${esc(d.title?.[LANG] || d.domain)}</b><span><b>${fmtDigits(sc)}/100</b></span></div>` +
      `<div style="height:8px;background:#e2e8f0;border-radius:4px;margin-top:6px;overflow:hidden;"><div style="width:${Math.min(100, sc)}%;height:100%;background:var(--accent);"></div></div>` +
      `<div class="muted" style="font-size:11px;margin-top:4px;">${esc(d.outlook?.[LANG] || "")}</div></div>`;
  }).join("");
  el.innerHTML =
    `<div class="card"><h3>${LANG === "hi" ? "कुंडली एवं भविष्यवाणी डैशबोर्ड" : "Executive Horoscope & Predictive Dashboard"}</h3>` +
    `<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px;margin:10px 0;">` +
    `<div class="rule-card" style="margin:0;"><span class="muted">Lagna</span><div><b>${esc(RASHI_NAMES[LANG][DATA.lagna.sign])}</b> (${fmtDigits(DATA.lagna.degree)}°)</div></div>` +
    `<div class="rule-card" style="margin:0;"><span class="muted">Moon &amp; Nakshatra</span><div><b>${esc(mo.sign_name || "")}</b> · ${esc(mo.nakshatra_name || "")}</div></div>` +
    `<div class="rule-card" style="margin:0;"><span class="muted">Birth Dasha</span><div><b>${esc(DATA.dasha.birth_lord)}</b> (${fmtDigits(DATA.dasha.balance_years)}y bal)</div></div>` +
    `<div class="rule-card" style="margin:0;"><span class="muted">Engine</span><div><b>${esc(DATA.manifest?.config?.ayanamsa || "LAHIRI")}</b> · DE440s</div></div>` +
    `</div>` +
    `<div style="display:flex;gap:8px;flex-wrap:wrap;margin:10px 0;">` +
    `<button type="button" style="width:auto;" onclick="document.getElementById('m-kundali').click(); selectChart('SUDARSHAN', document.getElementById('c-SUDARSHAN'))">Sudarshan Chakra</button>` +
    `<button type="button" class="secondary" style="width:auto;" onclick="document.getElementById('m-predictions').click()">AI Astrologer &amp; Evidence</button>` +
    `<button type="button" class="secondary" style="width:auto;" onclick="document.getElementById('m-tools').click()">Varshaphal &amp; 36 Sahams</button>` +
    `<button type="button" class="secondary" style="width:auto;" onclick="document.getElementById('m-workspace').click()">Client CRM &amp; Research Lab</button>` +
    `</div>` +
    (doms ? `<h4 style="margin-top:12px;">Domain P/C/A/T Overview</h4><div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px;">${doms}</div>` : "") +
    `</div>`;
}

function renderAll() {
  if (!DATA) return;
  renderDashboard();
  renderChart();
  renderInspector();
  renderDasha();
  renderAnalysis();

  if (UNCERTAINTY) {
    const items = Object.entries(UNCERTAINTY.fields || {}).map(([k, v]) => {
      const cls = v.status === "STABLE" ? "ok" : (v.status === "VARIABLE" ? "warn" : "err");
      return `<tr><td>${esc(k)}</td><td><span class="badge ${cls}">${esc(v.status)}</span></td><td>${esc(JSON.stringify(v.values || v.value || ""))}</td></tr>`;
    }).join("");
    document.getElementById("tab-uncertainty").innerHTML =
      `<p class="muted">Mode: ${esc(UNCERTAINTY.mode)} | Window: ±${fmtDigits(UNCERTAINTY.window_minutes)} min</p>` +
      `<div class="table-wrap"><table><thead><tr><th>Field</th><th>Status</th><th>Values</th></tr></thead><tbody>${items}</tbody></table></div>`;
  }

  const fmtProv = (item) => {
    const p = item.provenance || {};
    const facts = item.facts_used ? Object.entries(item.facts_used).map(([k, v]) => `${k}=${v}`).join(", ") : "";
    const lbl = LANG === "hi" ? "स्रोत व नियम विवरण" : "Source & Rule Provenance";
    return `<details class="muted pro-only" style="margin-top:4px;"><summary style="cursor:pointer;">${lbl}</summary>` +
      `<div style="margin-top:4px;"><b>${esc(item.rule_id || "")}</b> · Tier ${esc(item.tier || "")} · ${esc(p.school || "")} · ${esc(p.source_text || "")} (${esc(p.reference || "")})` +
      (facts ? `<br/>Facts: ${esc(facts)}` : "") + `</div></details>`;
  };

  if (KB) {
    document.getElementById("sub-predictions-kb").innerHTML =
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
        `<div class="table-wrap"><table><thead><tr><th>${LANG === "hi" ? "क्षेत्र" : "Domain"}</th><th>P</th><th>C</th><th>A</th><th>T</th><th>${LANG === "hi" ? "अंक" : "Index"}</th><th>${LANG === "hi" ? "स्थिति" : "Outlook"}</th></tr></thead><tbody>` +
        PRED.domains.map(d =>
          `<tr><td>${esc(d.title[LANG])}</td><td>${d.natal_promise_score != null ? Math.round(d.natal_promise_score * 100) + "%" : "—"}</td><td>${d.delivery_capacity_score != null ? Math.round(d.delivery_capacity_score * 100) + "%" : "—"}</td><td>${d.affliction_load != null ? Math.round(d.affliction_load * 100) + "%" : "—"}</td><td>${d.activation_score != null ? Math.round(d.activation_score * 100) + "%" : "—"}</td><td><strong>${fmtDigits(d.score)}/${fmtDigits(100)}</strong></td><td>${esc(d.outlook[LANG])}</td></tr>`
        ).join("") + `</tbody></table></div>`
      : "";
    const synHtml = (PRED.synthesis_statements || []).length
      ? `<h3 style="margin-top:16px;">${LANG === "hi" ? "विशेष बहु-स्तरीय समन्वय" : "Multi-Pillar Synthesis"}</h3>` +
        PRED.synthesis_statements.map(st => {
          const tr = st.evidence_trace || {};
          const fams = (tr.independent_evidence_families || []).join(", ");
          const mfacts = (tr.matched_facts || []).join(", ");
          return `<div class="rule-card">${esc(st.text[LANG])}<details class="pro-only muted"><summary style="cursor:pointer;">${LANG === "hi" ? "तर्क व साक्ष्य विवरण" : "Why this insight (Evidence Trace)"}</summary><div><strong>${esc(st.rule_id)}</strong> · Tier ${esc(st.tier)} · ${esc(st.provenance.source_text || "")} (${esc(st.provenance.reference || "")})<br/>Families: <code>${esc(fams)}</code> · Facts: <code>${esc(mfacts)}</code></div></details></div>`;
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
            return `<div class="rule-card">${esc(st.text[LANG])}<details class="pro-only muted"><summary style="cursor:pointer;">${LANG === "hi" ? "आधार व साक्ष्य विवरण" : "Evidence Trace"}</summary><div><strong>${esc(st.rule_id)}</strong> · Tier ${esc(st.tier)} · Confidence ${fmtDigits(Math.round((tr.confidence || 1) * 100))}%</div></details></div>`;
          }).join("");
        }).join("")
      : "";
    const connList = PRED.connective_insights || [];
    const connHtml = connList.length
      ? `<h3 style="margin-top:16px;">${LANG === "hi" ? "नक्षत्र, पद, गोचर व दशा समन्वय (विस्तारित ज्ञान कोष)" : "Nakshatra, Pada, Gochara & Connective Insights"}</h3>` +
        connList.map(c =>
          `<div class="rule-card">${esc(c[LANG] || c.hi)}<details class="pro-only muted"><summary style="cursor:pointer;">${LANG === "hi" ? "स्रोत व नियम विवरण" : "Source & Locator"}</summary><div><strong>${esc(c.id)}</strong> · ${esc(c.bank)} · ${esc(c.aspect_system)} · ${esc(c.source)} (${esc(c.locator)})</div></details></div>`
        ).join("")
      : "";
    document.getElementById("sub-predictions-profile").innerHTML = rankedHtml + profHtml + synHtml + connHtml + domHtml;
    document.getElementById("sub-predictions-evidence").innerHTML =
      `<h3>Evidence Trace Registry</h3>` +
      rankedList.map(st => {
        const tr = st.evidence_trace || {};
        return `<div class="rule-card"><b>${esc(st.rule_id)}</b> · Tier ${esc(st.tier)} · Confidence ${fmtDigits(Math.round((tr.confidence || 1) * 100))}%<div>${esc(st.text[LANG])}</div><div class="muted">Families: <code>${esc((tr.independent_evidence_families || []).join(", "))}</code> · Facts: <code>${esc((tr.matched_facts || []).join(", "))}</code></div></div>`;
      }).join("");
  }

  if (FORECAST) {
    const mCards = (FORECAST.monthly_phaladesh || []).map(m =>
      `<div class="rule-card" style="margin-bottom:10px;">
        <div style="font-weight:700; color:var(--accent);">${esc(m.title[LANG] || m.title.hi)}</div>
        <div class="muted" style="font-size:12px; margin-bottom:6px;">(${esc(m.basis[LANG] || m.basis.hi)})</div>
        <div style="line-height:1.6;">${esc(m.text[LANG] || m.text.hi)}</div>
      </div>`
    ).join("");
    const mHeading = `<h3>${LANG === "hi" ? "१२-मासिक फलादेश (सरल ज्योतिषी शैली)" : "12-Month Phaladesh (Astrologer Summary)"}</h3>`;
    const evRows = FORECAST.events.slice(0, 40).map(e =>
      `<tr><td>${fmtDigits(e.utc.slice(0, 16))}</td><td>${esc(e.body)}</td><td>${esc(e.type)}</td><td>${fmtDigits(e.sign || "")}</td><td>${fmtDigits(e.house_from_lagna || "")}</td></tr>`
    ).join("");
    document.getElementById("sub-dasha-forecast").innerHTML =
      (mCards ? mHeading + mCards : "") +
      `<p class="muted" style="margin-top:14px;">Events: ${fmtDigits(FORECAST.events.length)} | Sade Sati: ${fmtDigits(FORECAST.sade_sati_intervals.length)} | Double transit: ${fmtDigits(FORECAST.double_transit_windows.length)}</p>` +
      `<div class="table-wrap"><table><thead><tr><th>UTC</th><th>Body</th><th>Type</th><th>Sign</th><th>House</th></tr></thead><tbody>${evRows}</tbody></table></div>`;
  }

  if (PRED && PRED.yearly_outlook) {
    const yoRows = PRED.yearly_outlook.map(y => {
      const dashaTxt = `${PLANET_NAMES[LANG][y.md] || y.md} / ${PLANET_NAMES[LANG][y.ad] || y.ad} / ${PLANET_NAMES[LANG][y.pd] || y.pd}`;
      return `<tr><td><b>${fmtDigits(y.year)}</b></td><td>${esc(dashaTxt)}</td><td>H${fmtDigits(y.ju_house)} (SAV ${fmtDigits(y.ju_sav)})</td><td>H${fmtDigits(y.sa_house)} (SAV ${fmtDigits(y.sa_sav)})</td><td>${esc((y.activated_domains || []).join(", "))}</td></tr>`;
    }).join("");
    document.getElementById("sub-dasha-timeline").innerHTML =
      `<h3>${LANG === "hi" ? "१०-वर्षीय व्यक्तिगत ज्योतिषीय समय-रेखा" : "10-Year Jyotish Outlook"}</h3>` +
      `<div class="table-wrap"><table><thead><tr><th>Year</th><th>Dasha (MD/AD/PD)</th><th>Jupiter</th><th>Saturn</th><th>Focus Areas</th></tr></thead><tbody>${yoRows}</tbody></table></div>`;
  }

  initInteractiveTools();
}

function initInteractiveTools() {
  const askEl = document.getElementById("sub-predictions-ask");
  if (askEl && askEl.dataset.lang !== LANG) {
    const prevQ = document.getElementById("ask-input")?.value || "";
    askEl.dataset.lang = LANG;
    const presets = LANG === "hi" ? [
      "करियर परिवर्तन के लिए कौन सा समय अनुकूल है?",
      "विवाह और साझेदारी के योग कब प्रबल हैं?",
      "उच्च शिक्षा और शोध के लिए कैसा समय है?"
    ] : [
      "Should I consider a career change in the next 12 months?",
      "When are partnership or marriage windows strongest?",
      "How supportive is my chart for higher education?"
    ];
    const chips = presets.map(q =>
      `<button type="button" class="tab" onclick="askQuestion(${JSON.stringify(q).replace(/"/g, '&quot;')})">${esc(q)}</button>`
    ).join(" ");
    askEl.innerHTML = `
      <p class="muted">${LANG === "hi" ? "अपने जन्म-चक्र, वर्तमान दशा और गोचर के आधार पर प्रश्न पूछें।" : "Ask a life decision question grounded in your natal chart, active Dasha, and transits."}</p>
      <div style="display:flex; gap:6px; flex-wrap:wrap; margin-bottom:10px;">${chips}</div>
      <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center; margin-bottom:12px;">
        <input id="ask-input" type="text" style="flex:1; min-width:220px;" value="${esc(prevQ)}" placeholder="${LANG === "hi" ? "अपना प्रश्न लिखें..." : "Type your question..."}" />
        <select id="ask-interval" style="width:auto;">
          <option value="0">±0 min</option><option value="5">±5 min</option><option value="15" selected>±15 min</option><option value="30">±30 min</option>
        </select>
        <select id="ask-lang" style="width:auto;">
          <option value="en">EN</option><option value="hi">HI</option><option value="hinglish">Hinglish</option>
        </select>
        <button type="button" style="width:auto; margin:0;" onclick="askQuestion()">${LANG === "hi" ? "विश्लेषण करें" : "Analyze"}</button>
        <button type="button" class="secondary" style="width:auto;" onclick="runWhatIfAsk()">${LANG === "hi" ? "समय-परिवर्तन (What-If)" : "What-If (±Δm)"}</button>
        <button type="button" class="secondary" style="width:auto;" onclick="saveAiCorrection()">${LANG === "hi" ? "सुधार सहेजें" : "Save Correction"}</button>
      </div>
      <div id="ask-result"></div>`;
  }
  if (window.ASK_DATA) renderAskResult(window.ASK_DATA);

  const prEl = document.getElementById("sub-tools-prashna");
  if (prEl && prEl.dataset.lang !== LANG) {
    prEl.dataset.lang = LANG;
    prEl.innerHTML = `
      <div class="card">
        <h3>${LANG === "hi" ? "प्रश्न कुंडली विश्लेषण (Prashna)" : "Prashna (Horary) Evaluation"}</h3>
        <div style="display:flex; gap:8px; flex-wrap:wrap; margin-bottom:10px;">
          <input id="prasna-q" type="text" style="flex:1;" placeholder="${LANG === "hi" ? "प्रश्न लिखें..." : "Enter horary question..."}" />
          <select id="prasna-cat" style="width:auto;">
            <option value="general">General</option><option value="career">Career</option><option value="marriage">Marriage</option><option value="health">Health</option>
          </select>
          <button type="button" style="width:auto; margin:0;" onclick="runPrashna()">${LANG === "hi" ? "प्रश्न जाँचें" : "Evaluate"}</button>
        </div>
        <div id="prasna-result"></div>
      </div>`;
  }

  const muhEl = document.getElementById("sub-tools-muhurta");
  if (muhEl && muhEl.dataset.lang !== LANG) {
    muhEl.dataset.lang = LANG;
    muhEl.innerHTML = `
      <div class="card">
        <h3>${LANG === "hi" ? "व्यक्तिगत मुहूर्त निर्णय" : "Personalized Muhurta Decision"}</h3>
        <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center; margin-bottom:8px;">
          <input id="muh-date" type="date" value="2026-12-15" style="width:auto;" />
          <select id="muh-act" style="width:auto;">
            <option value="general">General</option><option value="career">Career</option><option value="marriage">Marriage</option><option value="property">Property</option><option value="travel">Travel</option>
          </select>
          <button type="button" style="width:auto; margin:0;" onclick="runMuhurtaDecision()">${LANG === "hi" ? "मुहूर्त जाँचें" : "Evaluate Muhurta"}</button>
        </div>
        <div id="muh-result" style="margin-top:10px;"></div>
      </div>
      <div class="card" style="margin-top:12px;">
        <h3>${LANG === "hi" ? "118 मुहूर्त कार्यक्रम एवं स्कोरिंग" : "118-Event Electional Muhurta Scorer"}</h3>
        <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center; margin-bottom:8px;">
          <select id="muh-ev-select" style="width:auto; max-width:320px;"></select>
          <input id="muh-ev-elems" type="text" value="T,D,N,L,M12,TG" placeholder="Active elements (e.g. T,D,N,L)" style="width:220px;" />
          <button type="button" style="width:auto; margin:0;" onclick="scoreMuhurtaEvent()">${LANG === "hi" ? "स्कोर देखें" : "Score Event"}</button>
        </div>
        <div id="muh-ev-result"></div>
      </div>`;
    loadMuhurtaEvents();
  }

  const vpEl = document.getElementById("sub-tools-varshaphal");
  if (vpEl && vpEl.dataset.lang !== LANG) {
    vpEl.dataset.lang = LANG;
    vpEl.innerHTML = `
      <div class="card">
        <h3>${LANG === "hi" ? "ताजिक वर्षफल (पंचवर्गीय बल, मुद्धा दशा एवं 36 सहम)" : "Tajika Varshaphal (Panchavargiya Bala, Mudda Dasha & 36 Sahams)"}</h3>
        <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center; margin-bottom:8px;">
          <input id="vp-year" type="number" value="2026" min="1900" max="2100" style="width:110px;" />
          <button type="button" style="width:auto; margin:0;" onclick="runVarshaphalCard()">${LANG === "hi" ? "वर्षफल देखें" : "Evaluate Varshaphal"}</button>
        </div>
        <div id="vp-result"></div>
      </div>`;
  }

  const ssEl = document.getElementById("sub-dasha-sadesati");
  if (ssEl && ssEl.dataset.lang !== LANG) {
    ssEl.dataset.lang = LANG;
    ssEl.innerHTML = `
      <div class="card">
        <h3>${LANG === "hi" ? "30-वर्षीय साढ़ेसाती एवं ढैय्या अवधि" : "30-Year Saturn Sade Sati & Dhaiyya Windows"}</h3>
        <button type="button" style="width:auto; margin:0;" onclick="runSadeSatiWindows()">${LANG === "hi" ? "साढ़ेसाती गणना करें" : "Compute Sade Sati Windows"}</button>
        <div id="sadesati-result" style="margin-top:10px;"></div>
      </div>`;
  }

  const csEl = document.getElementById("sub-predictions-cross");
  if (csEl && csEl.dataset.lang !== LANG) {
    csEl.dataset.lang = LANG;
    csEl.innerHTML = `
      <div class="card">
        <h3>${LANG === "hi" ? "क्रॉस-सिस्टम इंटेलिजेंस एवं साक्ष्य ट्री" : "Cross-System Intelligence & Prediction Evidence Explorer"}</h3>
        <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center; margin-bottom:8px;">
          <select id="cs-domain" style="width:auto;">
            <option value="career">Career</option><option value="marriage">Marriage</option><option value="wealth">Wealth</option><option value="education">Education</option><option value="family">Family</option>
          </select>
          <button type="button" style="width:auto; margin:0;" onclick="runCrossSystem()">${LANG === "hi" ? "तुलनात्मक विश्लेषण" : "Explore Evidence Tree"}</button>
        </div>
        <div id="cs-result"></div>
      </div>`;
  }

  const crmEl = document.getElementById("sub-workspace-crm");
  if (crmEl && crmEl.dataset.lang !== LANG) {
    crmEl.dataset.lang = LANG;
    crmEl.innerHTML = `
      <div class="card">
        <h3>${LANG === "hi" ? "ग्राहक एवं परामर्श प्रबंधन (Client CRM)" : "Client CRM & Consultation Copilot"}</h3>
        <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center; margin-bottom:8px;">
          <input id="crm-name" type="text" placeholder="Client Name" style="width:180px;" />
          <input id="crm-phone" type="text" placeholder="Phone / Email" style="width:160px;" />
          <button type="button" style="width:auto; margin:0;" onclick="createCrmClient()">Add Client</button>
          <button type="button" class="secondary" style="width:auto;" onclick="loadCrmClients()">Refresh Clients</button>
        </div>
        <div id="crm-clients-list"></div>
      </div>
      <div class="card" style="margin-top:12px;">
        <h3>${LANG === "hi" ? "परामर्श अपॉइंटमेंट कैलेंडर" : "Consultation Appointment Calendar"}</h3>
        <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center; margin-bottom:8px;">
          <input id="appt-title" type="text" value="Kundali Consultation" style="width:180px;" />
          <input id="appt-dt" type="datetime-local" value="2026-12-15T11:00" style="width:auto;" />
          <button type="button" style="width:auto; margin:0;" onclick="scheduleAppt()">${LANG === "hi" ? "अपॉइंटमेंट जोड़ें" : "Schedule"}</button>
          <button type="button" class="secondary" style="width:auto;" onclick="loadAppts()">${LANG === "hi" ? "सूची देखें" : "Refresh"}</button>
        </div>
        <div id="appt-result"></div>
      </div>`;
  }

  const chkEl = document.getElementById("sub-tools-chakras");
  if (chkEl && chkEl.dataset.lang !== LANG) {
    chkEl.dataset.lang = LANG;
    chkEl.innerHTML = `
      <div class="card">
        <h3>Traditional Chakras, KP 1–249 Horary, BNN &amp; Lal Kitab</h3>
        <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-bottom:8px;">
          <button type="button" style="width:auto;margin:0;" onclick="runTraditionalChakras()">Compute Chakras &amp; BNN</button>
          <input id="kp-num" type="number" min="1" max="249" value="108" style="width:90px;" />
          <button type="button" class="secondary" style="width:auto;" onclick="runKpHorary()">KP 1–249 Horary</button>
        </div>
        <div id="chakras-result"></div>
      </div>
      <div class="card" style="margin-top:12px;">
        <h3>Numerology (Lo Shu Grid) &amp; Vastu (Kua)</h3>
        <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-bottom:8px;">
          <select id="vastu-facing" style="width:auto;"><option value="North">North</option><option value="East">East</option><option value="South">South</option><option value="West">West</option></select>
          <button type="button" style="width:auto;margin:0;" onclick="runNumVastu()">Evaluate Numerology &amp; Vastu</button>
        </div>
        <div id="num-vastu-result"></div>
      </div>`;
  }

  const labEl = document.getElementById("sub-workspace-lab");
  if (labEl && labEl.dataset.lang !== LANG) {
    labEl.dataset.lang = LANG;
    labEl.innerHTML = `
      <div class="card">
        <h3>${LANG === "hi" ? "ज्योतिष अनुसंधान प्रयोगशाला (Research Lab)" : "Astrology Research Laboratory"}</h3>
        <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center; margin-bottom:8px;">
          <input id="res-ev-dom" type="text" value="career" placeholder="Event domain" style="width:120px;" />
          <button type="button" style="width:auto; margin:0;" onclick="importResearchChart()">${LANG === "hi" ? "वर्तमान कुंडली जोड़ें" : "Import Current Chart"}</button>
          <input id="res-q-pih" type="text" placeholder="Planet:House (e.g. JU:10)" style="width:165px;" />
          <input id="res-q-deg" type="text" placeholder="Deg (e.g. SU:0-360)" style="width:140px;" />
          <button type="button" class="secondary" style="width:auto;" onclick="searchResearchCharts()">${LANG === "hi" ? "खोजें" : "Search Charts"}</button>
          <button type="button" class="secondary" style="width:auto;" onclick="runResearchExperiment()">${LANG === "hi" ? "नियम परीक्षण" : "Run Hypothesis"}</button>
          <button type="button" class="secondary" style="width:auto;" onclick="loadResearchDashboard()">${LANG === "hi" ? "डैशबोर्ड" : "Lab Dashboard"}</button>
        </div>
        <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center; margin-bottom:8px;">
          <input id="sme-case-id" type="text" placeholder="Case ID for SME Review" style="width:165px;" />
          <input id="sme-rating" type="number" min="0" max="4" value="4" style="width:70px;" />
          <input id="sme-notes" type="text" placeholder="SME annotation notes" style="width:220px;" />
          <button type="button" class="secondary" style="width:auto;" onclick="submitSmeAnnotation()">Save SME Annotation</button>
        </div>
        <div id="res-result"></div>
      </div>`;
  }

  const btrEl = document.getElementById("sub-tools-btr");
  if (btrEl && btrEl.dataset.lang !== LANG) {
    btrEl.dataset.lang = LANG;
    btrEl.innerHTML = `
      <div class="card">
        <h3>${LANG === "hi" ? "जन्म-समय संशोधन (BTR) एवं परामर्श नोट्स" : "Birth-Time Rectification (BTR) & Notes"}</h3>
        <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center; margin-bottom:10px;">
          <select id="btr-window" style="width:auto;"><option value="15">±15 min</option><option value="30" selected>±30 min</option><option value="60">±60 min</option></select>
          <input id="btr-ev-date" type="date" value="2015-06-15" style="width:auto;" />
          <select id="btr-ev-dom" style="width:auto;"><option value="career">Career</option><option value="marriage">Marriage</option><option value="education">Education</option><option value="progeny">Progeny</option></select>
          <button type="button" style="width:auto; margin:0;" onclick="runBtr()">${LANG === "hi" ? "BTR जाँचें" : "Run Rectification"}</button>
          <button type="button" class="secondary" style="width:auto;" onclick="exportNotes()">${LANG === "hi" ? "नोट्स (.md)" : "Export Notes (.md)"}</button>
        </div>
        <div id="btr-result"></div>
      </div>`;
  }

  const synEl = document.getElementById("sub-tools-synastry");
  if (synEl && synEl.dataset.lang !== LANG) {
    synEl.dataset.lang = LANG;
    synEl.innerHTML = `
      <div class="card">
        <h3>${LANG === "hi" ? "कुंडली मिलान (अष्टकूट + D9 + जैमिनी)" : "Synastry & Compatibility"}</h3>
        <div class="row" style="margin-bottom:10px;">
          <div><label>Partner Birth Time</label><input id="syn-local" type="datetime-local" value="1992-08-20T14:15" /></div>
          <div><label>Timezone</label><input id="syn-zone" type="text" value="Asia/Kolkata" /></div>
          <div><label>Lat</label><input id="syn-lat" type="number" step="0.0001" value="28.6139" /></div>
          <div><label>Lon</label><input id="syn-lon" type="number" step="0.0001" value="77.2090" /></div>
        </div>
        <button type="button" style="width:auto; margin:0;" onclick="runSynastry()">${LANG === "hi" ? "मिलान विश्लेषण करें" : "Analyze Synastry"}</button>
        <div id="syn-result" style="margin-top:10px;"></div>
      </div>`;
  }
}

async function runPrashna() {
  const out = document.getElementById("prasna-result");
  out.innerHTML = `<p class="muted">${I18N[LANG].computing}</p>`;
  const q = document.getElementById("prasna-q")?.value || "General inquiry";
  const cat = document.getElementById("prasna-cat")?.value || "general";
  const res = await fetch("/v1/prasna/evaluate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question: q, category: cat, latitude: parseFloat(document.getElementById("lat").value), longitude: parseFloat(document.getElementById("lon").value), zone: document.getElementById("zone").value })
  });
  if (!res.ok) { out.innerHTML = `<div class="error-box">${esc(await res.text())}</div>`; return; }
  const d = await res.json();
  out.innerHTML = `<div class="rule-card"><b>${esc(d.verdict || d.outcome || "Evaluated")}</b><p>${esc(d.summary?.[LANG] || d.summary?.en || JSON.stringify(d))}</p></div>`;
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
  if (!res.ok) { out.innerHTML = `<div class="error-box">${esc(await res.text())}</div>`; return; }
  const rows = await res.json();
  const trs = rows.map(r => `<tr><td><b>${fmtDigits(r.offset_minutes >= 0 ? "+" + r.offset_minutes : r.offset_minutes)} min</b></td><td>${esc(r.local)}</td><td>${fmtDigits(r.lagna_sign)}</td><td>${fmtDigits(r.d9_lagna)}</td><td><b>${fmtDigits(r.score)}</b></td></tr>`).join("");
  out.innerHTML = `<div class="table-wrap"><table><thead><tr><th>Offset</th><th>Local</th><th>Lagna</th><th>D9</th><th>Score</th></tr></thead><tbody>${trs}</tbody></table></div>`;
}

function exportNotes() {
  const lines = ["# ParasharChakshu Consultation Brief", ""];
  if (DATA) lines.push(`- Lagna Rashi: ${DATA.lagna?.sign} | Moon Rashi: ${(DATA.planets || []).find(p => p.id === "MO")?.sign || "-"}`);
  if (PRED && PRED.domains) {
    lines.push("", "## Domain Summary");
    for (const d of PRED.domains) lines.push(`- ${d.domain}: Promise=${Math.round((d.natal_promise_score || 0) * 100)}%, Capacity=${Math.round((d.delivery_capacity_score || 0) * 100)}%, Activation=${Math.round((d.activation_score || 0) * 100)}%`);
  }
  const blob = new Blob([lines.join("\\n")], { type: "text/markdown" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "parashar-consultation-notes.md";
  a.click();
}

async function runSynastry() {
  const out = document.getElementById("syn-result");
  out.innerHTML = `<p class="muted">${I18N[LANG].computing}</p>`;
  const lv = document.getElementById("syn-local")?.value || "1992-08-20T14:15";
  const partner = {
    local: lv.length === 16 ? lv + ":00" : lv,
    latitude: parseFloat(document.getElementById("syn-lat")?.value || "28.6139"),
    longitude: parseFloat(document.getElementById("syn-lon")?.value || "77.2090"),
    zone: document.getElementById("syn-zone")?.value || "Asia/Kolkata"
  };
  const res = await fetch("/v1/kundali/synastry-brief", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ chart_a: payload(), chart_b: partner }) });
  if (!res.ok) { out.innerHTML = `<div class="error-box">${esc(await res.text())}</div>`; return; }
  const d = await res.json();
  const k = d.ashta_koota?.kootas || {};
  const kRows = Object.entries(k).map(([name, pts]) => `<tr><td><b>${esc(name.toUpperCase())}</b></td><td>${fmtDigits(pts)}</td></tr>`).join("");
  out.innerHTML =
    `<p><b>${esc(d.tier)} (${fmtDigits(d.ashta_koota?.total_gunas)}/36)</b> · Manglik Balanced: ${d.ashta_koota?.manglik_match?.balanced ? "YES" : "NO"}</p>` +
    `<p>${esc(d.summary?.[LANG] || d.summary?.en || "")}</p>` +
    (kRows ? `<div class="table-wrap" style="margin-top:8px;"><table><thead><tr><th>Koota</th><th>Points</th></tr></thead><tbody>${kRows}</tbody></table></div>` : "");
}

async function runMuhurtaDecision() {
  const out = document.getElementById("muh-result");
  out.innerHTML = `<p class="muted">${I18N[LANG].computing}</p>`;
  const p = payload();
  p.target_date = document.getElementById("muh-date")?.value || "2026-12-15";
  p.activity = document.getElementById("muh-act")?.value || "general";
  const res = await fetch("/v1/kundali/muhurta-decision", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(p) });
  if (!res.ok) { out.innerHTML = `<div class="error-box">${esc(await res.text())}</div>`; return; }
  const d = await res.json();
  const wins = (d.top_windows || []).map(w => `<li>${esc(w.name)} (${esc(w.nature)}): ${fmtDigits(w.start_utc.slice(11, 16))}–${fmtDigits(w.end_utc.slice(11, 16))} UTC</li>`).join("");
  out.innerHTML = `<p><b>${esc(d.verdict)} (${fmtDigits(d.score)}/100)</b></p><p>${esc(d.summary?.[LANG] || d.summary?.en || "")}</p>${wins ? `<ul>${wins}</ul>` : ""}`;
}

async function loadMuhurtaEvents() {
  const sel = document.getElementById("muh-ev-select");
  if (!sel || sel.options.length > 0) return;
  const res = await fetch("/v1/muhurta/events");
  if (!res.ok) return;
  const d = await res.json();
  sel.innerHTML = (d.events || []).map(e => `<option value="${esc(e.MCODE)}">[${esc(e.Category)}] ${esc(e.MNAME)}</option>`).join("");
}

async function scoreMuhurtaEvent() {
  const out = document.getElementById("muh-ev-result");
  const mcode = document.getElementById("muh-ev-select")?.value || "NAAMKARAN";
  const elems = (document.getElementById("muh-ev-elems")?.value || "").split(",").map(s => s.trim()).filter(Boolean);
  const res = await fetch("/v1/muhurta/score", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ mcode, active_elements: elems }) });
  if (!res.ok) { out.innerHTML = `<div class="error-box">${esc(await res.text())}</div>`; return; }
  const d = await res.json();
  out.innerHTML = `<p><b>${esc(d.name)} (${esc(d.category)})</b>: ${fmtDigits(d.net_score)}/${fmtDigits(d.max_score)} · ${d.auspicious ? "AUSPICIOUS" : "CAUTION"}</p>`;
}

async function runSadeSatiWindows() {
  const out = document.getElementById("sadesati-result");
  out.innerHTML = `<p class="muted">${I18N[LANG].computing}</p>`;
  const res = await fetch("/v1/kundali/sadesati-windows?years=30", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload()) });
  if (!res.ok) { out.innerHTML = `<div class="error-box">${esc(await res.text())}</div>`; return; }
  const d = await res.json();
  const rows = (d.windows || []).map(w => `<tr><td><b>${esc(w.phase)}</b></td><td>${esc(RASHI_NAMES[LANG][w.saturn_sign] || w.saturn_sign)}</td><td>${fmtDigits(w.entry_utc.slice(0, 10))}</td><td>${fmtDigits(w.exit_utc.slice(0, 10))}</td></tr>`).join("");
  out.innerHTML = rows ? `<div class="table-wrap"><table><thead><tr><th>Phase</th><th>Saturn Sign</th><th>Entry</th><th>Exit</th></tr></thead><tbody>${rows}</tbody></table></div>` : `<p class="muted">No Sade Sati / Dhaiyya windows in next 30 years.</p>`;
}

async function runVarshaphalCard() {
  const out = document.getElementById("vp-result");
  out.innerHTML = `<p class="muted">${I18N[LANG].computing}</p>`;
  const p = payload();
  const yr = parseInt(document.getElementById("vp-year")?.value || "2026", 10);
  const res = await fetch(`/v1/varshaphal/evaluate?target_year=${yr}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(p) });
  if (!res.ok) { out.innerHTML = `<div class="error-box">${esc(await res.text())}</div>`; return; }
  const d = await res.json();
  const pbRows = Object.entries(d.panchavargiya_bala || {}).map(([g, v]) =>
    `<tr><td><b>${esc(PLANET_NAMES[LANG][g] || g)}</b></td><td>${fmtDigits(v.kshetra)}</td><td>${fmtDigits(v.uchcha)}</td><td>${fmtDigits(v.hadda)}</td><td>${fmtDigits(v.drekkana)}</td><td>${fmtDigits(v.navamsha)}</td><td><b>${fmtDigits(v.rupas)}</b></td></tr>`
  ).join("");
  const muddaRows = (d.mudda_dasha || []).map(m =>
    `<tr><td><b>${esc(PLANET_NAMES[LANG][m.lord] || m.lord)}</b></td><td>${fmtDigits(m.days)}d</td><td>${fmtDigits(String(m.start_utc).slice(0, 10))}</td><td>${fmtDigits(String(m.end_utc).slice(0, 10))}</td></tr>`
  ).join("");
  const sahams = (d.sahams || []).map(s => `<span class="badge">${esc(s.name)} (${esc(s.meaning)}): ${esc(RASHI_NAMES[LANG][s.sign] || s.sign)}</span>`).join(" ");
  out.innerHTML =
    `<p><b>Varshesha:</b> ${esc(PLANET_NAMES[LANG][d.varshesh] || d.varshesh)} · <b>Muntha:</b> H${fmtDigits(d.muntha_house)} · <b>Tier:</b> ${esc(d.tier)}</p>` +
    `<p>${esc(d.summary?.[LANG] || d.summary?.en || "")}</p>` +
    (pbRows ? `<h4 style="margin-top:10px;">Panchavargiya Bala (Rupas)</h4><div class="table-wrap"><table><thead><tr><th>Graha</th><th>Kshetra</th><th>Uchcha</th><th>Hadda</th><th>Drek</th><th>Nav</th><th>Rupas</th></tr></thead><tbody>${pbRows}</tbody></table></div>` : "") +
    (muddaRows ? `<h4 style="margin-top:10px;">Mudda Dasha</h4><div class="table-wrap"><table><thead><tr><th>Lord</th><th>Days</th><th>Start</th><th>End</th></tr></thead><tbody>${muddaRows}</tbody></table></div>` : "") +
    `<h4 style="margin-top:10px;">All 36 Tajika Sahams</h4><div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:6px;">${sahams}</div>`;
}

async function runCrossSystem() {
  const out = document.getElementById("cs-result");
  out.innerHTML = `<p class="muted">${I18N[LANG].computing}</p>`;
  const dom = document.getElementById("cs-domain")?.value || "career";
  const res = await fetch(`/v1/kundali/cross-system?domain=${encodeURIComponent(dom)}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload()) });
  if (!res.ok) { out.innerHTML = `<div class="error-box">${esc(await res.text())}</div>`; return; }
  const d = await res.json();
  const rows = (d.methods || []).map(m => `<tr><td><b>${esc(m.method)}</b></td><td><span class="badge">${esc(m.stance)}</span></td><td>${esc(m.detail)}</td></tr>`).join("");
  const t = d.evidence_explorer?.tree || {};
  const treeCards = `
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:8px;margin-top:10px;">
      <div class="rule-card" style="margin:0;"><b>1. Natal Promise</b><div>Promise: ${fmtDigits(t.natal_promise?.score_pct || 0)}% · Capacity: ${fmtDigits(t.natal_promise?.delivery_capacity_pct || 0)}%</div><div class="muted">Houses: ${(t.natal_promise?.houses || []).join(", ")}</div></div>
      <div class="rule-card" style="margin:0;"><b>2. Dasha Activation</b><div>Score: ${fmtDigits(t.activation?.score_pct || 0)}%</div><div class="muted">MD ${esc(t.activation?.md)} / AD ${esc(t.activation?.ad)} / PD ${esc(t.activation?.pd)}</div></div>
      <div class="rule-card" style="margin:0;"><b>3. Cross-System</b><div>Karakas: ${esc((t.cross_system_corroboration?.jaimini_karakas || []).join(", "))}</div></div>
      <div class="rule-card" style="margin:0;"><b>4. Contradictions</b><div>Affliction: ${fmtDigits(t.contradictions_and_affliction?.affliction_load_pct || 0)}%</div></div>
    </div>`;
  out.innerHTML =
    `<div class="table-wrap"><table><thead><tr><th>System</th><th>Stance</th><th>Evidence</th></tr></thead><tbody>${rows}</tbody></table></div>` +
    `<p class="muted" style="margin-top:6px;"><b>Agreements:</b> ${esc((d.agreements || []).join(", ") || "None")} · <b>Disagreements:</b> ${esc((d.disagreements || []).join(", ") || "None")}</p>` +
    treeCards;
}

async function createCrmClient() {
  const name = document.getElementById("crm-name")?.value.trim();
  if (!name) return;
  const contact = document.getElementById("crm-phone")?.value.trim() || "";
  await fetch("/v1/clients", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ name, contact: { phone: contact } }) });
  document.getElementById("crm-name").value = "";
  loadCrmClients();
}

async function loadCrmClients() {
  const out = document.getElementById("crm-clients-list");
  if (!out) return;
  const res = await fetch("/v1/clients");
  if (!res.ok) { out.innerHTML = `<p class="muted">Sign in / use Astrologer header to view clients.</p>`; return; }
  const rows = await res.json();
  out.innerHTML = rows.length ? `<ul>${rows.map(c => `<li><b>${esc(c.name)}</b> (<code>${esc(c.id)}</code>)</li>`).join("")}</ul>` : `<p class="muted">No clients yet.</p>`;
}

async function submitSmeAnnotation() {
  const cid = document.getElementById("sme-case-id")?.value.trim();
  const rating = parseInt(document.getElementById("sme-rating")?.value || "4", 10);
  const notes = document.getElementById("sme-notes")?.value.trim() || "";
  if (!cid) return;
  const res = await fetch("/v1/research/annotate", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ case_id: cid, rating, notes }) });
  if (res.ok) loadResearchDashboard();
}

async function exportKundaliCsv() {
  const res = await fetch("/v1/kundali/export?fmt=csv", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload()) });
  if (!res.ok) return;
  const blob = await res.blob();
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "kundali-planets.csv";
  a.click();
}

async function runTraditionalChakras() {
  const out = document.getElementById("chakras-result");
  const res = await fetch("/v1/kundali/chakras", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload()) });
  if (!res.ok) { out.innerHTML = `<div class="error-box">${esc(await res.text())}</div>`; return; }
  const d = await res.json();
  out.innerHTML =
    `<p><b>Kota Swami:</b> ${esc(d.kota_chakra?.kota_swami)} · <b>Pancha Pakshi:</b> ${esc(d.pancha_pakshi?.birth_bird)} · <b>Ghata Rashi:</b> ${fmtDigits(d.ghata_chakra?.ghata_rashi)} · <b>Tithi Pravesh:</b> ${fmtDigits(String(d.tithi_pravesh?.tithi_pravesh_utc || "").slice(0, 10))}</p>` +
    `<p class="muted">Ashta-Karakas: ${(d.ashta_karakas || []).map(k => `${k.karaka}:${k.planet}`).join(", ")} · Lal Kitab Sleeping Houses: ${(d.lal_kitab?.sleeping_houses || []).join(", ")}</p>`;
}

async function runKpHorary() {
  const out = document.getElementById("chakras-result");
  const num = parseInt(document.getElementById("kp-num")?.value || "108", 10);
  const res = await fetch(`/v1/kp/horary?horary_number=${num}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload()) });
  if (!res.ok) { out.innerHTML = `<div class="error-box">${esc(await res.text())}</div>`; return; }
  const d = await res.json();
  out.innerHTML = `<p><b>KP Horary #${fmtDigits(num)}:</b> ${fmtDigits(d.horary?.start_deg)}°–${fmtDigits(d.horary?.end_deg)}° · SL=${esc(d.horary?.sign_lord)} / NL=${esc(d.horary?.star_lord)} / Sub=${esc(d.horary?.sub_lord)}</p>` +
    `<p class="muted">Ruling Planets: ${(d.ruling_planets?.ruling_planets || []).join(", ")}</p>`;
}

async function runNumVastu() {
  const out = document.getElementById("num-vastu-result");
  const p = payload();
  const name = document.getElementById("name")?.value || "Sample";
  const facing = document.getElementById("vastu-facing")?.value || "North";
  const r1 = await fetch("/v1/complementary/numerology", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ name, birth_date: p.local.slice(0, 10) }) });
  const r2 = await fetch("/v1/complementary/vastu", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ birth_year: parseInt(p.local.slice(0, 4), 10), facing }) });
  if (!r1.ok || !r2.ok) return;
  const n = await r1.json(), v = await r2.json();
  out.innerHTML = `<p><b>Driver:</b> ${fmtDigits(n.driver_number)} · <b>Conductor:</b> ${fmtDigits(n.conductor_number)} · <b>Chaldean Root:</b> ${fmtDigits(n.chaldean_name_root)} · <b>Personal Year:</b> ${fmtDigits(n.personal_year)} · <b>Missing Lo Shu:</b> ${(n.missing_numbers || []).join(", ") || "None"}</p>` +
    `<p><b>Kua #${fmtDigits(v.kua_number)} (${esc(v.group)}):</b> Favorable Directions = ${(v.favorable_directions || []).join(", ")} · Facing ${esc(v.facing)}: ${v.facing_compatible ? "COMPATIBLE" : "AVOID"}</p>`;
}

async function importResearchChart() {
  const out = document.getElementById("res-result");
  const dom = document.getElementById("res-ev-dom")?.value || "career";
  const res = await fetch("/v1/research/charts", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ birth: payload(), source: "ui_workbench", events: [{ domain: dom, date: "2020-01-01" }] }) });
  if (!res.ok) { out.innerHTML = `<div class="error-box">${esc(await res.text())}</div>`; return; }
  const d = await res.json();
  out.innerHTML = `<p>Imported <b>${esc(d.case_id)}</b> (Asc Rashi ${fmtDigits(d.asc_sign)}, Events=${fmtDigits(d.events_count)}).</p>`;
}

async function searchResearchCharts() {
  const out = document.getElementById("res-result");
  const pih = document.getElementById("res-q-pih")?.value.trim() || "";
  const qs = pih ? `?planet_in_house=${encodeURIComponent(pih)}` : "";
  const res = await fetch(`/v1/research/search${qs}`);
  if (!res.ok) { out.innerHTML = `<div class="error-box">${esc(await res.text())}</div>`; return; }
  const d = await res.json();
  out.innerHTML = `<p>Found <b>${fmtDigits(d.count)}</b> matching charts.</p>` +
    `<ul>${(d.charts || []).slice(0, 10).map(c => `<li><b>${esc(c.case_id)}</b> (${esc(c.source)}): Asc ${fmtDigits(c.asc_sign)} · Yogas: ${esc((c.yogas || []).slice(0, 3).join(", "))}</li>`).join("")}</ul>`;
}

async function runResearchExperiment() {
  const out = document.getElementById("res-result");
  const pih = document.getElementById("res-q-pih")?.value.trim() || "JU:10";
  const dom = document.getElementById("res-ev-dom")?.value.trim() || "career";
  const res = await fetch("/v1/research/experiment", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ condition_type: "planet_in_house", condition_value: pih, target_event_domain: dom }) });
  if (!res.ok) { out.innerHTML = `<div class="error-box">${esc(await res.text())}</div>`; return; }
  const d = await res.json();
  out.innerHTML = `<p><b>Hypothesis ${esc(d.condition_value)} → ${esc(d.target_event_domain)}</b> (${fmtDigits(d.total_charts)} charts): TP=${fmtDigits(d.tp)}, FP=${fmtDigits(d.fp)}, FN=${fmtDigits(d.fn)} · Precision=${fmtDigits(d.precision)}, Recall=${fmtDigits(d.recall)}</p>`;
}

async function loadResearchDashboard() {
  const out = document.getElementById("res-result");
  const res = await fetch("/v1/research/dashboard");
  if (!res.ok) return;
  const d = await res.json();
  out.innerHTML = `<p><b>Research Lab Summary:</b> Charts=${fmtDigits(d.total_charts)} · SME Annotations=${fmtDigits(d.sme_annotations)} · AI Corrections=${fmtDigits(d.ai_corrections)}</p>`;
}

async function scheduleAppt() {
  const title = document.getElementById("appt-title")?.value || "Consultation";
  const dt = document.getElementById("appt-dt")?.value || "2026-12-15T11:00";
  await fetch("/v1/workspace/appointments", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ title, scheduled_at: dt }) });
  loadAppts();
}

async function loadAppts() {
  const out = document.getElementById("appt-result");
  const res = await fetch("/v1/workspace/appointments");
  if (!res.ok) return;
  const rows = await res.json();
  out.innerHTML = rows.length ? `<ul>${rows.map(a => `<li><b>${esc(a.scheduled_at)}</b> — ${esc(a.title)} (${esc(a.status)})</li>`).join("")}</ul>` : `<p class="muted">No scheduled appointments.</p>`;
}

async function runWhatIfAsk() {
  const out = document.getElementById("ask-result");
  const q = document.getElementById("ask-input")?.value.trim() || "How is my career?";
  const dm = parseInt(document.getElementById("ask-interval")?.value || "15", 10) || 15;
  const al = document.getElementById("ask-lang")?.value || LANG;
  out.innerHTML = `<p class="muted">${I18N[LANG].computing}</p>`;
  const res = await fetch(`/v1/kundali/ask-what-if?delta_minutes=${dm}&mode=scholar&lang=${encodeURIComponent(al)}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ...payload(), question: q }) });
  if (!res.ok) { out.innerHTML = `<div class="error-box">${esc(await res.text())}</div>`; return; }
  const d = await res.json();
  out.innerHTML = `<div class="card"><p><b>${esc(d.base?.headline || "")}</b></p><p class="muted">What-If (+${fmtDigits(dm)}m): Lagna Changed=${d.shifted?.lagna_changed ? "YES" : "NO"} · Citations=${fmtDigits((d.classical_citations || []).length)}</p></div>`;
}

async function saveAiCorrection() {
  const q = document.getElementById("ask-input")?.value.trim() || "";
  const note = prompt("Enter astrologer correction / review note:");
  if (!note) return;
  await fetch("/v1/research/corrections", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ question: q, original_summary: window.ASK_DATA?.summary?.en || "", corrected_text: note }) });
  alert("Correction saved to Research Lab.");
}

function renderAskResult(d) {
  const out = document.getElementById("ask-result");
  if (!out || !d) return;
  const sup = (d.natal_indications?.supporting || []).map(x => `<li>${esc(typeof x.text === "object" ? (x.text?.[LANG] || x.text?.en) : x.text)}</li>`).join("") || "<li>-</li>";
  const qual = (d.natal_indications?.qualifying || []).map(x => `<li>${esc(typeof x.text === "object" ? (x.text?.[LANG] || x.text?.en) : x.text)}</li>`).join("") || "<li>-</li>";
  out.innerHTML = `
    <div class="card">
      <p><b>${esc(d.domain)}</b> · ${esc(d.current_period?.md || "-")} / ${esc(d.current_period?.ad || "-")}</p>
      <p>${esc(d.summary?.[LANG] || d.summary?.en || "")}</p>
      <div class="row"><div><h4>Supporting</h4><ul>${sup}</ul></div><div><h4>Qualifying</h4><ul>${qual}</ul></div></div>
    </div>`;
}

async function askQuestion(preset) {
  const inp = document.getElementById("ask-input");
  if (preset && inp) inp.value = preset;
  const q = inp ? inp.value.trim() : "";
  const out = document.getElementById("ask-result");
  if (!q || q.length < 2) { out.innerHTML = `<p class="muted">Enter at least 2 characters.</p>`; return; }
  out.innerHTML = `<p class="muted">${I18N[LANG].computing}</p>`;
  const p = payload();
  p.question = q;
  p.birth_time_interval_minutes = parseInt(document.getElementById("ask-interval")?.value || "15", 10);
  const res = await fetch("/v1/kundali/ask", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(p) });
  if (!res.ok) { out.innerHTML = `<div class="error-box">${esc(await res.text())}</div>`; return; }
  window.ASK_DATA = await res.json();
  renderAskResult(window.ASK_DATA);
}

async function loadAnalysis() {
  const res = await fetch("/v1/kundali/analysis", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload()) });
  if (res.ok) { ANALYSIS = await res.json(); renderAll(); }
}
async function loadMaster() {
  const res = await fetch("/v1/kundali/master", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload()) });
  if (res.ok) { MASTER = await res.json(); renderAll(); }
}
async function loadForecast() {
  document.getElementById("sub-dasha-forecast").innerHTML = `<p class="muted">${I18N[LANG].computing}</p>`;
  const res = await fetch("/v1/forecast", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload()) });
  FORECAST = res.ok ? await res.json() : null;
  renderAll();
}
async function loadUncertainty() {
  document.getElementById("tab-uncertainty").innerHTML = `<p class="muted">${I18N[LANG].computing}</p>`;
  const res = await fetch("/v1/kundali/uncertainty?mode=APPROX&window_minutes=30", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload()) });
  UNCERTAINTY = res.ok ? await res.json() : null;
  renderAll();
}

async function computeAll() {
  const err = validateForm();
  const errBox = document.getElementById("error-box");
  const st = document.getElementById("status");
  if (err) { errBox.textContent = err; errBox.style.display = "block"; updateCalcPill("err", "Validation error"); return; }
  errBox.style.display = "none";
  document.getElementById("dirty-banner").style.display = "none";
  IS_DIRTY = false;
  st.textContent = I18N[LANG].computing;
  updateCalcPill("warn", I18N[LANG].computing);
  FORECAST = null; UNCERTAINTY = null; ANALYSIS = null; MASTER = null; window.ASK_DATA = null;
  const body = JSON.stringify(payload());
  const hdr = { "Content-Type": "application/json" };
  try {
    const [kRes, kbRes, pRes, aRes] = await Promise.all([
      fetch("/v1/kundali", { method: "POST", headers: hdr, body }),
      fetch("/v1/kundali/interpret", { method: "POST", headers: hdr, body }),
      fetch("/v1/kundali/predict", { method: "POST", headers: hdr, body }),
      fetch("/v1/kundali/analysis", { method: "POST", headers: hdr, body })
    ]);
    if (!kRes.ok) {
      errBox.textContent = await kRes.text();
      errBox.style.display = "block";
      st.textContent = "";
      updateCalcPill("err", "Calculation failed");
      return;
    }
    DATA = await kRes.json();
    KB = kbRes.ok ? await kbRes.json() : null;
    PRED = pRes.ok ? await pRes.json() : null;
    ANALYSIS = aRes.ok ? await aRes.json() : null;
    SVGS = {}; SELECTED_MD = 0; SELECTED_AD = 0;
    await Promise.all(["D1", "CHANDRA", "D9", "CHALIT"].flatMap(ch => ["en", "hi"].map(l => ensureSvg(ch, l, DEV_DIGITS))));
    const cfg = DATA.manifest.config;
    st.textContent = I18N[LANG].ready;
    updateCalcPill("ok", `${I18N[LANG].ready} · ${cfg.ayanamsa} · ${cfg.bhava_system} · DE440s`);
    renderAll();
  } catch (e) {
    st.textContent = "";
    errBox.textContent = String(e);
    errBox.style.display = "block";
    updateCalcPill("err", "Error");
  }
}

/* PDF MODAL */
function openPdfModal() {
  document.getElementById("modal-pdf-lang").value = LANG;
  document.getElementById("modal-pdf-dz").value = document.getElementById("display-zone").value;
  document.getElementById("pdf-modal").classList.add("open");
}
function closePdfModal() {
  document.getElementById("pdf-modal").classList.remove("open");
}
async function confirmDownloadPdf() {
  const l = document.getElementById("modal-pdf-lang").value;
  const sel = document.getElementById("modal-pdf-dz").value;
  const dz = sel === "LOCAL" ? (document.getElementById("zone").value || "Asia/Kolkata") : sel;
  const ext = document.getElementById("modal-pdf-ext").checked;
  closePdfModal();
  const cStyle = document.getElementById("chart-style")?.value || "NORTH";
  const res = await fetch(`/v1/kundali/report.pdf?lang=${l}&devanagari_digits=${DEV_DIGITS}&display_zone=${encodeURIComponent(dz)}&extended=${ext}&chart_style=${encodeURIComponent(cStyle)}`, {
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

async function saveQuickKundali() {
  const b = payload();
  const name = b.name || "Personal Kundali";
  const res = await fetch("/v1/library/kundalis", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, mobile: "", birth: b, calc_config: { ayanamsa: b.ayanamsa, bhava_system: b.bhava_system }, tags: ["Personal"] })
  });
  if (res.ok) {
    document.getElementById("status").textContent = LANG === "hi" ? "कुंडली सहेजी गई।" : "Kundali saved.";
    refreshQuickSaved();
  }
}

async function refreshQuickSaved() {
  const res = await fetch("/v1/library/kundalis");
  if (!res.ok) return;
  LIB_KUNDALIS = await res.json();
  const sel = document.getElementById("quick-saved-select");
  if (sel) {
    sel.innerHTML = `<option value="">-- Current / New Entry --</option>` +
      LIB_KUNDALIS.map(k => `<option value="${esc(k.id)}">${esc(k.name)} (${esc(k.dob)})</option>`).join("");
  }
}

async function loadQuickSaved(kid) {
  if (!kid) return;
  await loadKundaliIntoForm(kid);
}

/* LIBRARY & REPORTS */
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
let LIB_SUB = "kundalis", LIB_PRESETS = [], LIB_KUNDALIS = [], LIB_REPORTS = [];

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
    <div class="subtabs">
      <button type="button" class="tab active" onclick="showLibSub('kundalis')">${LANG === "hi" ? "सहेजी गई कुंडलियाँ" : "Saved Kundalis"}</button>
      <button type="button" class="tab" onclick="showLibSub('reports')">${LANG === "hi" ? "बनाई गई रिपोर्ट" : "Generated Reports"}</button>
      <button type="button" class="tab" onclick="showLibSub('settings')">${LANG === "hi" ? "टेम्पलेट व PDF सेटिंग्स" : "Templates & Settings"}</button>
    </div>
    <div id="lib-sub-kundalis">
      <div class="card" style="margin-bottom:10px; display:flex; gap:8px; flex-wrap:wrap; align-items:center;">
        <input id="lib-save-name" type="text" placeholder="Profile Name" style="flex:1; min-width:160px;" />
        <input id="lib-save-mobile" type="text" placeholder="Mobile (optional)" style="width:140px;" />
        <select id="lib-save-tag" style="width:auto;"><option value="Personal">Personal</option><option value="Family">Family</option><option value="Client">Client</option><option value="Research">Research</option></select>
        <button type="button" style="width:auto; margin:0;" onclick="saveCurrentKundali()">Save Current</button>
      </div>
      <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center; margin-bottom:10px;">
        <input id="lib-search-q" type="text" placeholder="Search name, mobile, DOB..." oninput="loadLibrary()" style="flex:1;" />
        <select id="lib-filter-tag" onchange="loadLibrary()" style="width:auto;"><option value="">All Tags</option><option value="Personal">Personal</option><option value="Family">Family</option><option value="Client">Client</option></select>
        <label style="font-size:12px;"><input id="lib-show-arch" type="checkbox" onchange="loadLibrary()" /> Archived</label>
      </div>
      <div id="lib-kundali-list"></div>
      <div class="card" style="margin-top:10px;">
        <b>Compare Two Saved Kundalis</b>
        <div style="display:flex; gap:8px; flex-wrap:wrap; margin-top:6px;">
          <select id="cmp-a" style="width:auto;"></select><select id="cmp-b" style="width:auto;"></select>
          <button type="button" class="secondary" style="width:auto;" onclick="compareKundalis()">Compare</button>
        </div>
        <div id="cmp-result" style="margin-top:8px;"></div>
      </div>
    </div>
    <div id="lib-sub-reports" style="display:none;"><div id="lib-report-list"></div><div id="lib-report-detail" style="margin-top:10px;"></div></div>
    <div id="lib-sub-settings" style="display:none;">
      <div class="card" style="margin-bottom:10px;">
        <b>PDF Presets</b>
        <div style="display:flex; gap:8px; flex-wrap:wrap; margin-top:6px;">
          <select id="lib-preset-sel" style="width:auto;" onchange="applyPreset(this.value)"></select>
          <input id="lib-preset-name" type="text" style="width:auto;" placeholder="New preset name" />
          <button type="button" class="secondary" style="width:auto;" onclick="saveCustomPreset()">Save Preset</button>
        </div>
      </div>
      <div class="card" style="margin-bottom:10px;">
        <b>Report Identity & Attribution</b>
        <div class="row" style="margin-top:6px;">
          <input id="cfg-title" type="text" value="Comprehensive Vedic Birth Horoscope" placeholder="Report Title" />
          <select id="cfg-type"><option>Complete Birth Horoscope</option><option>Quick Kundali</option><option>Professional Astrologer Report</option></select>
          <input id="cfg-prep" type="text" value="Astrologer" placeholder="Prepared By" />
          <input id="cfg-rev" type="text" value="" placeholder="Reviewed By" />
          <input id="cfg-org" type="text" value="ParasharChakshu Practice" placeholder="Organization" />
          <input id="cfg-wm" type="text" value="" placeholder="Watermark" />
        </div>
        <label class="chk-row"><input id="cfg-print" type="checkbox" /> Print-friendly (Reduced ink)</label>
      </div>
      <div class="card">
        <b>Select Report Sections</b>
        <div style="display:grid; grid-template-columns:repeat(auto-fill, minmax(220px, 1fr)); gap:6px; margin-top:8px;">${secBoxes}</div>
      </div>
    </div>`;
}

function getSelectedConfig() {
  const secs = Array.from(document.querySelectorAll(".lib-sec-cb:checked")).map(c => c.value);
  return { report_type: document.getElementById("cfg-type")?.value || "Complete Birth Horoscope", language: LANG, sections: secs, print_friendly: !!document.getElementById("cfg-print")?.checked, watermark: document.getElementById("cfg-wm")?.value || "" };
}

async function loadLibrary() {
  initLibraryShell();
  showLibSub(LIB_SUB);
  const q = encodeURIComponent(document.getElementById("lib-search-q")?.value || "");
  const tag = encodeURIComponent(document.getElementById("lib-filter-tag")?.value || "");
  const arch = !!document.getElementById("lib-show-arch")?.checked;
  const [kRes, rRes, pRes] = await Promise.all([fetch(`/v1/library/kundalis?q=${q}&tag=${tag}&include_archived=${arch}`), fetch("/v1/library/reports"), fetch("/v1/library/presets")]);
  LIB_KUNDALIS = kRes.ok ? await kRes.json() : [];
  LIB_REPORTS = rRes.ok ? await rRes.json() : [];
  LIB_PRESETS = pRes.ok ? await pRes.json() : [];
  const pSel = document.getElementById("lib-preset-sel");
  if (pSel) pSel.innerHTML = LIB_PRESETS.map(p => `<option value="${esc(p.id)}">${esc(p.name)}</option>`).join("");
  const opts = LIB_KUNDALIS.map(k => `<option value="${esc(k.id)}">${esc(k.name)} (${esc(k.dob)})</option>`).join("");
  if (document.getElementById("cmp-a")) document.getElementById("cmp-a").innerHTML = opts;
  if (document.getElementById("cmp-b")) document.getElementById("cmp-b").innerHTML = opts;
  const kBox = document.getElementById("lib-kundali-list");
  if (kBox) {
    kBox.innerHTML = LIB_KUNDALIS.length ? LIB_KUNDALIS.map(k => `
      <div class="card" style="margin-bottom:8px; display:flex; justify-content:space-between; flex-wrap:wrap; gap:8px; align-items:center;">
        <div><b>${k.favourite ? "★ " : ""}${esc(k.name)}</b> <span class="muted">${esc(k.dob)}</span></div>
        <div style="display:flex; gap:6px; flex-wrap:wrap;">
          <button type="button" class="secondary" style="width:auto;" onclick="loadKundaliIntoForm('${esc(k.id)}')">Open</button>
          <button type="button" style="width:auto; margin:0;" onclick="generateReportFor('${esc(k.id)}')">Generate Report</button>
          <button type="button" class="secondary" style="width:auto;" onclick="delKundali('${esc(k.id)}')">Delete</button>
        </div>
      </div>`).join("") : `<p class="muted">No saved Kundalis yet.</p>`;
  }
  const rBox = document.getElementById("lib-report-list");
  if (rBox) {
    rBox.innerHTML = LIB_REPORTS.length ? LIB_REPORTS.map(r => `
      <div class="card" style="margin-bottom:8px; display:flex; justify-content:space-between; flex-wrap:wrap; gap:8px; align-items:center;">
        <div><b>${esc(r.title)}</b> <span class="badge">v${esc(r.current_version)}</span></div>
        <div style="display:flex; gap:6px;">
          <a class="btn-sec" style="padding:5px 9px; text-decoration:none; border-radius:8px;" href="/v1/library/reports/${esc(r.id)}/pdf" target="_blank">Download PDF</a>
          <button type="button" class="secondary" style="width:auto;" onclick="verifyReport('${esc(r.id)}')">Verify</button>
        </div>
      </div>`).join("") : `<p class="muted">No generated reports yet.</p>`;
  }
}

async function saveCurrentKundali() {
  const b = payload();
  const name = document.getElementById("lib-save-name")?.value?.trim() || b.name || "Personal Kundali";
  await fetch("/v1/library/kundalis", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ name, mobile: document.getElementById("lib-save-mobile")?.value || "", birth: b, calc_config: { ayanamsa: b.ayanamsa, bhava_system: b.bhava_system }, tags: [document.getElementById("lib-save-tag")?.value || "Personal"] }) });
  await loadLibrary();
  await refreshQuickSaved();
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
  updateCoordHint();
  showModule("kundali", document.getElementById("m-kundali"));
  await computeAll();
}
async function delKundali(kid) {
  if (!confirm("Delete this Kundali profile?")) return;
  await fetch(`/v1/library/kundalis/${kid}`, { method: "DELETE" });
  await loadLibrary();
  await refreshQuickSaved();
}
async function compareKundalis() {
  const a = document.getElementById("cmp-a")?.value, b = document.getElementById("cmp-b")?.value;
  if (!a || !b) return;
  const res = await fetch("/v1/library/kundalis/compare", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ kundali_id_a: a, kundali_id_b: b }) });
  const d = await res.json();
  document.getElementById("cmp-result").innerHTML = `<p><b>${esc(d.profile_a?.name)} vs ${esc(d.profile_b?.name)}</b>: ${esc(d.synastry?.summary?.[LANG] || d.synastry?.summary?.en || "")}</p>`;
}
async function generateReportFor(kid) {
  const cfg = getSelectedConfig();
  await fetch("/v1/library/reports", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ kundali_id: kid, title: document.getElementById("cfg-title")?.value || "Comprehensive Vedic Birth Horoscope", report_type: cfg.report_type, language: LANG, created_by: { name: document.getElementById("cfg-prep")?.value || "Astrologer" }, reviewed_by: { name: document.getElementById("cfg-rev")?.value || null }, organization: { name: document.getElementById("cfg-org")?.value || "ParasharChakshu Practice" }, config: cfg }) });
  showLibSub("reports");
  await loadLibrary();
}
async function verifyReport(rid) {
  const res = await fetch(`/v1/reports/verify/${rid}`);
  const d = await res.json();
  document.getElementById("lib-report-detail").innerHTML = `<div class="card"><b>Verified:</b> ${esc(d.report_id)} v${esc(d.version)} · Hash: <code>${esc(d.data_hash)}</code></div>`;
}
function applyPreset(pid) {
  const p = LIB_PRESETS.find(x => x.id === pid);
  if (!p) return;
  const secs = new Set(p.config?.sections || []);
  document.querySelectorAll(".lib-sec-cb").forEach(cb => { cb.checked = secs.has(cb.value); });
}
async function saveCustomPreset() {
  const name = document.getElementById("lib-preset-name")?.value?.trim();
  if (!name) return;
  await fetch("/v1/library/presets", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ name, config: getSelectedConfig() }) });
  await loadLibrary();
}

document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") {
    closePdfModal();
    document.getElementById("place-list").style.display = "none";
  }
});

applyLabels();
updateCoordHint();
refreshQuickSaved();
computeAll();
</script>
</body>
</html>
"""
