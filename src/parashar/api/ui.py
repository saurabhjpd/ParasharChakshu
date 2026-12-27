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
      --workspace: #F7F6F2;
      --surface-subtle: #F3F2EE;
      --ink: #172033;
      --muted: #526075; /* >= 5.5:1 on --workspace */
      --border: #E2E5EC;
      --border-strong: #CBD5E1;
      --primary: #1E3A5F;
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
      --focus: #1D4ED8;
      --radius-sm: 6px;
      --radius-md: 8px;
      --radius-lg: 10px;
      --space-1: 8px;
      --space-2: 14px;
      --space-3: 20px;
    }

    [data-theme="dark"] {
      --surface: #182234;
      --workspace: #0F172A;
      --surface-subtle: #1E293B;
      --ink: #F1F5F9;
      --muted: #94A3B8;
      --border: #2D3B52;
      --border-strong: #475569;
      --primary: #60A5FA;
      --accent: #D4A24C;
      --accent-hover: #E0B566;
      --accent-soft: rgba(212, 162, 76, 0.14);
      --accent-border: rgba(212, 162, 76, 0.45);
      --ok: #4ADE80;
      --ok-bg: rgba(21, 128, 61, 0.25);
      --warn: #FBBF24;
      --warn-bg: rgba(180, 83, 9, 0.25);
      --err: #F87171;
      --err-bg: rgba(185, 28, 28, 0.25);
      --focus: #60A5FA;
    }

    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after { transition: none !important; animation: none !important; }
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
      padding: 8px 16px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      flex-wrap: wrap;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 10px;
      min-width: 0;
    }
    .ctx-pill {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 3px 9px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: var(--surface-subtle);
      color: var(--ink);
      font-size: 11px;
      font-weight: 500;
      max-width: 240px;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    .form-sec-hdr {
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--primary);
      border-bottom: 1px solid var(--border);
      padding-bottom: 4px;
      margin: 14px 0 6px;
    }
    .form-sec-hdr:first-of-type { margin-top: 8px; }
    .badge.info { background: var(--surface-subtle); color: var(--muted); border: 1px solid var(--border); }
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
      font-size: 12px;
      font-weight: 500;
      padding: 5px 9px;
      border-radius: 5px;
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
      .canvas-stage { padding: 4px; }
      .svg-box { padding: 2px; max-width: 100%; }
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
    button:focus-visible, input:focus-visible, select:focus-visible, textarea:focus-visible,
    a:focus-visible, summary:focus-visible, [tabindex]:focus-visible {
      outline: 3px solid var(--focus);
      outline-offset: 2px;
      box-shadow: 0 0 0 5px #FFFFFF;
    }
    .skip-link {
      position: absolute;
      left: 8px;
      top: -60px;
      z-index: 100;
      padding: 10px 16px;
      min-height: 44px;
      background: var(--ink);
      color: #FFFFFF;
      border-radius: var(--radius-sm);
      font-weight: 600;
      text-decoration: none;
    }
    .skip-link:focus { top: 8px; }
    .sr-only {
      position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px;
      overflow: hidden; clip: rect(0, 0, 0, 0); white-space: nowrap; border: 0;
    }
    [aria-invalid="true"] { border-color: var(--err) !important; box-shadow: 0 0 0 1px var(--err); }
    /* WCAG 2.5.8 target size: >= 24x24 for all controls, 44px for primary actions */
    button, select, .tab, .icon-btn, .pill-btn, .mod-btn, .hdr-btn { min-height: 28px; }
    .icon-btn { min-width: 32px; }
    input:not([type="checkbox"]):not([type="radio"]) { min-height: 32px; }
    input[type="checkbox"] { width: 20px; height: 20px; }
    #btn-gen { min-height: 44px; }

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
      min-height: 28px;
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
    .place-item:hover, .place-item.active { background: var(--accent-soft); }
    .place-item.active { outline: 2px solid var(--focus); outline-offset: -2px; }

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
    /* Grid/flex children may shrink below their content width (no sideways scroll on phones) */
    .left-pane, .center-pane, .right-pane, .row > * { min-width: 0; }
    select { max-width: 100%; }
    @media (max-width: 860px) {
      /* Give the chart the full phone width so labels stay readable */
      .workspace .center-pane { padding: 10px; }
      .canvas-stage { padding: 4px; }
      .svg-box { padding: 2px; }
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
      font-weight: 700;
      cursor: pointer;
    }
    .svg-box svg text[data-planet] {
      fill: var(--ink);
      font-weight: 700;
      cursor: pointer;
    }
    .svg-box svg text[data-planet="AS"] {
      fill: var(--accent);
    }
    .svg-box svg text[data-planet] tspan.pmark { fill: var(--muted); font-weight: 500; }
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
    body.mode-pro .standard-only { display: none !important; }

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
<a class="skip-link" href="#main" id="skip-link" data-hi="मुख्य सामग्री पर जाएँ">Skip to main content</a>

<header class="topbar">
  <div class="brand">
    <div class="brand-mark" aria-hidden="true">प</div>
    <div class="brand-text">
      <h1 id="app-title">Parashar Chakshu</h1>
      <span id="app-subtitle" class="brand-sub">Jyotish Intelligence Workspace</span>
    </div>
    <span id="active-ctx-pill" class="ctx-pill" style="display:none;" aria-live="polite"></span>
  </div>

  <nav class="primary-nav" aria-label="Workspace Modules" data-hi-aria="कार्य मॉड्यूल"><div role="tablist" aria-label="Workspace Modules" data-hi-aria="कार्य मॉड्यूल" style="display:contents;">
    <button class="mod-btn" type="button" role="tab" aria-selected="false" aria-controls="mod-dashboard" tabindex="-1" id="m-dashboard" data-hi="डैशबोर्ड" onclick="showModule('dashboard', this)">Dashboard</button>
    <button class="mod-btn active" type="button" role="tab" aria-selected="true" aria-controls="mod-kundali" tabindex="0" id="m-kundali" data-hi="कुंडली" onclick="showModule('kundali', this)">Kundali</button>
    <button class="mod-btn" type="button" role="tab" aria-selected="false" aria-controls="mod-analysis" tabindex="-1" id="m-analysis" data-hi="विश्लेषण" onclick="showModule('analysis', this)">Analysis</button>
    <button class="mod-btn" type="button" role="tab" aria-selected="false" aria-controls="mod-dasha" tabindex="-1" id="m-dasha" data-hi="दशा एवं गोचर" onclick="showModule('dasha', this)">Dasha &amp; Timing</button>
    <button class="mod-btn" type="button" role="tab" aria-selected="false" aria-controls="mod-predictions" tabindex="-1" id="m-predictions" data-hi="फलादेश" onclick="showModule('predictions', this)">Predictions</button>
    <button class="mod-btn" type="button" role="tab" aria-selected="false" aria-controls="mod-tools" tabindex="-1" id="m-tools" data-hi="वर्षफल एवं उपकरण" onclick="showModule('tools', this)">Varshaphal &amp; Tools</button>
    <button class="mod-btn" type="button" role="tab" aria-selected="false" aria-controls="mod-workspace" tabindex="-1" id="m-workspace" data-hi="कार्यक्षेत्र एवं प्रयोगशाला" onclick="showModule('workspace', this)">Workspace &amp; Lab</button>
    <button class="mod-btn" type="button" role="tab" aria-selected="false" aria-controls="mod-reports" tabindex="-1" id="m-reports" data-hi="रिपोर्ट व संग्रह" onclick="showModule('reports', this); loadLibrary();">Reports</button>
  </div></nav>

  <div class="hdr-actions">
    <div id="calc-pill" class="status-pill" aria-live="polite">
      <span id="calc-dot" class="status-dot"></span>
      <span id="calc-pill-text" data-hi="तैयार">Ready</span>
    </div>
    <div class="seg" role="group" aria-label="Experience Mode" data-hi-aria="अनुभव मोड">
      <button id="mode-std" class="active" type="button" aria-pressed="true" data-hi="सामान्य" onclick="setMode('standard')">Standard</button>
      <button id="mode-pro" type="button" aria-pressed="false" data-hi="पेशेवर" onclick="setMode('pro')">Professional</button>
    </div>
    <select id="display-zone" class="hdr-select" aria-label="Display Timezone" data-hi-aria="प्रदर्शन समय क्षेत्र" onchange="renderAll()">
      <option value="Asia/Kolkata" selected>IST (Asia/Kolkata)</option>
      <option value="UTC">UTC</option>
      <option value="LOCAL" data-hi="जन्म समय क्षेत्र">Birth Zone</option>
    </select>
    <button id="digit-btn" class="hdr-btn" type="button" onclick="toggleDigits()" aria-pressed="true">अंक: ०-९</button>
    <button id="theme-btn" class="hdr-btn" type="button" onclick="toggleTheme()" aria-pressed="false" aria-label="Toggle theme">Dark</button>
    <button id="lang-btn" class="hdr-btn active" type="button" onclick="toggleLang()" aria-pressed="true" aria-label="भाषा बदलें: English / हिन्दी" lang="hi">EN / हिन्दी</button>
  </div>
</header>

<div id="workspace" class="workspace">
  <!-- LEFT PANEL: Birth Details -->
  <aside class="panel left-pane" aria-label="Birth Details" data-hi-aria="जन्म विवरण">
    <div class="pane-hdr">
      <h2 id="lbl-birth-hdr" class="pane-title">Birth Details</h2>
      <button type="button" class="icon-btn" onclick="toggleLeftPane()" title="Collapse Birth Panel" aria-label="Collapse birth panel" data-hi-title="जन्म पैनल छिपाएँ" data-hi-aria="जन्म पैनल छिपाएँ"><span aria-hidden="true">«</span></button>
    </div>

    <div>
      <label id="lbl-saved-quick" for="quick-saved-select">Saved Kundali</label>
      <select id="quick-saved-select" onchange="loadQuickSaved(this.value)">
        <option value="" data-hi="-- वर्तमान / नई प्रविष्टि --">-- Current / New Entry --</option>
      </select>
      <div class="muted" id="library-mode" role="status"></div>
      <details id="library-access">
        <summary data-hi="वैकल्पिक खाता · प्रवेश या पंजीकरण">Optional account · Sign in or register</summary>
        <label for="account-user" data-hi="उपयोगकर्ता नाम (3–48 अंग्रेज़ी अक्षर, अंक या . _ -)">Username (3–48 letters, digits or . _ -)</label>
        <input id="account-user" maxlength="48" autocomplete="username" autocapitalize="none" />
        <label for="account-password" data-hi="पासवर्ड (कम से कम 12 अक्षर)">Password (at least 12 characters)</label>
        <input id="account-password" type="password" maxlength="256" autocomplete="current-password" />
        <div class="row">
          <button type="button" id="account-login" onclick="changeAccount('login')" data-hi="प्रवेश करें">Sign in</button>
          <button type="button" id="account-register" class="secondary" onclick="changeAccount('register')" data-hi="खाता बनाएँ">Create account</button>
        </div>
      </details>
      <button type="button" id="account-logout" style="display:none" class="secondary" onclick="changeAccount('logout')" data-hi="साइन आउट करें">Sign out</button>
      <div role="status" id="library-message"></div>
    </div>

    <div id="lbl-sec-personal" class="form-sec-hdr">Personal Information</div>
    <div class="row">
      <div>
        <label id="lbl-name" for="name">Subject Name</label>
        <input id="name" value="Sample Reference" placeholder="Enter name" data-hi-ph="नाम लिखें" autocomplete="name" oninput="markDirty()" />
      </div>
      <div>
        <label id="lbl-gender" for="gender">Profile</label>
        <select id="gender" onchange="markDirty()">
          <option value="M" data-hi="पुरुष">Male</option>
          <option value="F" data-hi="महिला">Female</option>
          <option value="O" selected data-hi="अन्य / सामान्य">Other / General</option>
        </select>
      </div>
    </div>

    <div id="lbl-sec-birth" class="form-sec-hdr">Birth Information</div>

    <div>
      <label id="lbl-local" class="req" for="local">Birth Date &amp; Time (Local)</label>
      <input id="local" type="datetime-local" value="1990-01-01T12:00" required aria-required="true" aria-describedby="tz-hint" oninput="markDirty()" />
      <div id="tz-hint" class="field-hint">Zone: Asia/Kolkata · 24h local time</div>
    </div>

    <div class="places">
      <label id="lbl-place" class="req" for="place-q">Birth Location</label>
      <input id="place-q" value="New Delhi, IN" placeholder="Search city (e.g. Delhi, Mumbai)..." data-hi-ph="शहर खोजें (जैसे दिल्ली, मुंबई)..." oninput="searchPlaces(this.value)" onkeydown="placeKey(event)" onblur="setTimeout(closePlaces, 150)" autocomplete="off" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="place-list" aria-required="true" aria-describedby="coord-hint" />
      <div id="place-list" class="place-list" style="display:none;" role="listbox" aria-labelledby="lbl-place"></div>
      <div id="place-live" class="sr-only" aria-live="polite"></div>
      <div id="coord-hint" class="field-hint">28.6139° N, 77.2090° E</div>
    </div>

    <details id="adv-settings" class="acc">
      <summary id="lbl-adv-settings">Advanced Calculation Settings</summary>
      <div class="acc-body">
        <div class="row">
          <div><label id="lbl-lat" for="lat">Latitude</label><input id="lat" type="number" step="0.0001" inputmode="decimal" value="28.6139" oninput="markDirty();updateCoordHint()" /></div>
          <div><label id="lbl-lon" for="lon">Longitude</label><input id="lon" type="number" step="0.0001" inputmode="decimal" value="77.2090" oninput="markDirty();updateCoordHint()" /></div>
        </div>
        <label id="lbl-zone" for="zone">Timezone (IANA)</label>
        <input id="zone" value="Asia/Kolkata" autocomplete="off" oninput="markDirty();updateCoordHint()" />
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
            <label for="chart-style" data-hi="चार्ट शैली">Chart Style</label>
            <select id="chart-style" onchange="if(DATA) renderChart()">
              <option value="NORTH" data-hi="उत्तर भारतीय">North Indian</option>
              <option value="SOUTH" data-hi="दक्षिण भारतीय">South Indian</option>
              <option value="EAST" data-hi="पूर्व भारतीय">East Indian</option>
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
              <option value="" data-hi="स्वतः">Auto</option>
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
            <label for="father-name" data-hi="पिता का नाम">Father's Name</label>
            <input id="father-name" value="" placeholder="Optional" data-hi-ph="वैकल्पिक" oninput="markDirty()" />
          </div>
          <div>
            <label for="mother-name" data-hi="माता का नाम">Mother's Name</label>
            <input id="mother-name" value="" placeholder="Optional" data-hi-ph="वैकल्पिक" oninput="markDirty()" />
          </div>
        </div>
        <div class="row">
          <div>
            <label for="place-name" data-hi="प्रदर्शित स्थान">Display Place</label>
            <input id="place-name" value="New Delhi, India" placeholder="City, Country" data-hi-ph="शहर, देश" oninput="markDirty()" />
          </div>
          <div>
            <label for="gotra" data-hi="गोत्र">Gotra</label>
            <input id="gotra" value="" placeholder="Optional" data-hi-ph="वैकल्पिक" oninput="markDirty()" />
          </div>
        </div>
      </div>
    </details>

    <div id="dirty-banner" class="dirty-banner" role="status" data-hi="विवरण बदले गए हैं। चार्ट अद्यतन करने के लिए कुंडली बनाएँ।">Inputs modified. Generate Kundali to update charts.</div>
    <button id="btn-gen" type="button" onclick="computeAll()">Generate Kundali</button>
    <div class="btn-row">
      <button id="btn-save-quick" class="secondary" type="button" onclick="saveQuickKundali()">Save</button>
      <button id="btn-pdf" class="secondary" type="button" onclick="openPdfModal()">PDF</button>
      <button id="btn-print" class="secondary" type="button" onclick="window.print()">Print</button>
    </div>
    <p id="status" class="muted" style="margin:8px 0 0;" aria-live="polite"></p>
    <aside id="candidate-research" hidden></aside>
    <div id="error-box" class="error-box" style="display:none;" role="alert"></div>
  </aside>

  <!-- CENTER PANEL: Main Workspace -->
  <main class="panel center-pane" id="main" tabindex="-1">
    <!-- MODULE 0: CEO / PERSONAL DASHBOARD -->
    <section id="mod-dashboard" role="tabpanel" aria-labelledby="m-dashboard" tabindex="0" style="display:none;">
      <div id="dashboard-overview"></div>
    </section>

    <!-- MODULE 1: KUNDALI -->
    <section id="mod-kundali" role="tabpanel" aria-labelledby="m-kundali" tabindex="0">
      <div class="chart-toolbar">
        <div class="chart-controls">
          <div class="chart-controls" role="tablist" aria-label="Chart Type" data-hi-aria="चार्ट प्रकार">
          <button class="tab active" type="button" role="tab" aria-selected="true" aria-controls="chart-panel" tabindex="0" onclick="selectChart('D1', this)" id="c-D1" aria-label="D1 Rashi chart" data-hi-aria="D1 राशि कुंडली">D1</button>
          <button class="tab" type="button" role="tab" aria-selected="false" aria-controls="chart-panel" tabindex="-1" onclick="selectChart('D9', this)" id="c-D9" aria-label="D9 Navamsha chart" data-hi-aria="D9 नवांश कुंडली">D9</button>
          <button class="tab" type="button" role="tab" aria-selected="false" aria-controls="chart-panel" tabindex="-1" onclick="selectChart('CHANDRA', this)" id="c-CHANDRA" data-hi="चंद्र">Chandra</button>
          <button class="tab" type="button" role="tab" aria-selected="false" aria-controls="chart-panel" tabindex="-1" onclick="selectChart('CHALIT', this)" id="c-CHALIT" data-hi="चलित">Chalit</button>
          <button class="tab" type="button" role="tab" aria-selected="false" aria-controls="chart-panel" tabindex="-1" onclick="selectChart('SUDARSHAN', this)" id="c-SUDARSHAN" data-hi="सुदर्शन">Sudarshan</button>
          </div>
          <select id="varga-select" class="varga-select" aria-label="Varga Chart Selector" data-hi-aria="वर्ग कुंडली चुनें" onchange="selectVarga(this.value)">
            <option value="" data-hi="अन्य वर्ग (D2–D60)...">More Vargas (D2–D60)...</option>
            <option value="D2" data-hi="D2 · होरा (धन)">D2 · Hora (Wealth)</option>
            <option value="D3" data-hi="D3 · द्रेष्काण (भाई-बहन)">D3 · Drekkana (Siblings)</option>
            <option value="D4" data-hi="D4 · चतुर्थांश (संपत्ति)">D4 · Chaturthamsha (Assets)</option>
            <option value="D7" data-hi="D7 · सप्तांश (संतान)">D7 · Saptamsha (Progeny)</option>
            <option value="D10" data-hi="D10 · दशमांश (करियर)">D10 · Dashamsha (Career)</option>
            <option value="D12" data-hi="D12 · द्वादशांश (माता-पिता)">D12 · Dwadashamsha (Parents)</option>
            <option value="D24" data-hi="D24 · चतुर्विंशांश (शिक्षा)">D24 · Chaturvimshamsha (Education)</option>
            <option value="D60" data-hi="D60 · षष्ट्यंश (कर्म)">D60 · Shashtiamsha (Karma)</option>
          </select>
          <select class="varga-select" aria-label="Quick Chart Style" data-hi-aria="चार्ट शैली" onchange="document.getElementById('chart-style').value=this.value; if(DATA) renderChart();" id="quick-chart-style">
            <option value="NORTH" data-hi="उत्तर भारतीय">North Indian</option>
            <option value="SOUTH" data-hi="दक्षिण भारतीय">South Indian</option>
            <option value="EAST" data-hi="पूर्व भारतीय">East Indian</option>
          </select>
        </div>
        <div class="chart-controls">
          <button type="button" class="icon-btn" onclick="toggleLeftPane()" id="btn-toggle-left" title="Toggle Birth Panel" data-hi-title="जन्म पैनल दिखाएँ/छिपाएँ" data-hi="जन्म फ़ॉर्म">Birth Form</button>
          <button type="button" class="icon-btn" onclick="zoomChart(-0.1)" title="Zoom Out" aria-label="Zoom out" data-hi-title="छोटा करें" data-hi-aria="छोटा करें"><span aria-hidden="true">−</span></button>
          <span id="zoom-lbl" class="muted" aria-live="polite">100%</span>
          <button type="button" class="icon-btn" onclick="zoomChart(0.1)" title="Zoom In" aria-label="Zoom in" data-hi-title="बड़ा करें" data-hi-aria="बड़ा करें"><span aria-hidden="true">+</span></button>
          <button type="button" class="icon-btn" onclick="resetZoom()" data-hi="रीसेट">Reset</button>
          <button type="button" class="icon-btn" onclick="downloadSvg()" aria-label="Download chart as SVG" data-hi-aria="चार्ट SVG डाउनलोड करें">SVG</button>
          <button type="button" class="icon-btn" onclick="exportKundaliCsv()" aria-label="Export positions as CSV" data-hi-aria="स्थितियाँ CSV में निर्यात करें">CSV</button>
          <button type="button" class="icon-btn" onclick="toggleRightPane()" id="btn-toggle-right" title="Toggle Inspector" data-hi-title="निरीक्षक दिखाएँ/छिपाएँ" data-hi="निरीक्षक">Inspector</button>
        </div>
      </div>

      <div class="canvas-stage" id="chart-panel" role="tabpanel" aria-labelledby="c-D1" tabindex="0">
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
    <section id="mod-analysis" role="tabpanel" aria-labelledby="m-analysis" tabindex="0" style="display:none;">
      <div class="subtabs" role="tablist" aria-label="Analysis Submodules" data-hi-aria="विश्लेषण उप-मॉड्यूल">
        <button class="tab active" type="button" role="tab" aria-selected="true" tabindex="0" onclick="showSub('analysis', 'graha', this)" data-hi="ग्रह एवं अवस्था">Graha &amp; Dignity</button>
        <button class="tab" type="button" role="tab" aria-selected="false" tabindex="-1" onclick="showSub('analysis', 'bhava', this)" data-hi="भाव एवं चलित">Bhava &amp; Chalit</button>
        <button class="tab pro-only" type="button" role="tab" aria-selected="false" tabindex="-1" onclick="showSub('analysis', 'shadbala', this)" data-hi="षड्बल एवं अवस्था">Shadbala &amp; Avastha</button>
        <button class="tab pro-only" type="button" role="tab" aria-selected="false" tabindex="-1" onclick="showSub('analysis', 'maitri', this)" data-hi="मैत्री (७×७)">Maitri (7×7)</button>
        <button class="tab" type="button" role="tab" aria-selected="false" tabindex="-1" onclick="showSub('analysis', 'yogas', this)" data-hi="योग एवं दोष">Yogas &amp; Doshas</button>
        <button class="tab pro-only" type="button" role="tab" aria-selected="false" tabindex="-1" onclick="showSub('analysis', 'ashtakavarga', this)" data-hi="अष्टकवर्ग">Ashtakavarga</button>
        <button class="tab pro-only" type="button" role="tab" aria-selected="false" tabindex="-1" onclick="showSub('analysis', 'jaimini', this)" data-hi="जैमिनी">Jaimini</button>
        <button class="tab pro-only" type="button" role="tab" aria-selected="false" tabindex="-1" onclick="showSub('analysis', 'kp', this)" data-hi="केपी पद्धति">KP System</button>
        <button class="tab" type="button" role="tab" aria-selected="false" tabindex="-1" onclick="showSub('analysis', 'panchang', this)" data-hi="पंचांग एवं अवकहड़ा">Panchanga &amp; Avakhada</button>
      </div>
      <div id="sub-analysis-graha" role="tabpanel"None></div>
      <div id="sub-analysis-bhava" role="tabpanel" style="display:none;"></div>
      <div id="sub-analysis-shadbala" role="tabpanel" style="display:none;"></div>
      <div id="sub-analysis-maitri" role="tabpanel" style="display:none;"></div>
      <div id="sub-analysis-yogas" role="tabpanel" style="display:none;"></div>
      <div id="sub-analysis-ashtakavarga" role="tabpanel" style="display:none;"></div>
      <div id="sub-analysis-jaimini" role="tabpanel" style="display:none;"></div>
      <div id="sub-analysis-kp" role="tabpanel" style="display:none;"></div>
      <div id="sub-analysis-panchang" role="tabpanel" style="display:none;"></div>
    </section>

    <!-- MODULE 3: DASHA & TIMING -->
    <section id="mod-dasha" role="tabpanel" aria-labelledby="m-dasha" tabindex="0" style="display:none;">
      <div class="subtabs" role="tablist" aria-label="Dasha and Timing Submodules" data-hi-aria="दशा एवं गोचर उप-मॉड्यूल">
        <button class="tab active" type="button" role="tab" aria-selected="true" tabindex="0" onclick="showSub('dasha', 'vimshottari', this)" data-hi="विंशोत्तरी">Vimshottari</button>
        <button class="tab pro-only" type="button" role="tab" aria-selected="false" tabindex="-1" onclick="showSub('dasha', 'yogini', this)" data-hi="योगिनी">Yogini</button>
        <button class="tab pro-only" type="button" role="tab" aria-selected="false" tabindex="-1" onclick="showSub('dasha', 'ashtottari', this)" data-hi="अष्टोत्तरी एवं त्रिभागी">Ashtottari &amp; Tribhagi</button>
        <button class="tab pro-only" type="button" role="tab" aria-selected="false" tabindex="-1" onclick="showSub('dasha', 'chara', this)" data-hi="चर दशा">Chara Dasha</button>
        <button class="tab" type="button" role="tab" aria-selected="false" tabindex="-1" onclick="showSub('dasha', 'forecast', this)" data-hi="गोचर (१ वर्ष)">Gochara (1-Yr)</button>
        <button class="tab" type="button" role="tab" aria-selected="false" tabindex="-1" onclick="showSub('dasha', 'timeline', this)" data-hi="वार्षिक फल-विचार">Annual Readings</button>
        <button class="tab" type="button" role="tab" aria-selected="false" tabindex="-1" onclick="showSub('dasha', 'sadesati', this)" data-hi="साढ़ेसाती (३० वर्ष)">Sade Sati (30-Yr)</button>
      </div>
      <div id="sub-dasha-vimshottari" role="tabpanel"None></div>
      <div id="sub-dasha-yogini" role="tabpanel" style="display:none;"></div>
      <div id="sub-dasha-ashtottari" role="tabpanel" style="display:none;"></div>
      <div id="sub-dasha-chara" role="tabpanel" style="display:none;"></div>
      <div id="sub-dasha-forecast" role="tabpanel" style="display:none;"></div>
      <div id="sub-dasha-timeline" role="tabpanel" style="display:none;"></div>
      <div id="sub-dasha-sadesati" role="tabpanel" style="display:none;"></div>
    </section>

    <!-- MODULE 4: PREDICTIONS -->
    <section id="mod-predictions" role="tabpanel" aria-labelledby="m-predictions" tabindex="0" style="display:none;">
      <div class="subtabs" role="tablist" aria-label="Predictions Submodules" data-hi-aria="फलादेश उप-मॉड्यूल">
        <button class="tab active" type="button" role="tab" aria-selected="true" tabindex="0" onclick="showSub('predictions', 'profile', this)" data-hi="जीवन प्रोफ़ाइल">Life Profile</button>
        <button class="tab" type="button" role="tab" aria-selected="false" tabindex="-1" onclick="showSub('predictions', 'ask', this)" data-hi="AI ज्योतिषी">AI Astrologer</button>
        <button class="tab" type="button" role="tab" aria-selected="false" tabindex="-1" onclick="showSub('predictions', 'cross', this)" data-hi="बहु-पद्धति एवं साक्ष्य">Cross-System &amp; Evidence</button>
        <button class="tab" type="button" role="tab" aria-selected="false" tabindex="-1" onclick="showSub('predictions', 'kb', this)" data-hi="ज्ञान कोष">Knowledge Bank</button>
        <button class="tab pro-only" type="button" role="tab" aria-selected="false" tabindex="-1" onclick="showSub('predictions', 'evidence', this)" data-hi="साक्ष्य विवरण">Evidence Trace</button>
      </div>
      <div id="sub-predictions-profile" role="tabpanel"None></div>
      <div id="sub-predictions-ask" role="tabpanel" style="display:none;"></div>
      <div id="sub-predictions-cross" role="tabpanel" style="display:none;"></div>
      <div id="sub-predictions-kb" role="tabpanel" style="display:none;"></div>
      <div id="sub-predictions-evidence" role="tabpanel" style="display:none;"></div>
    </section>

    <!-- MODULE 5: VARSHAPHAL & TOOLS -->
    <section id="mod-tools" role="tabpanel" aria-labelledby="m-tools" tabindex="0" style="display:none;">
      <div class="subtabs" role="tablist" aria-label="Varshaphal and Tools Submodules" data-hi-aria="वर्षफल एवं उपकरण उप-मॉड्यूल">
        <button class="tab active" type="button" role="tab" aria-selected="true" tabindex="0" onclick="showSub('tools', 'varshaphal', this)" data-hi="वर्षफल">Varshaphal</button>
        <button class="tab" type="button" role="tab" aria-selected="false" tabindex="-1" onclick="showSub('tools', 'muhurta', this)" data-hi="मुहूर्त (११८ कार्य)">Muhurta (118-Event)</button>
        <button class="tab" type="button" role="tab" aria-selected="false" tabindex="-1" onclick="showSub('tools', 'synastry', this)" data-hi="मिलान">Compatibility</button>
        <button class="tab" type="button" role="tab" aria-selected="false" tabindex="-1" onclick="showSub('tools', 'prashna', this)" data-hi="प्रश्न">Prashna</button>
        <button class="tab" type="button" role="tab" aria-selected="false" tabindex="-1" onclick="showSub('tools', 'btr', this)" data-hi="जन्म-समय संशोधन एवं नोट्स">BTR &amp; Notes</button>
        <button class="tab" type="button" role="tab" aria-selected="false" tabindex="-1" onclick="showSub('tools', 'chakras', this)" data-hi="चक्र एवं अंक ज्योतिष">Chakras &amp; Numerology</button>
        <button class="tab" type="button" role="tab" aria-selected="false" tabindex="-1" onclick="showSub('tools', 'uncertainty', this)" data-hi="समय अनिश्चितता">Time Uncertainty</button>
      </div>
      <div id="sub-tools-varshaphal" role="tabpanel"None></div>
      <div id="sub-tools-muhurta" role="tabpanel" style="display:none;"></div>
      <div id="sub-tools-synastry" role="tabpanel" style="display:none;"></div>
      <div id="sub-tools-prashna" role="tabpanel" style="display:none;"></div>
      <div id="sub-tools-btr" role="tabpanel" style="display:none;"></div>
      <div id="sub-tools-chakras" role="tabpanel" style="display:none;"></div>
      <div id="tab-uncertainty" role="tabpanel" style="display:none;"></div>
    </section>

    <!-- MODULE 6: WORKSPACE & RESEARCH LAB -->
    <section id="mod-workspace" role="tabpanel" aria-labelledby="m-workspace" tabindex="0" style="display:none;">
      <div class="subtabs" role="tablist" aria-label="Workspace and Research Lab" data-hi-aria="कार्यक्षेत्र एवं प्रयोगशाला">
        <button class="tab active" type="button" role="tab" aria-selected="true" tabindex="0" onclick="showSub('workspace', 'crm', this)" data-hi="ग्राहक प्रबंधन एवं कैलेंडर">Client CRM &amp; Calendar</button>
        <button class="tab" type="button" role="tab" aria-selected="false" tabindex="-1" onclick="showSub('workspace', 'lab', this)" data-hi="अनुसंधान प्रयोगशाला">Research Lab</button>
      </div>
      <div id="sub-workspace-crm" role="tabpanel"None></div>
      <div id="sub-workspace-lab" role="tabpanel" style="display:none;"></div>
    </section>

    <!-- MODULE 6: REPORTS -->
    <section id="mod-reports" role="tabpanel" aria-labelledby="m-reports" tabindex="0" style="display:none;">
      <div id="tab-library"></div>
    </section>
  </main>

  <!-- RIGHT PANEL: Contextual Bhava & Graha Inspector -->
  <aside class="panel right-pane" aria-label="Chart Inspector" data-hi-aria="भाव एवं ग्रह निरीक्षक">
    <div class="pane-hdr">
      <h2 id="lbl-inspector-hdr" class="pane-title">Chart Inspector</h2>
      <div style="display:flex; gap:6px; align-items:center;">
        <div class="seg" role="group" aria-label="Inspector mode" data-hi-aria="निरीक्षक मोड">
          <button id="insp-mode-bhava" class="active" type="button" aria-pressed="true" data-hi="भाव" onclick="setInspectorMode('bhava')">Bhava</button>
          <button id="insp-mode-graha" type="button" aria-pressed="false" data-hi="ग्रह" onclick="setInspectorMode('graha')">Graha</button>
        </div>
        <button type="button" class="icon-btn" onclick="toggleRightPane()" title="Collapse Inspector" aria-label="Collapse inspector" data-hi-title="निरीक्षक छिपाएँ" data-hi-aria="निरीक्षक छिपाएँ"><span aria-hidden="true">»</span></button>
      </div>
    </div>

    <div id="inspector-selector"></div>
    <div id="inspector-body" class="muted" aria-live="polite" data-hi="विवरण देखने के लिए चार्ट में किसी भाव या ग्रह पर क्लिक करें।">Click any house or planet in the chart to inspect details.</div>
  </aside>
</div>

<!-- PDF Export Modal -->
<div id="pdf-modal" class="modal-backdrop" role="dialog" aria-modal="true" aria-labelledby="pdf-modal-title">
  <div class="modal">
    <div class="modal-hdr">
      <h3 id="pdf-modal-title" style="margin:0;" data-hi="कुंडली PDF रिपोर्ट निर्यात">Export Kundali PDF Report</h3>
      <button type="button" class="icon-btn" onclick="closePdfModal()" aria-label="Close" data-hi-aria="बंद करें"><span aria-hidden="true">✕</span></button>
    </div>
    <label for="modal-pdf-lang" data-hi="रिपोर्ट की भाषा">Report Language</label>
    <select id="modal-pdf-lang">
      <option value="hi">हिन्दी (Hindi)</option>
      <option value="en">English</option>
    </select>
    <label for="modal-pdf-dz" data-hi="प्रदर्शन समय क्षेत्र">Display Timezone</label>
    <select id="modal-pdf-dz">
      <option value="Asia/Kolkata">IST (Asia/Kolkata)</option>
      <option value="UTC">UTC</option>
      <option value="LOCAL" data-hi="जन्म समय क्षेत्र">Birth Zone</option>
    </select>
    <div class="chk-row">
      <input id="modal-pdf-ext" type="checkbox" checked />
      <label for="modal-pdf-ext" data-hi="विस्तृत विश्लेषण शामिल करें (वर्ग, षड्बल, योग, दशा)">Include Extended Analysis (Vargas, Shadbala, Yogas, Dasha)</label>
    </div>
    <div style="display:flex; gap:8px; margin-top:16px;">
      <button type="button" onclick="confirmDownloadPdf()" style="margin:0;" data-hi="PDF डाउनलोड करें">Download PDF</button>
      <button type="button" class="secondary" onclick="closePdfModal(); showModule('reports', document.getElementById('m-reports')); loadLibrary(); showLibSub('settings');" data-hi="पूर्ण रिपोर्ट निर्माता">Full Report Builder</button>
    </div>
  </div>
</div>

<script>
const I18N = {
  en: {
    title: "Parashar Chakshu",
    subtitle: "Jyotish Intelligence Workspace",
    birthHdr: "Birth Details",
    secPersonal: "Personal Information",
    secBirth: "Birth Information",
    savedQuick: "Saved Kundali",
    place: "Birth Location",
    local: "Birth Date & Time (Local)",
    lat: "Latitude", lon: "Longitude", zone: "Timezone (IANA)",
    ay: "Ayanamsa", bhava: "Bhava System", node: "Node", year: "Dasha Year",
    fold: "DST Fold", lmt: "Use LMT", name: "Subject Name", gender: "Profile",
    advSettings: "Location & Calculation Settings",
    idSettings: "Family & Identity Details",
    gen: "Generate Kundali", saveQuick: "Save", pdf: "PDF", print: "Print",
    mKundali: "Kundali", mAnalysis: "Analysis", mDasha: "Dasha & Timing",
    mPred: "Predictions", mTools: "Varshaphal & Tools", mReports: "Reports",
    inspectorHdr: "Chart Inspector",
    chartTable: "House Data Table",
    planetSummary: "Planetary Positions (Click row to inspect)",
    computing: "Calculating...", ready: "Calculated",
    legend: "<span><strong>As</strong> Lagna</span> <span><strong>(R)</strong> Retrograde</span> <span><strong>(C)</strong> Combust</span> <span><strong>0°23′</strong> Degree in sign</span> <span><strong>H</strong> Whole-sign house</span> <span><strong>C</strong> Chalit house</span> <span><strong>1–12</strong> Rashi number</span>",
    digitsOn: "Digits: ०-९", digitsOff: "Digits: 0-9", readyPill: "Ready",
    themeLight: "Light", themeDark: "Dark",
    langAria: "Switch language: English / हिन्दी",
    shadbalaTitle: "Shadbala Strength (Rupas)",
    thGraha: "Graha", thTotalRupas: "Total Rupas", thSthana: "Sthana", thDig: "Dig", thKala: "Kala", thCheshta: "Cheshta",
    yogasTitle: "Classical Yogas", doshasTitle: "Doshas", noYogasMsg: "No major classical yogas flagged.",
    savTitle: "Sarvashtakavarga (SAV)",
    charaKarakasTitle: "Chara Karakas", thKaraka: "Karaka", thPlanet: "Planet", thDeg: "Deg",
    maitriTitle: "Panchadha Maitri (7×7 Planetary Friendship)",
    yoginiTitle: "Yogini Dasha", thYogini: "Yogini", thStart: "Start", thEnd: "End",
    charaDashaTitle: "Jaimini Chara Dasha", thRashi: "Rashi",
    ashtottariTitle: "Ashtottari Dasha", thLord: "Lord", tribhagiTitle: "Tribhagi Dasha (80-Yr)", thYears: "Years",
    evidenceTitle: "Evidence Trace Registry",
    exploratoryBadge: "Exploratory · Non-SME",
    strictVerifiedBadge: "Strict Tier-A SME",
    limitationsNote: "Exploratory insights are rule-based classical tendencies, not SME-approved scoring weights.",
    forecastTitle: "12-Month Phaladesh (Astrologer Summary)",
    thUtc: "UTC", thBody: "Body", thType: "Type", thSign: "Sign", thHouse: "House",
    yearlyTitle: "Year-on-Year Jyotish Outlook",
    thYear: "Year", thDasha: "Dasha (MD/AD/PD)", thJupiter: "Jupiter", thSaturn: "Saturn", thFocusAreas: "Focus Areas",
    domainTableTitle: "Life Domain Breakdown (Natal vs Timing)",
    thDomain: "Domain", thNatal: "Natal", thTiming: "Timing", thPolarity: "Polarity", thScore: "Combined", thOutlook: "Outlook"
  },
  hi: {
    title: "पराशर चक्षु — Parashar Chakshu",
    subtitle: "ज्योतिष विश्लेषण कार्यक्षेत्र",
    birthHdr: "जन्म विवरण",
    secPersonal: "व्यक्तिगत विवरण",
    secBirth: "जन्म विवरण व स्थान",
    savedQuick: "सहेजी गई कुंडली",
    place: "जन्म स्थान",
    local: "जन्म तिथि और समय (स्थानीय)",
    lat: "अक्षांश", lon: "देशांतर", zone: "समय क्षेत्र (IANA)",
    ay: "अयनांश", bhava: "भाव प्रणाली", node: "राहु/केतु", year: "दशा वर्ष",
    fold: "DST (ग्रीष्मकालीन समय) विकल्प", lmt: "स्थानीय माध्य समय (LMT)", name: "नाम", gender: "प्रोफ़ाइल",
    advSettings: "स्थान एवं गणना सेटिंग्स",
    idSettings: "पारिवारिक व अतिरिक्त विवरण",
    gen: "कुंडली बनाएँ", saveQuick: "सहेजें", pdf: "PDF", print: "प्रिंट",
    mKundali: "कुंडली", mAnalysis: "विश्लेषण", mDasha: "दशा एवं गोचर",
    mPred: "फलादेश", mTools: "ज्योतिष उपकरण", mReports: "रिपोर्ट व संग्रह",
    inspectorHdr: "भाव एवं ग्रह निरीक्षक",
    chartTable: "भाव डेटा तालिका",
    planetSummary: "ग्रह स्थिति (विवरण देखने के लिए पंक्ति पर क्लिक करें)",
    computing: "गणना हो रही है...", ready: "गणना पूर्ण",
    legend: "<span><strong>ल</strong> लग्न</span> <span><strong>(R)</strong> वक्री</span> <span><strong>(C)</strong> अस्त</span> <span><strong>०°२३′</strong> राशि में अंश</span> <span><strong>भा</strong> राशि भाव</span> <span><strong>च</strong> चलित भाव</span> <span><strong>१–१२</strong> राशि क्रमांक</span>",
    digitsOn: "अंक: ०-९", digitsOff: "अंक: 0-9", readyPill: "तैयार",
    themeLight: "हल्का", themeDark: "डार्क",
    langAria: "भाषा बदलें: English / हिन्दी",
    shadbalaTitle: "षड्बल शक्ति (रूप में)",
    thGraha: "ग्रह", thTotalRupas: "कुल रूप", thSthana: "स्थान", thDig: "दिग्", thKala: "काल", thCheshta: "चेष्टा",
    yogasTitle: "प्रमुख योग", doshasTitle: "दोष विश्लेषण", noYogasMsg: "कोई प्रमुख शास्त्रीय योग चिह्नित नहीं।",
    savTitle: "सर्वाष्टकवर्ग (SAV)",
    charaKarakasTitle: "चर कारक", thKaraka: "कारक", thPlanet: "ग्रह", thDeg: "अंश",
    maitriTitle: "पंचधा मैत्री (७×७ ग्रह मैत्री चक्र)",
    yoginiTitle: "योगिनी दशा", thYogini: "योगिनी", thStart: "प्रारंभ", thEnd: "समाप्ति",
    charaDashaTitle: "जैमिनी चर दशा", thRashi: "राशि",
    ashtottariTitle: "अष्टोत्तरी दशा", thLord: "स्वामी", tribhagiTitle: "त्रिभागी दशा (८०-वर्षीय)", thYears: "वर्ष",
    evidenceTitle: "साक्ष्य ट्रेस रजिस्ट्री",
    exploratoryBadge: "अन्वेषणात्मक · गैर-SME",
    strictVerifiedBadge: "कठोर Tier-A SME",
    limitationsNote: "अन्वेषणात्मक संकेत नियम-आधारित झुकाव हैं, SME-प्रमाणित अंक भार नहीं।",
    forecastTitle: "१२-मासिक फलादेश (सरल ज्योतिषी शैली)",
    thUtc: "UTC", thBody: "ग्रह", thType: "घटना प्रकार", thSign: "राशि", thHouse: "भाव",
    yearlyTitle: "वार्षिक ज्योतिषीय विश्लेषण",
    thYear: "वर्ष", thDasha: "दशा (महा/अंत/प्र)", thJupiter: "गुरु", thSaturn: "शनि", thFocusAreas: "मुख्य विषय",
    domainTableTitle: "जीवन क्षेत्र विश्लेषण (मूल बनाम समय)",
    thDomain: "क्षेत्र", thNatal: "मूल (N)", thTiming: "समय (T)", thPolarity: "दिशा", thScore: "संयुक्त", thOutlook: "स्थिति"
  }
};

function t(key) {
  return (I18N[LANG] && I18N[LANG][key]) || (I18N.en && I18N.en[key]) || key;
}

const RASHI_NAMES = {
  en: ["", "Mesha", "Vrishabha", "Mithuna", "Karka", "Simha", "Kanya", "Tula", "Vrischika", "Dhanu", "Makara", "Kumbha", "Meena"],
  hi: ["", "मेष", "वृषभ", "मिथुन", "कर्क", "सिंह", "कन्या", "तुला", "वृश्चिक", "धनु", "मकर", "कुंभ", "मीन"]
};
const YOGINI_HI = { Mangala: "मंगला", Pingala: "पिंगला", Dhanya: "धान्या", Bhramari: "भ्रामरी", Bhadrika: "भद्रिका", Ulka: "उल्का", Siddha: "सिद्धा", Sankata: "संकटा" };
const EVENT_HI = { INGRESS: "राशि प्रवेश", ASPECT: "दृष्टि", CONJUNCTION: "युति", RETURN: "पुनरागमन", STATION_DIRECT: "मार्गी", STATION_RETRO: "वक्री आरंभ", STATION_RETROGRADE: "वक्री आरंभ" };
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

let LANG = (localStorage.getItem("parashar_lang") === "en" ? "en" : "hi");
let DEV_DIGITS = LANG === "hi", CHART = "D1", MODE = "standard";
let THEME = (localStorage.getItem("parashar_theme") === "dark" ? "dark" : "light");
if (THEME === "dark") document.documentElement.setAttribute("data-theme", "dark");
let ACTIVE_MOD = "kundali";
let DATA = null, KB = null, PRED = null, ANALYSIS = null, MASTER = null, FORECAST = null, V27 = null, UNCERTAINTY = null;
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

const T = (en, hi) => (LANG === "hi" ? hi : en);
const NAK_NAMES_HI = ["", "अश्विनी", "भरणी", "कृत्तिका", "रोहिणी", "मृगशिरा", "आर्द्रा", "पुनर्वसु", "पुष्य", "आश्लेषा", "मघा", "पूर्वा फाल्गुनी", "उत्तरा फाल्गुनी", "हस्त", "चित्रा", "स्वाति", "विशाखा", "अनुराधा", "ज्येष्ठा", "मूल", "पूर्वाषाढ़ा", "उत्तराषाढ़ा", "श्रवण", "धनिष्ठा", "शतभिषा", "पूर्वभाद्रपद", "उत्तरभाद्रपद", "रेवती"];
const DIGNITY_NAMES = {
  en: { EXALTED: "Exalted", DEBILITATED: "Debilitated", OWN: "Own sign", OWN_SIGN: "Own sign", MOOLATRIKONA: "Moolatrikona", FRIEND: "Friendly sign", ENEMY: "Enemy sign", NEUTRAL: "Neutral" },
  hi: { EXALTED: "उच्च", DEBILITATED: "नीच", OWN: "स्वग्रही", OWN_SIGN: "स्वग्रही", MOOLATRIKONA: "मूलत्रिकोण", FRIEND: "मित्र राशि", ENEMY: "शत्रु राशि", NEUTRAL: "सम" }
};
const ROLE_NAMES = {
  en: { YOGAKARAKA: "Yogakaraka", BENEFIC: "Benefic", NEUTRAL: "Neutral", MALEFIC: "Malefic", MARAKA: "Maraka", BADHAKA: "Badhaka" },
  hi: { YOGAKARAKA: "योगकारक", BENEFIC: "शुभ", NEUTRAL: "सम", MALEFIC: "अशुभ", MARAKA: "मारक", BADHAKA: "बाधक" }
};
const RELATION_NAMES = {
  en: { ADHI_MITRA: "Great friend", MITRA: "Friend", SAMA: "Neutral", SHATRU: "Enemy", ADHI_SHATRU: "Great enemy", SELF: "Own" },
  hi: { ADHI_MITRA: "अधिमित्र", MITRA: "मित्र", SAMA: "सम", SHATRU: "शत्रु", ADHI_SHATRU: "अधिशत्रु", SELF: "स्व" }
};
function rashiName(n) { return RASHI_NAMES[LANG][Number(n)] || String(n ?? ""); }
function nakName(idx, fallback) { return LANG === "hi" ? (NAK_NAMES_HI[Number(idx)] || fallback || "") : (fallback || ""); }
function planetName(pid) { return PLANET_NAMES[LANG][pid] || pid; }
function dignityName(d) { return d ? (DIGNITY_NAMES[LANG][d] || String(d)) : "—"; }
const AVASTHA_HI = {
  BALA: "बाल", KUMARA: "कुमार", YUVA: "युवा", VRIDDHA: "वृद्ध", MRITA: "मृत",
  JAGRATA: "जाग्रत", SWAPNA: "स्वप्न", SUSHUPTI: "सुषुप्ति",
  DEEPTA: "दीप्त", SWASTHA: "स्वस्थ", MUDITA: "मुदित", PRAMUDITA: "प्रमुदित",
  SHANTA: "शान्त", SHAKTA: "शक्त", VIKALA: "विकल", KHALA: "खल", KOPA: "कोप",
  KOPITA: "कोपित", BHITA: "भीत", DINA: "दीन", DUKHA: "दुःख", DUKHITA: "दुःखित",
  SAMA: "सम", ADHI: "अधि", LAJJITA: "लज्जित", GARVITA: "गर्वित",
  KSHUDHITA: "क्षुधित", TRISHITA: "तृषित", KSHOBHITA: "क्षोभित",
  SHAYANA: "शयन", UPAVESANA: "उपवेशन", UPAVESHANA: "उपवेशन",
  NETRAPANI: "नेत्रपाणि", PRAKASHANA: "प्रकाशन", GAMANA: "गमन",
  AGAMANA: "आगमन", SABHA: "सभा", AGAMA: "आगम", BHOJANA: "भोजन",
  NRITYALIPSA: "नृत्यलिप्सा", KAUTUKA: "कौतुक", NIDRA: "निद्रा",
};
function avasthaName(v) {
  const s = String(v || "").trim();
  if (!s) return "";
  return LANG === "hi" ? (AVASTHA_HI[s.toUpperCase()] || s) : s;
}
function roleName(r) { return r ? (ROLE_NAMES[LANG][r] || String(r)) : ""; }
function relationName(r) { return r ? (RELATION_NAMES[LANG][r] || String(r)) : ""; }
function fnNature(fnObj) {
  if (!fnObj) return "—";
  return [roleName(fnObj.role), fnObj.maraka ? roleName("MARAKA") : "", fnObj.badhaka ? roleName("BADHAKA") : ""].filter(Boolean).join(" · ") || "—";
}
function houseTag(prefix, n) {
  const p = prefix === "C" ? T("C", "च") : T("H", "भा");
  return p + fmtDigits(n);
}
/* D°M'S" strings already carry their own degree sign; plain numbers get one. */
function fmtDeg(v) {
  if (v == null || v === "") return "—";
  const s = String(v);
  if (s.includes("°")) return fmtDigits(s.replace(/'/g, "′").replace(/"/g, "″").replace(/°+$/, "°"));
  return fmtDigits(s) + "°";
}
function shortDeg(v) {
  const m = /^\\s*(\\d+)\\s*°\\s*(\\d+)/.exec(String(v ?? ""));
  if (!m) return "";
  return fmtDigits(`${parseInt(m[1], 10)}°${m[2].padStart(2, "0")}′`);
}
/* Dasha balance in years/months/days using the configured dasha year length. */
function fmtBalance(years) {
  const y = Number(years);
  if (!isFinite(y)) return "—";
  const yearDays = Number(DATA?.manifest?.config?.dasha_year_days) || 365.25;
  let yy = Math.floor(y);
  const remDays = (y - yy) * yearDays;
  const monthDays = yearDays / 12;
  let mm = Math.floor(remDays / monthDays);
  let dd = Math.floor(remDays - mm * monthDays);
  if (mm >= 12) { yy += 1; mm = 0; }
  return LANG === "hi"
    ? `${fmtDigits(yy)} वर्ष ${fmtDigits(mm)} माह ${fmtDigits(dd)} दिन`
    : `${fmtDigits(yy)} y ${fmtDigits(mm)} m ${fmtDigits(dd)} d`;
}
function fmtDate(iso) { return fmtDigits(String(iso || "").slice(0, 10)); }


/* Hindi for fixed headings and table headers rendered from English templates. */
const HI_TERMS = {
  "Yogas": "योग", "Yoga": "योग", "Doshas": "दोष", "Manglik": "मांगलिक", "Kaal Sarpa": "कालसर्प", "Graha Yuddha": "ग्रह युद्ध",
  "Present": "उपस्थित", "Not Present": "अनुपस्थित", "Present (Cancelled)": "उपस्थित (निरस्त)", "None": "कोई नहीं",
  "Year": "वर्ष", "Dasha (MD/AD/PD)": "दशा (महा/अंतर/प्रत्यंतर)", "Jupiter": "गुरु", "Saturn": "शनि", "Focus Areas": "मुख्य क्षेत्र",
  "Shadbala Strength (Rupas)": "षड्बल (रूप)", "Graha": "ग्रह", "Total Rupas": "कुल रूप", "Sthana": "स्थान", "Dig": "दिक्", "Kala": "काल", "Cheshta": "चेष्टा",
  "Sarvashtakavarga (SAV)": "सर्वाष्टकवर्ग (SAV)", "Chara Karakas": "चर कारक", "Karaka": "कारक", "Planet": "ग्रह", "Deg": "अंश",
  "Panchadha Maitri (7×7 Planetary Friendship)": "पंचधा मैत्री (ग्रह मित्रता)", "Yogini Dasha": "योगिनी दशा", "Yogini": "योगिनी",
  "Start": "आरंभ", "End": "समाप्ति", "Lord": "स्वामी", "Lords": "स्वामी", "Years": "वर्ष", "Rashi": "राशि", "Body": "ग्रह", "Lon": "भोगांश",
  "Jaimini Chara Dasha": "जैमिनी चर दशा", "Ashtottari Dasha": "अष्टोत्तरी दशा", "Tribhagi Dasha (80-Yr)": "त्रिभागी दशा",
  "KP Planetary Star / Sub / Sub-Sub Lords (KPLONG)": "केपी ग्रह नक्षत्र / उप / उप-उप स्वामी", "KP Cuspal Sub-Lords & 4-Step Significators (KPSIGN)": "केपी भाव उप-स्वामी एवं कारक",
  "Cusp": "भाव", "Significators": "कारक ग्रह", "Evidence Trace Registry": "साक्ष्य विवरण सूची", "Field": "क्षेत्र", "Status": "स्थिति", "Values": "मान",
  "UTC": "UTC", "Type": "प्रकार", "Sign": "राशि", "House": "भाव", "17 Upagrahas": "१७ उपग्रह",
  "5-Fold Planetary Avasthas (Baladi / Jagradadi / Deeptadi / Lajjitadi / Shayanadi)": "पंचविध ग्रह अवस्था (बालादि / जाग्रदादि / दीप्तादि / लज्जितादि / शयनादि)",
  "Baladi": "बालादि", "Jagradadi": "जाग्रदादि", "Deeptadi": "दीप्तादि", "Lajjitadi": "लज्जितादि", "Shayanadi": "शयनादि",
  "Save Current": "वर्तमान सहेजें", "No saved Kundalis yet.": "अभी कोई कुंडली सहेजी नहीं गई।", "Compare Two Saved Kundalis": "दो सहेजी कुंडलियों की तुलना",
  "Compare": "तुलना करें", "No generated reports yet.": "अभी कोई रिपोर्ट नहीं बनी।", "PDF Presets": "PDF प्रीसेट", "Save Preset": "प्रीसेट सहेजें",
  "Report Identity & Attribution": "रिपोर्ट पहचान एवं श्रेय", "Select Report Sections": "रिपोर्ट खंड चुनें", "Open": "खोलें",
  "Generate Report": "रिपोर्ट बनाएँ", "Delete": "हटाएँ", "Download PDF": "PDF डाउनलोड करें", "Verify": "सत्यापित करें",
  "No major classical yogas flagged.": "कोई प्रमुख शास्त्रीय योग नहीं मिला।", "Personal": "व्यक्तिगत", "Family": "परिवार", "Client": "ग्राहक",
  "Research": "अनुसंधान", "All Tags": "सभी टैग", "Complete Birth Horoscope": "संपूर्ण जन्म कुंडली", "Quick Kundali": "संक्षिप्त कुंडली",
  "Professional Astrologer Report": "पेशेवर ज्योतिषी रिपोर्ट"
};
function localizeTree(root) {
  if (LANG !== "hi" || !root) return;
  root.querySelectorAll("h3, h4, th, b, strong, .badge, button, option, td, p.muted").forEach(el => {
    if (el.children.length) return;
    const t = el.textContent.trim();
    const hi = HI_TERMS[t];
    if (hi) el.textContent = hi;
    else if (/^(health|wealth|career|siblings|education|relationships|general|marriage|progeny|family)(, ?(health|wealth|career|siblings|education|relationships|general|marriage|progeny|family))*$/.test(t)) {
      const D = { health: "स्वास्थ्य", wealth: "धन", career: "करियर", siblings: "भाई-बहन", education: "शिक्षा", relationships: "संबंध", general: "सामान्य", marriage: "विवाह", progeny: "संतान", family: "परिवार" };
      el.textContent = t.split(/, ?/).map(w => D[w] || w).join(", ");
    }
  });
}
/* Static bilingual text: data-hi (text), data-hi-ph (placeholder), data-hi-aria, data-hi-title. */
function applyStaticI18n(root) {
  const scope = root || document;
  const swap = (attr, store, read, write) => {
    scope.querySelectorAll(`[${attr}]`).forEach(el => {
      if (el.dataset[store] === undefined) el.dataset[store] = read(el) || "";
      write(el, LANG === "hi" ? el.getAttribute(attr) : el.dataset[store]);
    });
  };
  swap("data-hi", "en", el => el.textContent, (el, v) => { el.textContent = v; });
  swap("data-hi-ph", "enPh", el => el.getAttribute("placeholder"), (el, v) => el.setAttribute("placeholder", v));
  swap("data-hi-aria", "enAria", el => el.getAttribute("aria-label"), (el, v) => el.setAttribute("aria-label", v));
  swap("data-hi-title", "enTitle", el => el.getAttribute("title"), (el, v) => el.setAttribute("title", v));
}

/* WAI-ARIA tabs: roles, aria-selected/aria-controls, roving tabindex, arrow keys. */
let _TAB_SEQ = 0;
function tabPanelFor(tab) {
  const oc = tab.getAttribute("onclick") || "";
  let m = /showSub\\('(\\w+)', '(\\w+)'/.exec(oc);
  if (m) return m[2] === "uncertainty" ? "tab-uncertainty" : `sub-${m[1]}-${m[2]}`;
  m = /showLibSub\\('(\\w+)'\\)/.exec(oc);
  if (m) return `lib-sub-${m[1]}`;
  return tab.getAttribute("aria-controls") || "";
}
function initTabs(root) {
  (root || document).querySelectorAll("[role=tablist]").forEach(list => {
    const tabs = [...list.querySelectorAll("[role=tab]")];
    if (!tabs.length) return;
    let active = tabs.find(t => t.classList.contains("active")) || tabs[0];
    tabs.forEach(t => {
      if (!t.id) t.id = "tab-auto-" + (++_TAB_SEQ);
      const pid = tabPanelFor(t);
      if (pid) {
        t.setAttribute("aria-controls", pid);
        const panel = document.getElementById(pid);
        if (panel && t === active) {
          panel.setAttribute("role", "tabpanel");
          panel.setAttribute("tabindex", "0");
          panel.setAttribute("aria-labelledby", t.id);
        } else if (panel && !panel.hasAttribute("role")) {
          panel.setAttribute("role", "tabpanel");
          panel.setAttribute("tabindex", "0");
          panel.setAttribute("aria-labelledby", t.id);
        }
      }
      const on = t === active;
      t.setAttribute("aria-selected", String(on));
      t.setAttribute("tabindex", on ? "0" : "-1");
    });
  });
}
function markTabActive(btn) {
  if (!btn) return;
  const list = btn.closest("[role=tablist]");
  if (!list) return;
  list.querySelectorAll("[role=tab]").forEach(t => {
    const on = t === btn;
    t.classList.toggle("active", on);
    t.setAttribute("aria-selected", String(on));
    t.setAttribute("tabindex", on ? "0" : "-1");
  });
  const pid = btn.getAttribute("aria-controls");
  const panel = pid && document.getElementById(pid);
  if (panel) panel.setAttribute("aria-labelledby", btn.id);
}
function clearTabSelection(list) {
  if (!list) return;
  const tabs = [...list.querySelectorAll("[role=tab]")];
  tabs.forEach((t, i) => {
    t.classList.remove("active");
    t.setAttribute("aria-selected", "false");
    t.setAttribute("tabindex", i === 0 ? "0" : "-1");
  });
}
document.addEventListener("keydown", (e) => {
  const tab = e.target.closest && e.target.closest("[role=tab]");
  if (!tab) return;
  const list = tab.closest("[role=tablist]");
  const tabs = [...list.querySelectorAll("[role=tab]")].filter(t => t.offsetParent !== null);
  const i = tabs.indexOf(tab);
  let next = null;
  if (e.key === "ArrowRight" || e.key === "ArrowDown") next = tabs[(i + 1) % tabs.length];
  else if (e.key === "ArrowLeft" || e.key === "ArrowUp") next = tabs[(i - 1 + tabs.length) % tabs.length];
  else if (e.key === "Home") next = tabs[0];
  else if (e.key === "End") next = tabs[tabs.length - 1];
  if (next) {
    e.preventDefault();
    next.focus();
    next.click();
  }
});

/* North Indian chart, same layout rules as parashar.api.render.render_svg. */
const CHART_MIN_FONT = 12, CHART_MAX_FONT = 15, CHART_PAD = 4, SUFFIX_SCALE = 0.85;
function chartTextW(text, size) {
  let w = 0;
  for (const ch of text) {
    if (ch === " ") w += 0.30;
    else if ("()°′″.:".includes(ch)) w += 0.36;
    else if (ch >= "\\u0900" && ch <= "\\u097f") w += 0.62;
    else w += 0.60;
  }
  return w * size;
}
function chartLineW(item, size) {
  return chartTextW(item[0], size) + (item[1] ? chartTextW(" " + item[1], size * SUFFIX_SCALE) : 0);
}
function polySpanAt(poly, y) {
  const xs = [];
  for (let i = 0; i < poly.length; i++) {
    const [x0, y0] = poly[i], [x1, y1] = poly[(i + 1) % poly.length];
    if (y0 === y1) { if (Math.abs(y - y0) < 1e-9) xs.push(x0, x1); continue; }
    if (Math.min(y0, y1) - 1e-9 <= y && y <= Math.max(y0, y1) + 1e-9) xs.push(x0 + (y - y0) * (x1 - x0) / (y1 - y0));
  }
  return xs.length ? [Math.min(...xs), Math.max(...xs)] : null;
}
function chartLineSlot(poly, y, size, nb) {
  const top = polySpanAt(poly, y - size * 0.6), bot = polySpanAt(poly, y + size * 0.6);
  if (!top || !bot) return null;
  let lo = Math.max(top[0], bot[0]) + CHART_PAD, hi = Math.min(top[1], bot[1]) - CHART_PAD;
  if (hi <= lo) return null;
  const [nx0, ny0, nx1, ny1] = nb;
  if (y + size * 0.6 > ny0 && y - size * 0.6 < ny1 && nx1 > lo && nx0 < hi) {
    const left = [lo, nx0], right = [nx1, hi];
    [lo, hi] = (left[1] - left[0]) >= (right[1] - right[0]) ? left : right;
    if (hi <= lo) return null;
  }
  return [lo, hi];
}
function chartLayout(poly, items) {
  const n = items.length;
  if (!n) return { size: CHART_MAX_FONT, spots: [] };
  const [cx, cy] = polyCentroid(poly);
  const [nx, ny] = numberAnchor(poly);
  const nb = [nx - 11, ny - 9, nx + 11, ny + 9];
  for (let size = CHART_MAX_FONT; size >= CHART_MIN_FONT - 1e-9; size -= 0.5) {
    const lh = size * 1.22;
    for (const cols of [1, 2]) {
      const rows = Math.ceil(n / cols);
      for (const shift of [0, -0.5, 0.5, -1, 1, -1.5, 1.5, -2, 2]) {
        const y0 = cy + shift * lh - (rows - 1) * lh / 2;
        const spots = [];
        let ok = true;
        for (let r = 0; r < rows && ok; r++) {
          const y = y0 + r * lh;
          const slot = chartLineSlot(poly, y, size, nb);
          if (!slot) { ok = false; break; }
          const row = items.slice(r * cols, (r + 1) * cols);
          const cw = (slot[1] - slot[0]) / cols;
          if (row.some(t => chartLineW(t, size) > cw - (cols > 1 ? 4 : 0))) { ok = false; break; }
          if (cols === 1) {
            const half = chartLineW(row[0], size) / 2;
            spots.push([Math.min(Math.max(cx, slot[0] + half), slot[1] - half), y]);
          } else {
            row.forEach((_, c) => spots.push([slot[0] + cw * (c + 0.5), y]));
          }
        }
        if (ok) return { size, spots };
      }
    }
  }
  return null;
}
function buildNorthSvg(cells, kind) {
  const byHouse = {};
  for (const c of cells) byHouse[c.house] = c;
  const info = {};
  for (const p of (DATA?.planets || [])) info[p.id] = p;
  const showDeg = ["D1", "CHANDRA", "CHALIT"].includes(kind);
  const title = T(`${kind} chart`, `${kind} कुंडली`);
  const descParts = [T(`North Indian diamond chart; house ${fmtDigits(1)} at top centre, houses proceed counter-clockwise.`, `उत्तर भारतीय कुंडली; भाव ${fmtDigits(1)} ऊपर मध्य में, भाव वामावर्त क्रम में।`)];
  const body = [];
  for (let h = 1; h <= 12; h++) {
    const poly = HOUSE_POLYGONS[h];
    const pts = poly.map(p => `${p[0]},${p[1]}`).join(" ");
    const cell = byHouse[h] || { house: h, rashi: h, planets: [] };
    body.push(`<polygon data-house="${h}" points="${pts}" fill="none" stroke="currentColor" stroke-width="2"/>`);
    const [nx, ny] = numberAnchor(poly);
    body.push(`<text data-rashi="${h}" x="${nx.toFixed(2)}" y="${ny.toFixed(2)}" font-size="13" font-weight="700" text-anchor="middle" dominant-baseline="central">${fmtDigits(cell.rashi)}</text>`);
    const pls = cell.planets || [];
    let items = pls.map(pid => {
      const p = info[pid] || {};
      const bits = [];
      if (showDeg && pid !== "AS") { const d = shortDeg(p.degree); if (d) bits.push(d); }
      if (p.retrograde) bits.push("(R)");
      if (p.combust) bits.push("(C)");
      return [PLANET_ABBR[LANG][pid] || pid, bits.join(" ")];
    });
    const descNames = pls.map((pid, i) => {
      if (pid === "AS") return T("Lagna", "लग्न");
      const p = info[pid] || {};
      const extra = [];
      if (showDeg) { const d = shortDeg(p.degree); if (d) extra.push(d); }
      if (p.retrograde) extra.push(T("retrograde", "वक्री"));
      if (p.combust) extra.push(T("combust", "अस्त"));
      return planetName(pid) + (extra.length ? " " + extra.join(" ") : "");
    });
    descParts.push(`${T("House", "भाव")} ${fmtDigits(h)} (${T("sign", "राशि")} ${fmtDigits(cell.rashi)}, ${rashiName(cell.rashi)}): ${descNames.length ? descNames.join(", ") : T("empty", "रिक्त")}.`);
    let laid = chartLayout(poly, items);
    if (!laid) {
      items = items.map(([l, s]) => [l, s.split(" ").filter(t => t === "(R)" || t === "(C)").join(" ")]);
      laid = chartLayout(poly, items);
    }
    if (!laid) {
      const [cx, cy] = polyCentroid(poly);
      const lh = 11 * 1.22, rows = Math.ceil(items.length / 2);
      laid = { size: 11, spots: items.map((_, i) => [cx + (items.length > 1 ? ((i % 2) - 0.5) * 44 : 0), cy - (rows - 1) * lh / 2 + Math.floor(i / 2) * lh]) };
    }
    items.forEach(([lbl, suffix], i) => {
      const [x, y] = laid.spots[i];
      const tail = suffix ? ` <tspan class="pmark" font-size="${(laid.size * SUFFIX_SCALE).toFixed(1)}">${esc(suffix)}</tspan>` : "";
      body.push(`<text data-planet="${esc(pls[i])}" x="${x.toFixed(2)}" y="${y.toFixed(2)}" font-size="${laid.size.toFixed(1)}" font-weight="600" text-anchor="middle" dominant-baseline="central">${esc(lbl)}${tail}</text>`);
    });
  }
  return [
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" font-family="Noto Sans Devanagari, sans-serif" role="img" lang="${LANG}" aria-labelledby="chart-svg-title chart-svg-desc">`,
    `<title id="chart-svg-title">${esc(title)}</title>`,
    `<desc id="chart-svg-desc">${esc(descParts.join(" "))}</desc>`,
    ...body,
    "</svg>"
  ].join("");
}

/* Place search combobox (WAI-ARIA APG combobox with listbox popup). */
let PLACE_ACTIVE = -1;
function closePlaces() {
  const box = document.getElementById("place-list");
  box.style.display = "none";
  const inp = document.getElementById("place-q");
  inp.setAttribute("aria-expanded", "false");
  inp.removeAttribute("aria-activedescendant");
  PLACE_ACTIVE = -1;
}
function setPlaceActive(i) {
  const opts = [...document.querySelectorAll("#place-list [role=option]")];
  if (!opts.length) return;
  PLACE_ACTIVE = (i + opts.length) % opts.length;
  opts.forEach((o, j) => {
    const on = j === PLACE_ACTIVE;
    o.classList.toggle("active", on);
    o.setAttribute("aria-selected", String(on));
  });
  const cur = opts[PLACE_ACTIVE];
  document.getElementById("place-q").setAttribute("aria-activedescendant", cur.id);
  cur.scrollIntoView({ block: "nearest" });
}
function placeKey(e) {
  const open = document.getElementById("place-list").style.display !== "none";
  if (e.key === "ArrowDown") { e.preventDefault(); if (open) setPlaceActive(PLACE_ACTIVE + 1); else if (PLACES_CACHE.length) { showPlaces(); setPlaceActive(0); } }
  else if (e.key === "ArrowUp") { e.preventDefault(); if (open) setPlaceActive(PLACE_ACTIVE - 1); }
  else if (e.key === "Enter") { if (open && PLACE_ACTIVE >= 0) { e.preventDefault(); pickPlace(PLACE_ACTIVE); } }
  else if (e.key === "Escape") { if (open) { e.preventDefault(); e.stopPropagation(); closePlaces(); } }
}
function showPlaces() {
  const box = document.getElementById("place-list");
  box.style.display = PLACES_CACHE.length ? "block" : "none";
  document.getElementById("place-q").setAttribute("aria-expanded", String(!!PLACES_CACHE.length));
}

/* Field validation state: aria-invalid + aria-describedby pointing at the error. */
const INVALIDABLE = ["local", "place-q", "lat", "lon", "zone"];
function clearInvalid() {
  for (const id of INVALIDABLE) {
    const el = document.getElementById(id);
    if (!el) continue;
    el.removeAttribute("aria-invalid");
    const d = (el.getAttribute("aria-describedby") || "").split(" ").filter(x => x && x !== "error-box");
    if (d.length) el.setAttribute("aria-describedby", d.join(" ")); else el.removeAttribute("aria-describedby");
  }
}
function markInvalid(id) {
  const el = document.getElementById(id);
  if (!el) return;
  el.setAttribute("aria-invalid", "true");
  const d = (el.getAttribute("aria-describedby") || "").split(" ").filter(Boolean);
  if (!d.includes("error-box")) d.push("error-box");
  el.setAttribute("aria-describedby", d.join(" "));
  if (id === "lat" || id === "lon" || id === "zone") document.getElementById("adv-settings").open = true;
  el.focus();
}

function setMode(m) {
  MODE = m;
  document.body.classList.toggle("mode-standard", m === "standard");
  document.body.classList.toggle("mode-pro", m === "pro");
  document.getElementById("mode-std").classList.toggle("active", m === "standard");
  document.getElementById("mode-pro").classList.toggle("active", m === "pro");
  document.getElementById("mode-std").setAttribute("aria-pressed", String(m === "standard"));
  document.getElementById("mode-pro").setAttribute("aria-pressed", String(m === "pro"));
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
    const ns = lat >= 0 ? T("N", "उ") : T("S", "द");
    const ew = lon >= 0 ? T("E", "पू") : T("W", "प");
    document.getElementById("coord-hint").textContent = `${fmtDigits(Math.abs(lat).toFixed(4))}° ${ns}, ${fmtDigits(Math.abs(lon).toFixed(4))}° ${ew} · ${z}`;
  }
  document.getElementById("tz-hint").textContent = T(`Zone: ${z} · 24h local time`, `समय क्षेत्र: ${z} · २४-घंटे स्थानीय समय`.replace(/२४/, fmtDigits(24)));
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
  if (!localVal) return { field: "local", msg: T("Please enter birth date and time.", "कृपया जन्म तिथि और समय दर्ज करें।") };
  if (_PLACE_UNCONFIRMED) return { field: "place-q", msg: T("Please pick a location from the dropdown list so coordinates match your typed place.", "कृपया सूची में से जन्म स्थान चुनें ताकि सही अक्षांश/देशांतर उपयोग हों।") };
  if (isNaN(lat) || lat < -90 || lat > 90) return { field: "lat", msg: T(`Latitude must be between ${fmtDigits(-90)} and ${fmtDigits(90)}.`, `अक्षांश ${fmtDigits(-90)} से ${fmtDigits(90)} के बीच होना चाहिए।`) };
  if (isNaN(lon) || lon < -180 || lon > 180) return { field: "lon", msg: T(`Longitude must be between ${fmtDigits(-180)} and ${fmtDigits(180)}.`, `देशांतर ${fmtDigits(-180)} से ${fmtDigits(180)} के बीच होना चाहिए।`) };
  if (!zone) return { field: "zone", msg: T("Please enter a valid IANA timezone.", "कृपया समय क्षेत्र (IANA) दर्ज करें।") };
  return null;
}

async function searchPlaces(q) {
  _PLACE_UNCONFIRMED = true;
  const box = document.getElementById("place-list");
  if (_PLACE_TIMER) clearTimeout(_PLACE_TIMER);
  if (!q || q.length < 2) { PLACES_CACHE = []; closePlaces(); return; }
  _PLACE_TIMER = setTimeout(async () => {
    const res = await fetch("/v1/places?q=" + encodeURIComponent(q));
    if (!_PLACE_UNCONFIRMED || document.getElementById("place-q").value !== q) return;
    if (!res.ok) { closePlaces(); return; }
    PLACES_CACHE = await res.json();
    PLACE_ACTIVE = -1;
    box.innerHTML = PLACES_CACHE.map((p, i) =>
      `<div class="place-item" role="option" id="place-opt-${i}" aria-selected="false" onmousedown="event.preventDefault()" onclick="pickPlace(${i})">${esc(p.name)}, ${esc(p.region)} (${esc(p.country)})</div>`
    ).join("");
    document.getElementById("place-q").removeAttribute("aria-activedescendant");
    showPlaces();
    document.getElementById("place-live").textContent = PLACES_CACHE.length
      ? T(`${PLACES_CACHE.length} places found. Use up and down arrows to choose.`, `${fmtDigits(PLACES_CACHE.length)} स्थान मिले। चुनने के लिए ऊपर-नीचे तीर कुंजी दबाएँ।`)
      : T("No places found.", "कोई स्थान नहीं मिला।");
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
  closePlaces();
  document.getElementById("place-q").removeAttribute("aria-invalid");
  document.getElementById("place-live").textContent = T(`Selected ${p.name}, ${p.country}`, `चुना गया: ${p.name}, ${p.country}`);
  updateCoordHint();
  markDirty();
}

function applyLabels() {
  const tr = I18N[LANG];
  document.documentElement.lang = LANG;
  document.title = LANG === "hi" ? "पराशर चक्षु — Parashar Chakshu" : "Parashar Chakshu";
  document.getElementById("app-title").textContent = tr.title;
  document.getElementById("app-subtitle").textContent = tr.subtitle;
  document.getElementById("lbl-birth-hdr").textContent = tr.birthHdr;
  const secP = document.getElementById("lbl-sec-personal");
  if (secP) secP.textContent = tr.secPersonal;
  const secB = document.getElementById("lbl-sec-birth");
  if (secB) secB.textContent = tr.secBirth;
  document.getElementById("lbl-saved-quick").textContent = tr.savedQuick;
  document.getElementById("lbl-place").textContent = tr.place;
  document.getElementById("lbl-local").textContent = tr.local;
  document.getElementById("lbl-lat").textContent = tr.lat;
  document.getElementById("lbl-lon").textContent = tr.lon;
  document.getElementById("lbl-zone").textContent = tr.zone;
  document.getElementById("lbl-ay").textContent = tr.ay;
  document.getElementById("lbl-bhava").textContent = tr.bhava;
  document.getElementById("lbl-node").textContent = tr.node;
  document.getElementById("lbl-year").textContent = tr.year;
  document.getElementById("lbl-fold").textContent = tr.fold;
  document.getElementById("lbl-lmt").textContent = tr.lmt;
  document.getElementById("lbl-name").textContent = tr.name;
  document.getElementById("lbl-gender").textContent = tr.gender;
  document.getElementById("lbl-adv-settings").textContent = tr.advSettings;
  document.getElementById("lbl-id-settings").textContent = tr.idSettings;
  document.getElementById("btn-gen").textContent = tr.gen;
  document.getElementById("btn-save-quick").textContent = tr.saveQuick;
  document.getElementById("btn-pdf").textContent = tr.pdf;
  document.getElementById("btn-print").textContent = tr.print;
  document.getElementById("lbl-inspector-hdr").textContent = tr.inspectorHdr;
  document.getElementById("lbl-chart-table").textContent = tr.chartTable;
  document.getElementById("lbl-planet-summary").textContent = tr.planetSummary;
  document.getElementById("chart-legend").innerHTML = tr.legend;
  const dBtn = document.getElementById("digit-btn");
  dBtn.textContent = DEV_DIGITS ? tr.digitsOn : tr.digitsOff;
  dBtn.setAttribute("aria-pressed", String(DEV_DIGITS));
  const thBtn = document.getElementById("theme-btn");
  if (thBtn) {
    thBtn.textContent = THEME === "dark" ? tr.themeLight : tr.themeDark;
    thBtn.setAttribute("aria-pressed", String(THEME === "dark"));
  }
  document.getElementById("lang-btn").setAttribute("aria-pressed", String(LANG === "hi"));
  document.getElementById("lang-btn").setAttribute("aria-label", tr.langAria);
  if (!DATA) document.getElementById("calc-pill-text").textContent = tr.readyPill;
  document.getElementById("zoom-lbl").textContent = fmtDigits(Math.round(CHART_ZOOM * 100)) + "%";
  applyStaticI18n();
  updateCoordHint();
}

function toggleTheme() {
  THEME = THEME === "dark" ? "light" : "dark";
  if (THEME === "dark") {
    document.documentElement.setAttribute("data-theme", "dark");
  } else {
    document.documentElement.removeAttribute("data-theme");
  }
  localStorage.setItem("parashar_theme", THEME);
  applyLabels();
}

function toggleLang() {
  LANG = LANG === "en" ? "hi" : "en";
  localStorage.setItem("parashar_lang", LANG);
  // Digit style follows the language; the digit button can still override it afterwards.
  DEV_DIGITS = LANG === "hi";
  applyLabels();
  if (DATA) {
    const st = document.getElementById("status");
    if (st.textContent) st.textContent = I18N[LANG].ready;
    const cfg = DATA.manifest.config;
    updateCalcPill("ok", `${I18N[LANG].ready} · ${cfg.ayanamsa} · ${cfg.bhava_system} · DE440s`);
  }
  showLibraryMode();
  refreshQuickSaved();
  if (ACTIVE_MOD === "reports") loadLibrary();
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
  } else {
    updateCoordHint();
  }
}

function showModule(mod, btn) {
  ACTIVE_MOD = mod;
  for (const id of ["dashboard", "kundali", "analysis", "dasha", "predictions", "tools", "workspace", "reports"]) {
    const el = document.getElementById("mod-" + id);
    if (el) el.style.display = id === mod ? "block" : "none";
  }
  markTabActive(btn || document.getElementById("m-" + mod));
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
  markTabActive(btn);
  if (sub === "forecast" && !FORECAST && DATA) loadForecast();
  if (sub === "uncertainty" && !UNCERTAINTY && DATA) loadUncertainty();
  if (["shadbala", "yogas", "ashtakavarga", "jaimini", "yogini"].includes(sub) && !ANALYSIS && DATA) loadAnalysis();
  if (["ashtottari", "chara", "jaimini"].includes(sub) && !MASTER && DATA) loadMaster();
}

async function selectChart(kind, btn) {
  CHART = kind;
  document.getElementById("varga-select").value = "";
  markTabActive(btn || document.getElementById("c-" + kind));
  if (DATA) {
    await ensureSvg(CHART, LANG, DEV_DIGITS);
    renderChart();
  }
}

async function selectVarga(varga) {
  if (!varga) return;
  CHART = varga;
  clearTabSelection(document.querySelector("#mod-kundali [role=tablist]"));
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
  } else if (style === "NORTH" && ["D1", "CHANDRA", "D9", "CHALIT"].includes(CHART)) {
    svgHtml = buildNorthSvg(cells || [], CHART);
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
    svgHtml = style === "NORTH" ? buildNorthSvg(cells, CHART) : buildClientVargaSvg(cells, `${CHART} Chart`);
  }
  document.getElementById("svg-box").innerHTML = svgHtml;
  wireSvgInteractions();

  const rows = (cells || []).map(c => {
    const rName = rashiName(c.rashi);
    const pls = c.planets.length ? c.planets.map(pid => planetName(pid)).join(", ") : "—";
    const aria = T(`House ${c.house}, ${rName}, ${pls}`, `भाव ${fmtDigits(c.house)}, ${rName}, ${pls}`);
    const sel = INSPECTOR_MODE === "bhava" && SELECTED_HOUSE === c.house ? "selected" : "";
    return `<tr class="clickable ${sel}" tabindex="0" aria-label="${esc(aria)}" onclick="inspectHouse(${c.house})" onkeydown="if(event.key==='Enter')inspectHouse(${c.house})"><td>${houseTag("H", c.house)} · ${esc(HOUSE_THEMES[LANG][c.house])}</td><td>${fmtDigits(c.rashi)} (${esc(rName)})</td><td>${esc(pls)}</td></tr>`;
  }).join("");
  document.getElementById("chart-table").innerHTML =
    `<table><thead><tr><th>${LANG === "hi" ? "भाव" : "House"}</th><th>${LANG === "hi" ? "राशि" : "Rashi"}</th><th>${LANG === "hi" ? "ग्रह" : "Bodies"}</th></tr></thead><tbody>${rows}</tbody></table>`;

  const pRows = (DATA.planets || []).map(p => {
    const pName = PLANET_NAMES[LANG][p.id] || p.id;
    const sel = INSPECTOR_MODE === "graha" && SELECTED_PLANET === p.id ? "selected" : "";
    return `<tr class="clickable ${sel}" tabindex="0" onclick="inspectPlanet('${esc(p.id)}')" onkeydown="if(event.key==='Enter')inspectPlanet('${esc(p.id)}')"><td><strong>${esc(pName)}</strong>${LANG === "hi" ? "" : ` (${esc(p.id)})`}</td><td>${esc(rashiName(p.sign))}</td><td>${fmtDeg(p.degree)}</td><td>${esc(nakName(p.nakshatra, p.nakshatra_name))} (${fmtDigits(p.pada)})</td><td>${houseTag("H", p.house_whole)} / ${houseTag("C", p.house_chalit)}</td><td>${statusText(p)}</td></tr>`;
  }).join("");
  document.getElementById("planet-summary-table").innerHTML =
    `<table><thead><tr><th>${LANG === "hi" ? "ग्रह" : "Body"}</th><th>${LANG === "hi" ? "राशि" : "Sign"}</th><th>${LANG === "hi" ? "अंश" : "Deg"}</th><th>${LANG === "hi" ? "नक्षत्र" : "Nakshatra"}</th><th>${LANG === "hi" ? "भाव" : "House"}</th><th>${LANG === "hi" ? "स्थिति" : "Status"}</th></tr></thead><tbody>${pRows}</tbody></table>`;

  const shifts = DATA.chalit_shifts || [];
  document.getElementById("chalit-shifts").innerHTML = shifts.length
    ? `<strong>${LANG === "hi" ? "चलित परिवर्तन:" : "Chalit shifts:"}</strong> ` + shifts.map(s => `${esc(planetName(s.id))}: ${houseTag("H", s.house_whole)}→${houseTag("C", s.house_chalit)}`).join(", ")
    : "";

  const cfg = DATA.manifest.config;
  document.getElementById("manifest-line").textContent =
    `${T("Fingerprint", "पहचान-चिह्न")}: ${DATA.manifest.fingerprint.slice(0, 16)}… | ${T("Ayanamsa", "अयनांश")}: ${cfg.ayanamsa} (${fmtDeg(Number(cfg.ayanamsa_value).toFixed(6))}) | ${T("Bhava", "भाव")}: ${cfg.bhava_system} | DE440s`;
}

/* RIGHT INSPECTOR */
function setInspectorMode(mode) {
  INSPECTOR_MODE = mode;
  syncInspectorButtons();
  renderInspector();
  if (DATA) wireSvgInteractions();
}

function inspectHouse(h) {
  SELECTED_HOUSE = h;
  INSPECTOR_MODE = "bhava";
  syncInspectorButtons();
  document.getElementById("workspace").classList.remove("hide-right");
  renderInspector();
  renderChart();
}

function inspectPlanet(pid) {
  SELECTED_PLANET = pid;
  INSPECTOR_MODE = "graha";
  syncInspectorButtons();
  document.getElementById("workspace").classList.remove("hide-right");
  renderInspector();
  renderChart();
}

function syncInspectorButtons() {
  for (const m of ["bhava", "graha"]) {
    const b = document.getElementById("insp-mode-" + m);
    b.classList.toggle("active", INSPECTOR_MODE === m);
    b.setAttribute("aria-pressed", String(INSPECTOR_MODE === m));
  }
}
function statusText(p) {
  const bits = [];
  if (p.dignity) bits.push(esc(dignityName(p.dignity)));
  if (p.retrograde) bits.push(`(R) <span class="sr-only">${T("retrograde", "वक्री")}</span>`);
  if (p.combust) bits.push(`(C) <span class="sr-only">${T("combust", "अस्त")}</span>`);
  return bits.join(" ") || "—";
}

function renderInspector() {
  const selEl = document.getElementById("inspector-selector");
  const bodyEl = document.getElementById("inspector-body");
  if (INSPECTOR_MODE === "bhava") {
    selEl.innerHTML = `<div class="house-pills">` + Array.from({length: 12}, (_, i) => i + 1).map(h =>
      `<button type="button" class="pill-btn ${SELECTED_HOUSE === h ? "active" : ""}" aria-pressed="${SELECTED_HOUSE === h}" onclick="inspectHouse(${h})">${fmtDigits(h)} · ${esc(HOUSE_THEMES[LANG][h])}</button>`
    ).join("") + `</div>`;
    if (!DATA) { bodyEl.innerHTML = `<p class="muted">${T("Generate a Kundali to inspect houses.", "भाव देखने के लिए कुंडली बनाएँ।")}</p>`; return; }
    const cells = DATA.charts[CHART] || DATA.charts.D1 || [];
    const cell = cells.find(c => c.house === SELECTED_HOUSE) || { house: SELECTED_HOUSE, rashi: 1, planets: [] };
    const rName = rashiName(cell.rashi);
    const lordId = RASHI_LORDS[cell.rashi];
    const lordName = PLANET_NAMES[LANG][lordId] || lordId;
    const chalitPlanets = (DATA.charts.CHALIT || []).find(c => c.house === SELECTED_HOUSE)?.planets || [];
    const sav = ANALYSIS?.ashtakavarga?.sav?.[cell.rashi - 1];
    const occupants = cell.planets.filter(p => p !== "AS").map(p =>
      `<button type="button" class="badge accent" style="width:auto;margin:0;cursor:pointer;" onclick="inspectPlanet('${esc(p)}')">${esc(PLANET_NAMES[LANG][p] || p)}</button>`
    ).join("") || `<span class="muted">${LANG === "hi" ? "रिक्त" : "Empty"}</span>`;
    const fnObj = ANALYSIS?.functional_nature?.[lordId];
    const lordNature = fnNature(fnObj);

    bodyEl.innerHTML = `
      <div style="margin-bottom:10px;">
        <span class="badge accent">${LANG === "hi" ? "भाव" : "House"} ${fmtDigits(SELECTED_HOUSE)}</span>
        <strong>${esc(HOUSE_THEMES[LANG][SELECTED_HOUSE])}</strong>
      </div>
      <div class="kv-list">
        <div class="kv-item"><span class="kv-k">${LANG === "hi" ? "राशि" : "Sign"}</span><span class="kv-v">${fmtDigits(cell.rashi)} · ${esc(rName)}</span></div>
        <div class="kv-item"><span class="kv-k">${LANG === "hi" ? "भावेश (स्वामी)" : "House Lord"}</span><span class="kv-v">${esc(lordName)} (${esc(lordNature)})</span></div>
        <div class="kv-item"><span class="kv-k">${LANG === "hi" ? "स्थित ग्रह (राशि)" : "Occupants (Rashi)"}</span><span class="kv-v">${occupants}</span></div>
        <div class="kv-item"><span class="kv-k">${LANG === "hi" ? "चलित स्थिति" : "Chalit Placement"}</span><span class="kv-v">${chalitPlanets.length ? esc(chalitPlanets.map(planetName).join(", ")) : "—"}</span></div>
        <div class="kv-item"><span class="kv-k">${LANG === "hi" ? "सर्वाष्टकवर्ग (SAV)" : "SAV Bindus"}</span><span class="kv-v">${sav != null ? fmtDigits(sav) + " / " + fmtDigits(56) : (MODE === "pro" ? T("Loading...", "लोड हो रहा है...") : T("Pro Mode", "पेशेवर मोड"))}</span></div>
      </div>
    `;
  } else {
    const pids = ["SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE"];
    selEl.innerHTML = `<div class="planet-pills">` + pids.map(pid =>
      `<button type="button" class="pill-btn ${SELECTED_PLANET === pid ? "active" : ""}" aria-pressed="${SELECTED_PLANET === pid}" aria-label="${esc(planetName(pid))}" onclick="inspectPlanet('${pid}')">${esc(PLANET_ABBR[LANG][pid] || pid)}</button>`
    ).join("") + `</div>`;
    if (!DATA) { bodyEl.innerHTML = `<p class="muted">${T("Generate a Kundali to inspect planets.", "ग्रह देखने के लिए कुंडली बनाएँ।")}</p>`; return; }
    const p = (DATA.planets || []).find(x => x.id === SELECTED_PLANET);
    if (!p) return;
    const pName = PLANET_NAMES[LANG][p.id] || p.id;
    const sb = ANALYSIS?.shadbala?.[p.id];
    const av = ANALYSIS?.avasthas?.[p.id];
    const fnObj = ANALYSIS?.functional_nature?.[p.id];
    const fnText = fnNature(fnObj);
    const avText = av ? [av.baladi, av.jagradadi, av.deeptadi].filter(Boolean).map(v => avasthaName(v)).join(" · ") : "";
    const dispId = RASHI_LORDS[p.sign];
    const dispName = PLANET_NAMES[LANG][dispId] || dispId;
    bodyEl.innerHTML = `
      <div style="margin-bottom:10px;">
        <span class="badge accent">${esc(PLANET_ABBR[LANG][p.id] || p.id)}</span>
        <strong>${esc(pName)}</strong>
        ${p.retrograde ? `<span class="badge warn">${T("Retrograde", "वक्री")} (R)</span>` : ""}
        ${p.combust ? `<span class="badge err">${T("Combust", "अस्त")} (C)</span>` : ""}
      </div>
      <div class="kv-list">
        <div class="kv-item"><span class="kv-k">${LANG === "hi" ? "राशि व अंश" : "Sign & Degree"}</span><span class="kv-v">${esc(rashiName(p.sign))} · ${fmtDeg(p.degree)}</span></div>
        <div class="kv-item"><span class="kv-k">${LANG === "hi" ? "नक्षत्र / चरण" : "Nakshatra / Pada"}</span><span class="kv-v">${esc(nakName(p.nakshatra, p.nakshatra_name))} (${fmtDigits(p.pada)})</span></div>
        <div class="kv-item"><span class="kv-k">${LANG === "hi" ? "भाव (राशि / चलित)" : "House (Rashi / Chalit)"}</span><span class="kv-v">${houseTag("H", p.house_whole)} / ${houseTag("C", p.house_chalit)}</span></div>
        <div class="kv-item"><span class="kv-k">${LANG === "hi" ? "अवस्था / बल" : "Dignity"}</span><span class="kv-v">${esc(dignityName(p.dignity))}</span></div>
        <div class="kv-item"><span class="kv-k">${LANG === "hi" ? "राशि स्वामी" : "Dispositor"}</span><span class="kv-v">${esc(dispName)}</span></div>
        <div class="kv-item"><span class="kv-k">${LANG === "hi" ? "कारकत्व" : "Functional Nature"}</span><span class="kv-v">${esc(fnText)}</span></div>
        ${sb ? `<div class="kv-item"><span class="kv-k">${T("Shadbala", "षड्बल")}</span><span class="kv-v">${fmtDigits(Number(sb.rupas || 0).toFixed(2))} / ${fmtDigits(Number(sb.required_rupas || 0).toFixed(1))} ${T("Rupas", "रूप")}</span></div>` : ""}
        ${avText ? `<div class="kv-item"><span class="kv-k">${T("Avastha", "अवस्था")}</span><span class="kv-v">${esc(avText)}</span></div>` : ""}
      </div>
    `;
  }
}

/* RENDER MODULES */
let computedBirthBody = null;

function dashaReadingHtml(r) {
  if (!r) return "";
  const pdGroups = r.pratyantar?.groups || [];
  const matched = groups => groups.filter(g => g.status === "MATCH");
  const scenario = r.scenario;
  let ownership = "";
  if (scenario) {
    const lords = [...new Set([scenario.md, scenario.ad, scenario.pd])].map(pid => {
      const houses = scenario.lordships[pid] || [];
      return esc(planetName(pid)) + " · " + (houses.length ? houses.map(h => fmtDigits(h)).join(", ") : T("Unknown","अज्ञात"));
    });
    ownership = `<p><b>${esc(rashiName(scenario.lagna))} ${T("Lagna","लग्न")} · ${T("House ownership","भाव स्वामित्व")}</b><br>${lords.join(" &nbsp; | &nbsp; ")}</p>`;
  }
  const rows = [...r.groups, ...pdGroups].flatMap(g => g.conditions.map(c => {
    const label = c.matched === null ? T("Unknown","अज्ञात") : c.matched ? T("Yes","हाँ") : T("No","नहीं");
    const value = Array.isArray(c.value) ? c.value.map(planetName).join(", ") :
      typeof c.value === "number" ? fmtDigits(c.value) :
      typeof c.value === "string" ? planetName(c.value) : "";
    return `<tr><td>${esc(c[LANG])}</td><td>${esc(value || "—")}</td><td>${label}</td><td>${esc(g.id)}</td></tr>`;
  })).join("");
  const blocks = groups => matched(groups).map(g => {
    const direction = g.direction === "SUPPORT" ? T("Favourable","अनुकूल") : T("Caution","सावधानी");
    const reasons = g.conditions.filter(c => c.matched).map(c => c[LANG]).join(", ");
    return `<p><b>${direction} · ${esc(reasons)}</b><br>${esc(g.reading[LANG])}</p>`;
  }).join("");
  const dates = r.periods.map((p,i) =>
    `<div>${["MD","AD","PD"][i]} · ${esc(planetName(p.lord))} · ${fmtDate(p.start_utc)} – ${fmtDate(p.end_utc_exclusive)}</div>`
  ).join("");
  const rules = r.general_rules.map(g => `<p>${esc(g.text[LANG])} <small>${esc(g.id)}</small></p>`).join("");
  return `<div class="rule-card">
    <h3>${T("Dasha reading","दशा फल")} · ${esc(r.title[LANG])}</h3>
    <div class="muted">${dates}</div>
    ${ownership}<p>${esc(r.summary[LANG])}</p>${blocks(r.groups)}
    ${rows ? `<details><summary>${T("Check every condition","सभी शर्तों का मिलान")}</summary>
    <div class="table-wrap"><table><thead><tr><th>${T("Condition","शर्त")}</th><th>${T("Value","मान")}</th><th>${T("Match","मिलान")}</th><th>${T("Group","समूह")}</th></tr></thead><tbody>${rows}</tbody></table></div></details>` : ""}
    ${r.status === "DERIVED_CLASSICAL" ? `<small>${T("Interpretation derived from general principles.","सामान्य सिद्धान्तों से निकली व्याख्या।")}</small>` : ""}
    ${r.source ? `<small>${esc(r.source.title)} · ${T("Unverified excerpt for MD and AD only","असत्यापित अंश, केवल महादशा और अन्तर्दशा के लिए")}</small>` : ""}
    ${matched(pdGroups).length ? `<h4>${T("Pratyantardasha · derived context","प्रत्यन्तर्दशा · सामान्य सिद्धान्तों पर आधारित")}</h4>
    <small>${T("No direct passage for this three-level combination.","इस तीन-स्तरीय दशा क्रम के लिए प्रत्यक्ष ग्रन्थांश उपलब्ध नहीं है।")}</small>${blocks(pdGroups)}` : ""}
    <p><a href="/v1/knowledge/dasha-lagna-matrix?format=csv" download>${T("Download all 8,748 Dasha and Lagna combinations (CSV)","सभी ८,७४८ दशा और लग्न संयोजन डाउनलोड करें (CSV)")}</a></p>
    ${rules ? `<details><summary>${T("General timing rules","सामान्य दशा नियम")}</summary>${rules}</details>` : ""}
    <p class="muted">${T("Traditional interpretation. No change to numerical scores.","पारम्परिक व्याख्या। इससे अंकों में बदलाव नहीं होता।")}</p>
  </div>`;
}

let LAST_MATRIX = null;
let LAST_DASHBOARD = null;

function renderPredictiveMatrixRows() {
  const tbody = document.getElementById("pm-tbody");
  const filterEl = document.getElementById("pm-status-filter");
  if (!tbody || !LAST_MATRIX) return;
  const st = filterEl ? filterEl.value : "MATCH";
  const rows = (LAST_MATRIX.rows || []).filter(r => st === "ALL" || r.status === st).slice(0, 120);
  tbody.innerHTML = rows.map(r =>
    `<tr><td><code>${esc(r.rule_id)}</code></td><td>${esc(r.group)}</td><td>${esc(r.status)}</td><td>${esc(r.direction)}</td><td>${esc((r.domains || []).join(", "))}</td><td>${esc(String(r[LANG] || r.en || "").slice(0, 180))}</td></tr>`
  ).join("") || `<tr><td colspan="6" class="muted">${T("No matching rows for selected filter.","चयनित फ़िल्टर के लिए कोई पंक्ति नहीं।")}</td></tr>`;
}

async function downloadPredictiveMatrixCsv() {
  if (!computedBirthBody) return;
  const res = await fetch("/v1/kundali/predictive-matrix?format=csv", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: computedBirthBody,
  });
  if (!res.ok) return;
  const blob = await res.blob();
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "predictive-matrix.csv";
  a.click();
  URL.revokeObjectURL(a.href);
}

async function loadPredictiveMatrixPanel() {
  const host = document.getElementById("predictive-matrix-panel");
  if (!host || !computedBirthBody) return;
  host.innerHTML = `<div class="muted">${T("Loading Predictive Intelligence Dashboard & Matrix...","भविष्यवाणी डैशबोर्ड व नियम मैट्रिक्स लोड हो रहा है...")}</div>`;
  try {
    const [mRes, dRes] = await Promise.all([
      fetch("/v1/kundali/predictive-matrix", {method:"POST",headers:{"Content-Type":"application/json"},body:computedBirthBody}),
      LAST_DASHBOARD ? Promise.resolve(null) : fetch("/v1/knowledge/predictive-dashboard"),
    ]);
    if (!mRes.ok) throw Error();
    const payload = await mRes.json();
    if (dRes && dRes.ok) LAST_DASHBOARD = await dRes.json();
    LAST_MATRIX = payload.matrix;
    const dj = payload.domain_judgements || {};
    const sum = LAST_MATRIX.summary || {};
    const dash = LAST_DASHBOARD || {};
    const dc = dash.dasha_coverage || {};
    const kb = dash.compiled_kb || {};
    const ver = dash.verification || {};
    const CONF_HI = {
      SUPPORTIVE_EVIDENCE: "सकारात्मक प्रमाण",
      SUPPORTIVE_EVIDENCE_LOW_CAPACITY: "सकारात्मक प्रमाण (अल्प क्षमता)",
      CAUTIONARY_EVIDENCE: "सतर्कता प्रमाण",
      CAUTIONARY_EVIDENCE_LOW_CAPACITY: "सतर्कता प्रमाण (अल्प क्षमता)",
      MIXED_EVIDENCE: "मिश्रित प्रमाण",
      MIXED_EVIDENCE_LOW_CAPACITY: "मिश्रित प्रमाण (अल्प क्षमता)",
      INSUFFICIENT: "पर्याप्त प्रमाण नहीं",
    };
    const confLbl = (c) => LANG === "hi" ? (CONF_HI[c] || String(c || "")) : String(c || "").replaceAll("_", " ");
    const domCards = Object.values(dj.domains || {}).map(d =>
      `<div class="rule-card"><b>${esc((d.label || {})[LANG] || d.domain)}</b> <span class="badge info">${esc(confLbl(d.effective_confidence || d.confidence))}</span><div>${esc((d.reading || {})[LANG] || "")}</div><div class="muted" style="font-size:12px;">+${(d.supporting_evidence||[]).length} / -${(d.opposing_evidence||[]).length} · ${esc(((d.remedy_advisory||{}).practical||{})[LANG] || "")}</div></div>`
    ).join("");
    const evCards = Object.values(payload.bilingual_cards || {}).map(c =>
      `<div class="rule-card"><b>${esc((c.title || {})[LANG] || c.event)}</b><div>${esc((c.summary || {})[LANG] || "")}</div></div>`
    ).join("");
    host.innerHTML = `
      <details open style="margin-bottom:14px;">
        <summary style="cursor:pointer;font-weight:600;">${T("Predictive Intelligence Dashboard & 15-Domain Matrix","भविष्यवाणी बुद्धिमत्ता डैशबोर्ड एवं १५-विषय मैट्रिक्स")}</summary>
        <div class="grid-3" style="margin:10px 0;">
          <div class="rule-card"><b>${T("Knowledge Audited","ज्ञान कोष")}</b><div>${fmtDigits(kb.total_rules ?? "—")} ${T("rules","सूत्र")} · ${fmtDigits(ver.sme_approved_scoring_rules || 0)} SME-verified</div></div>
          <div class="rule-card"><b>${T("Dasha Coverage","दशा कवरेज")}</b><div>${fmtDigits(dc.md_ad_with_conditions ?? "—")}/81 MD–AD · ${fmtDigits(dc.md_ad_pd_combinations ?? "—")} PD</div></div>
          <div class="rule-card"><b>${T("Live Chart Matrix","सक्रिय कुंडली मैट्रिक्स")}</b><div>${fmtDigits(sum.matched || 0)} ${T("matched","मिलान")} / ${fmtDigits(sum.total_evaluated || 0)} · ${fmtDigits((sum.conflicting_domains || []).length)} ${T("conflicts","विरोधाभास")}</div></div>
        </div>
        <details style="margin:10px 0;">
          <summary style="cursor:pointer;">${T("15-Domain Bilingual Judgement","१५ जीवन विषयों का सप्रमाण फलादेश")} (${fmtDigits(dj.domain_count ?? "—")})</summary>
          <div style="margin-top:8px;">${domCards}</div>
        </details>
        ${evCards ? `<details style="margin:10px 0;"><summary style="cursor:pointer;">${T("20-Event Unified Timing Synthesis","२० प्रमुख घटनाओं का समन्वित फलादेश")} (${fmtDigits(Object.keys(payload.bilingual_cards || {}).length)})</summary><div style="margin-top:8px;">${evCards}</div></details>` : ""}
        <div style="display:flex;gap:8px;align-items:center;margin:8px 0;">
          <label for="pm-status-filter">${T("Matrix Filter:","फ़िल्टर:")}</label>
          <select id="pm-status-filter" onchange="renderPredictiveMatrixRows()">
            <option value="MATCH" selected>MATCH (${fmtDigits(sum.matched || 0)})</option>
            <option value="UNKNOWN">UNKNOWN (${fmtDigits(sum.unknown || 0)})</option>
            <option value="NO_MATCH">NO_MATCH (${fmtDigits(sum.no_match || 0)})</option>
            <option value="ALL">ALL (${fmtDigits(sum.total_evaluated || 0)})</option>
          </select>
          <button class="tab" type="button" onclick="downloadPredictiveMatrixCsv()">${T("Export CSV","CSV डाउनलोड")}</button>
        </div>
        <div style="overflow:auto;max-height:320px;">
          <table><thead><tr><th>Rule</th><th>Group</th><th>Status</th><th>Direction</th><th>Domains</th><th>Reading</th></tr></thead><tbody id="pm-tbody"></tbody></table>
        </div>
      </details>`;
    renderPredictiveMatrixRows();
  } catch (err) {
    console.error("Matrix display failed", err);
    host.textContent = T("Matrix unavailable", "नियम तालिका उपलब्ध नहीं है");
  }
}

async function readDashaPeriod(start, end) {
  const output = document.getElementById("selected-period-reading");
  if (!computedBirthBody || !output) return;
  const from = Math.max(Date.parse(start), Date.parse(DATA.manifest.time.utc));
  const until = Date.parse(end);
  const instant = new Date((from + until) / 2).toISOString();
  output.dataset.instant = instant;
  output.textContent = I18N[LANG].computing;
  try {
    const response = await fetch("/v1/kundali/dasha-reading?as_of_utc=" + encodeURIComponent(instant),
      {method:"POST",headers:{"Content-Type":"application/json"},body:computedBirthBody});
    if (!response.ok) throw Error();
    const reading = await response.json();
    if (output.dataset.instant !== instant || !output.isConnected) return;
    output.innerHTML = dashaReadingHtml(reading);
    output.scrollIntoView({block:"nearest"});
  } catch {
    if (output.dataset.instant === instant) output.textContent = T("Reading unavailable for this period.","इस अवधि का फलादेश उपलब्ध नहीं है।");
  }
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
    `<tr class="clickable ${i === SELECTED_MD ? "selected" : ""}" tabindex="0" onclick="SELECTED_MD=${i};SELECTED_AD=0;renderDasha()" onkeydown="if(event.key==='Enter'){SELECTED_MD=${i};SELECTED_AD=0;renderDasha()}"><td><b>${esc(planetName(r.lords[0]))}</b></td><td>${fmtDate(r.start)}</td><td>${fmtDate(r.end)}</td></tr>`
  ).join("");
  const adRows = ads.map((r, i) =>
    `<tr class="clickable ${i === SELECTED_AD ? "selected" : ""}" tabindex="0" onclick="SELECTED_AD=${i};renderDasha()" onkeydown="if(event.key==='Enter'){SELECTED_AD=${i};renderDasha()}"><td>${esc(r.lords.map(planetName).join(" / "))}</td><td>${fmtDate(r.start)}</td><td>${fmtDate(r.end)}</td></tr>`
  ).join("");
  const pdRows = pds.map(r =>
    `<tr><td>${esc(r.lords.map(planetName).join(" / "))}</td><td>${fmtDate(r.start)}</td><td>${fmtDate(r.end)}</td><td>${Date.parse(r.end) > Date.parse(DATA.manifest.time.utc) ? `<button class="tab" type="button" data-start="${esc(r.start)}" data-end="${esc(r.end)}" onclick="readDashaPeriod(this.dataset.start,this.dataset.end)">${T("Read","फल देखें")}</button>` : "—"}</td></tr>`
  ).join("");

  const ganttBars = mds.slice(0, 9).map((r, i) => {
    const activeCls = i === SELECTED_MD ? "background:var(--accent);color:#fff;" : "background:var(--panel-2,#f1f5f9);color:var(--ink);";
    return `<button type="button" aria-pressed="${i === SELECTED_MD}" aria-label="${esc(planetName(r.lords[0]))} ${fmtDigits(r.start.slice(0, 4))}–${fmtDigits(r.end.slice(0, 4))}" onclick="SELECTED_MD=${i};SELECTED_AD=0;renderDasha()" style="flex:1;min-width:68px;padding:6px 4px;border:1px solid var(--border);border-radius:6px;cursor:pointer;font-size:11px;${activeCls}"><b>${esc(PLANET_ABBR[LANG][r.lords[0]] || r.lords[0])}</b><br/>${fmtDigits(r.start.slice(0, 4))}–${fmtDigits(r.end.slice(0, 4))}</button>`;
  }).join("");

  document.getElementById("sub-dasha-vimshottari").innerHTML =
    `<h3>${T("Vimshottari Mahadasha", "विंशोत्तरी महादशा")} (${esc(planetName(DATA.dasha.birth_lord))}, ${T("balance", "शेष")} ${fmtBalance(DATA.dasha.balance_years)})</h3>` +
    `<div style="display:flex;gap:4px;flex-wrap:wrap;margin:8px 0 12px;">${ganttBars}</div>` +
    `<p class="muted">${T("Click any timeline bar or Mahadasha row to drill down.", "विवरण के लिए किसी समय-पट्टी या महादशा पंक्ति पर क्लिक करें।")}</p>` +
    `<div class="table-wrap"><table><thead><tr><th>${T("Lord", "स्वामी")}</th><th>${T("Start", "आरंभ")}</th><th>${T("End", "समाप्ति")}</th></tr></thead><tbody>${mdRows}</tbody></table></div>` +
    (ads.length ? `<div class="dasha-sub"><h4>${T("Antardasha", "अंतर्दशा")} <span lang="en" class="sr-only">Antardasha</span> (${esc(planetName(md.lords[0]))})</h4><div class="table-wrap"><table><thead><tr><th>${T("Lords", "स्वामी")}</th><th>${T("Start", "आरंभ")}</th><th>${T("End", "समाप्ति")}</th></tr></thead><tbody>${adRows}</tbody></table></div></div>` : "") +
    (pds.length ? `<div class="dasha-sub"><h4>${T("Pratyantardasha", "प्रत्यंतर्दशा")} <span lang="en" class="sr-only">Pratyantardasha</span> (${esc(ad.lords.map(planetName).join(" / "))})</h4><div class="table-wrap"><table><thead><tr><th>${T("Lords", "स्वामी")}</th><th>${T("Start", "आरंभ")}</th><th>${T("End", "समाप्ति")}</th><th>${T("Reading","फलादेश")}</th></tr></thead><tbody>${pdRows}</tbody></table></div><div id="selected-period-reading" aria-live="polite"></div></div>` : "");
}

function renderAnalysis() {
  if (!DATA) return;
  const nc = DATA.name_check
    ? `<p><span class="badge ${DATA.name_check.matches ? "ok" : "warn"}">${DATA.name_check.matches ? T("Name matches Naam-akshar", "नाम नामाक्षर से मेल खाता है") : T("Name differs from Naam-akshar", "नाम नामाक्षर से भिन्न है")}</span> (${esc(DATA.name_check.expected_syllable[LANG])})</p>`
    : "";
  const pRows = DATA.planets.map(p =>
    `<tr class="clickable" tabindex="0" onclick="inspectPlanet('${esc(p.id)}')" onkeydown="if(event.key==='Enter')inspectPlanet('${esc(p.id)}')"><td><b>${esc(planetName(p.id))}</b></td><td>${esc(rashiName(p.sign))}</td><td>${fmtDeg(p.degree)}</td><td>${esc(nakName(p.nakshatra, p.nakshatra_name))} (${fmtDigits(p.pada)})</td><td>${houseTag("H", p.house_whole)} / ${houseTag("C", p.house_chalit)}</td><td>${statusText(p)}</td></tr>`
  ).join("");
  document.getElementById("sub-analysis-graha").innerHTML =
    nc + `<div class="table-wrap"><table><thead><tr><th>${T("Body", "ग्रह")}</th><th>${T("Sign", "राशि")}</th><th>${T("Deg", "अंश")}</th><th>${T("Nakshatra", "नक्षत्र")}</th><th>${T("House", "भाव")}</th><th>${T("Status", "स्थिति")}</th></tr></thead><tbody>${pRows}</tbody></table></div>`;

  const bhavaRows = (DATA.charts.D1 || []).map(c =>
    `<tr class="clickable" tabindex="0" onclick="inspectHouse(${c.house})" onkeydown="if(event.key==='Enter')inspectHouse(${c.house})"><td>${houseTag("H", c.house)} · ${esc(HOUSE_THEMES[LANG][c.house])}</td><td>${esc(rashiName(c.rashi))}</td><td>${esc(planetName(RASHI_LORDS[c.rashi]))}</td><td>${esc(c.planets.map(planetName).join(", ") || "—")}</td></tr>`
  ).join("");
  document.getElementById("sub-analysis-bhava").innerHTML =
    `<div class="table-wrap"><table><thead><tr><th>${T("House", "भाव")}</th><th>${T("Sign", "राशि")}</th><th>${T("Lord", "स्वामी")}</th><th>${T("Occupants", "स्थित ग्रह")}</th></tr></thead><tbody>${bhavaRows}</tbody></table></div>`;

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
    `<div class="rule-card"><b>${T("Vara", "वार")}:</b> ${esc(pan.vara.name[LANG])} · <b>${T("Tithi", "तिथि")}:</b> ${esc(pan.tithi.name[LANG])} · <b>${T("Nakshatra", "नक्षत्र")}:</b> ${esc(pan.nakshatra.name[LANG])} · <b>${T("Yoga", "योग")}:</b> ${esc(pan.yoga.name[LANG])} · <b>${T("Karana", "करण")}:</b> ${esc(pan.karana.name[LANG])} · <b>${T("Naam Akshar", "नामाक्षर")}:</b> ${esc(DATA.naam_akshar[LANG])}</div>` +
    `<div class="table-wrap" style="margin-bottom:12px;"><table><tbody>` +
    `<tr><th>${LANG === "hi" ? "इष्टकाल (घटी:पल:विघटी)" : "Ishta Kala (G:P:V)"}</th><td><code>${fmtDigits(ikTxt)}</code></td><th>${LANG === "hi" ? "भयात् (घटी:पल:विघटी)" : "Bhayat (G:P:V)"}</th><td><code>${fmtDigits(bhayatTxt)}</code></td></tr>` +
    `<tr><th>${LANG === "hi" ? "भभोग (घटी:पल:विघटी)" : "Bhabhog (G:P:V)"}</th><td><code>${fmtDigits(bhabhogTxt)}</code></td><th>${LANG === "hi" ? "भोग्य (घटी:पल:विघटी)" : "Bhogya (G:P:V)"}</th><td><code>${fmtDigits(bhogyaTxt)}</code></td></tr>` +
    `<tr><th>${LANG === "hi" ? "नक्षत्र भुक्त / शेष" : "Nakshatra Elapsed / Rem."}</th><td>${fmtDigits(nakEl)} (${fmtDigits(nakPct)}%) / ${fmtDigits(nakRem)}</td><th>${LANG === "hi" ? "तिथि भुक्त / शेष" : "Tithi Elapsed / Rem."}</th><td>${fmtDigits(titEl)} (${fmtDigits(titPct)}%) / ${fmtDigits(titRem)}</td></tr>` +
    `</tbody></table></div>` +
    `<div class="table-wrap"><table><tbody>` +
    `<tr><th>${T("Rashi", "राशि")}</th><td>${esc(av.rashi[LANG])}</td><th>${T("Lord", "स्वामी")}</th><td>${esc(av.rashi_lord[LANG])}</td></tr>` +
    `<tr><th>${T("Varna", "वर्ण")}</th><td>${esc(av.varna[LANG])}</td><th>${T("Vashya", "वश्य")}</th><td>${esc(av.vashya[LANG])}</td></tr>` +
    `<tr><th>${T("Yoni", "योनि")}</th><td>${esc(av.yoni[LANG])}</td><th>${T("Gana", "गण")}</th><td>${esc(av.gana[LANG])}</td></tr>` +
    `<tr><th>${T("Nadi", "नाड़ी")}</th><td>${esc(av.nadi[LANG])}</td><th>${T("Tatva", "तत्व")}</th><td>${esc(av.tatva[LANG])}</td></tr>` +
    `<tr><th>${T("Paya", "पाया")}</th><td>${esc(av.paya[LANG])}</td><th>${T("Yunja", "युंजा")}</th><td>${esc(av.yunja[LANG])}</td></tr>` +
    `</tbody></table></div>`;

  if (ANALYSIS) {
    const sbRows = Object.entries(ANALYSIS.shadbala || {}).map(([pid, s]) =>
      `<tr><td><b>${esc(PLANET_NAMES[LANG][pid] || pid)}</b></td><td>${fmtDigits(Number(s.total_rupas || s.rupas || 0).toFixed(2))}</td><td>${fmtDigits(Number(s.sthana || 0).toFixed(1))}</td><td>${fmtDigits(Number(s.dig || 0).toFixed(1))}</td><td>${fmtDigits(Number(s.kala || 0).toFixed(1))}</td><td>${fmtDigits(Number(s.cheshta || 0).toFixed(1))}</td></tr>`
    ).join("");
    document.getElementById("sub-analysis-shadbala").innerHTML =
      `<h3>${esc(t("shadbalaTitle"))}</h3><div class="table-wrap"><table><thead><tr><th>${esc(t("thGraha"))}</th><th>${esc(t("thTotalRupas"))}</th><th>${esc(t("thSthana"))}</th><th>${esc(t("thDig"))}</th><th>${esc(t("thKala"))}</th><th>${esc(t("thCheshta"))}</th></tr></thead><tbody>${sbRows}</tbody></table></div>`;

    const yList = Array.isArray(ANALYSIS.yogas) ? ANALYSIS.yogas : [];
    const yCards = yList.map(y => {
      const yName = typeof y.name === "object" ? (y.name?.[LANG] || y.name?.en || y.id) : (y.name || y.id || "");
      const yPls = Array.isArray(y.planets) ? y.planets.map(pid => PLANET_NAMES[LANG][pid] || pid).join(", ") : "";
      return `<div class="rule-card"><span class="badge ok">${T("Yoga", "योग")}</span> <strong>${esc(yName)}</strong>${yPls ? ` <span class="muted">(${esc(yPls)})</span>` : ""}</div>`;
    }).join("") || `<p class="muted">${esc(t("noYogasMsg"))}</p>`;

    const dObj = ANALYSIS.doshas || {};
    const m = dObj.manglik || {};
    const dCards = [
      `<div class="rule-card"><span class="badge ${m.present ? "warn" : "ok"}">${T("Manglik", "मांगलिक")}</span> ${m.present ? (m.cancelled ? T("Present (Cancelled)", "उपस्थित (निरस्त)") : T("Present", "उपस्थित")) : T("Not Present", "अनुपस्थित")} <span class="muted">(${T("Lagna", "लग्न")}: ${m.from_lagna ? T("Yes", "हाँ") : T("No", "नहीं")}, ${T("Moon", "चंद्र")}: ${m.from_moon ? T("Yes", "हाँ") : T("No", "नहीं")})</span></div>`,
      `<div class="rule-card"><span class="badge ${dObj.kaal_sarpa ? "warn" : "ok"}">${T("Kaal Sarpa", "कालसर्प")}</span> ${dObj.kaal_sarpa ? T("Present", "उपस्थित") : T("Not Present", "अनुपस्थित")}</div>`,
      `<div class="rule-card"><span class="badge ${(dObj.graha_yuddha || []).length ? "warn" : "ok"}">${T("Graha Yuddha", "ग्रह युद्ध")}</span> ${(dObj.graha_yuddha || []).length ? esc(JSON.stringify(dObj.graha_yuddha)) : T("None", "कोई नहीं")}</div>`
    ].join("");
    document.getElementById("sub-analysis-yogas").innerHTML = `<h3>${esc(t("yogasTitle"))}</h3>${yCards}<h3>${esc(t("doshasTitle"))}</h3>${dCards}`;

    const sav = ANALYSIS.ashtakavarga?.sav || [];
    const savRow = sav.map((v, i) => `<td><b>${fmtDigits(i + 1)}</b> (${esc(RASHI_NAMES[LANG][i + 1])}): ${fmtDigits(v)}</td>`).join("");
    document.getElementById("sub-analysis-ashtakavarga").innerHTML =
      `<h3>${esc(t("savTitle"))}</h3><div class="table-wrap"><table><tbody><tr>${savRow.slice(0, savRow.length / 2)}</tr></tbody></table></div>` +
      `<div style="display:grid; grid-template-columns:repeat(auto-fill,minmax(130px,1fr)); gap:8px;">` +
      sav.map((v, i) => `<div class="rule-card" style="margin:0;"><b>${esc(RASHI_NAMES[LANG][i + 1])}</b><div style="font-size:18px;font-weight:700;color:var(--accent);">${fmtDigits(v)}</div></div>`).join("") +
      `</div>`;

    const j = ANALYSIS.jaimini || {};
    const ckRows = (j.chara_karakas || []).map(k =>
      `<tr><td><b>${esc(k.karaka)}</b></td><td>${esc(PLANET_NAMES[LANG][k.planet] || k.planet)}</td><td>${fmtDeg(k.deg_in_sign ?? k.degree ?? "")}</td></tr>`
    ).join("");
    document.getElementById("sub-analysis-jaimini").innerHTML =
      `<h3>${esc(t("charaKarakasTitle"))}</h3><div class="table-wrap"><table><thead><tr><th>${esc(t("thKaraka"))}</th><th>${esc(t("thPlanet"))}</th><th>${esc(t("thDeg"))}</th></tr></thead><tbody>${ckRows}</tbody></table></div>` +
      (j.arudha_lagna ? `<p class="muted" style="margin-top:8px;">${T("Arudha Lagna", "आरूढ़ लग्न")}: ${esc(rashiName(j.arudha_lagna))} | ${T("Upapada", "उपपद")}: ${esc(rashiName(j.upapada_lagna))}</p>` : "");

    const pm = ANALYSIS.panchadha_maitri || {};
    const g7 = ["SU", "MO", "MA", "ME", "JU", "VE", "SA"];
    if (Object.keys(pm).length) {
      const pmHdr = g7.map(g => `<th>${esc(PLANET_ABBR[LANG][g] || g)}</th>`).join("");
      const pmRows = g7.map(g1 =>
        `<tr><td><b>${esc(PLANET_ABBR[LANG][g1] || g1)}</b></td>` +
        g7.map(g2 => `<td>${g1 === g2 ? "—" : esc(relationName(pm[g1]?.[g2]) || "—")}</td>`).join("") +
        `</tr>`
      ).join("");
      const mEl = document.getElementById("sub-analysis-maitri");
      if (mEl) mEl.innerHTML = `<h3>${esc(t("maitriTitle"))}</h3><div class="table-wrap"><table><thead><tr><th></th>${pmHdr}</tr></thead><tbody>${pmRows}</tbody></table></div>`;
    }

    const yog = ANALYSIS.yogini_dasha?.periods || ANALYSIS.yogini_dasha || [];
    const yogRows = (Array.isArray(yog) ? yog.slice(0, 16) : []).map(r =>
      `<tr><td><b>${esc(LANG === "hi" ? (YOGINI_HI[r.yogini] || r.yogini || planetName(r.lord) || "") : (r.yogini || r.lord || ""))}</b></td><td>${fmtDigits(String(r.start || "").slice(0, 10))}</td><td>${fmtDigits(String(r.end || "").slice(0, 10))}</td></tr>`
    ).join("");
    document.getElementById("sub-dasha-yogini").innerHTML =
      `<h3>${esc(t("yoginiTitle"))}</h3><div class="table-wrap"><table><thead><tr><th>${esc(t("thYogini"))}</th><th>${esc(t("thStart"))}</th><th>${esc(t("thEnd"))}</th></tr></thead><tbody>${yogRows}</tbody></table></div>`;
  }

  if (MASTER) {
    const ch = MASTER.jaimini?.chara_dasha || [];
    const chRows = (Array.isArray(ch) ? ch.slice(0, 16) : []).map(r =>
      `<tr><td><b>${esc(RASHI_NAMES[LANG][r.sign] || r.sign)}</b></td><td>${fmtDigits(String(r.start || "").slice(0, 10))}</td><td>${fmtDigits(String(r.end || "").slice(0, 10))}</td></tr>`
    ).join("");
    document.getElementById("sub-dasha-chara").innerHTML =
      `<h3>${esc(t("charaDashaTitle"))}</h3><div class="table-wrap"><table><thead><tr><th>${esc(t("thRashi"))}</th><th>${esc(t("thStart"))}</th><th>${esc(t("thEnd"))}</th></tr></thead><tbody>${chRows}</tbody></table></div>`;
    const ash = MASTER.ashtottari_dasha?.periods || MASTER.ashtottari_dasha || [];
    const ashRows = (Array.isArray(ash) ? ash.slice(0, 12) : []).map(r =>
      `<tr><td><b>${esc(planetName(r.lord || ""))}</b></td><td>${fmtDigits(String(r.start || "").slice(0, 10))}</td><td>${fmtDigits(String(r.end || "").slice(0, 10))}</td></tr>`
    ).join("");
    const trib = MASTER.tribhagi_dasha || [];
    const tribRows = (Array.isArray(trib) ? trib.slice(0, 9) : []).map(r =>
      `<tr><td><b>${esc(PLANET_NAMES[LANG][r.lord] || r.lord)}</b></td><td>${fmtDigits(r.years)} ${T("y", "वर्ष")}</td><td>${fmtDigits(String(r.start || "").slice(0, 10))}</td><td>${fmtDigits(String(r.end || "").slice(0, 10))}</td></tr>`
    ).join("");
    document.getElementById("sub-dasha-ashtottari").innerHTML =
      `<h3>${esc(t("ashtottariTitle"))}</h3><div class="table-wrap"><table><thead><tr><th>${esc(t("thLord"))}</th><th>${esc(t("thStart"))}</th><th>${esc(t("thEnd"))}</th></tr></thead><tbody>${ashRows}</tbody></table></div>` +
      (tribRows ? `<h3 style="margin-top:14px;">${esc(t("tribhagiTitle"))}</h3><div class="table-wrap"><table><thead><tr><th>${esc(t("thLord"))}</th><th>${esc(t("thYears"))}</th><th>${esc(t("thStart"))}</th><th>${esc(t("thEnd"))}</th></tr></thead><tbody>${tribRows}</tbody></table></div>` : "");

    const kp = MASTER.kp || {};
    const kpEl = document.getElementById("sub-analysis-kp");
    if (kpEl && (kp.planets || kp.cusps)) {
      const kpPRows = (kp.planets || []).map(r =>
        `<tr><td><b>${esc(PLANET_NAMES[LANG][r.id] || r.id)}</b></td><td>${fmtDeg(r.longitude)}</td><td>${esc(planetName(r.sign_lord))}</td><td>${esc(planetName(r.star_lord))}</td><td>${esc(planetName(r.sub_lord))}</td><td>${esc(planetName(r.sub_sub_lord))}</td></tr>`
      ).join("");
      const kpCRows = (kp.cusps || []).map(r =>
        `<tr><td><b>${houseTag("H", r.house)}</b></td><td>${esc(planetName(r.sign_lord))} / ${esc(planetName(r.star_lord))} / ${esc(planetName(r.sub_lord))}</td><td>${esc((kp.significators?.[r.house] || []).map(planetName).join(", "))}</td></tr>`
      ).join("");
      kpEl.innerHTML =
        `<h3>KP Planetary Star / Sub / Sub-Sub Lords (KPLONG)</h3><div class="table-wrap"><table><thead><tr><th>${T("Body", "ग्रह")}</th><th>${T("Lon", "भोगांश")}</th><th>${T("SL", "रा.स्वा.")}</th><th>${T("NL", "न.स्वा.")}</th><th>${T("Sub", "उप")}</th><th>${T("SS", "उप-उप")}</th></tr></thead><tbody>${kpPRows}</tbody></table></div>` +
        `<h3 style="margin-top:14px;">KP Cuspal Sub-Lords &amp; 4-Step Significators (KPSIGN)</h3><div class="table-wrap"><table><thead><tr><th>Cusp</th><th>${T("SL / NL / Sub", "रा.स्वा. / न.स्वा. / उप")}</th><th>Significators</th></tr></thead><tbody>${kpCRows}</tbody></table></div>`;
    }
    const ex = MASTER.jaimini?.extended_special_lagnas || {};
    const avMap = MASTER.avasthas || {};
    const avRows = Object.entries(avMap).map(([pid, av]) =>
      `<tr><td><b>${esc(PLANET_NAMES[LANG][pid] || pid)}</b></td><td>${esc(avasthaName(av.baladi))}</td><td>${esc(avasthaName(av.jagradadi))}</td><td>${esc(avasthaName(av.deeptadi))}</td><td>${esc(avasthaName(av.lajjitadi) || "-")}</td><td>${esc(avasthaName(av.shayanadi) || "-")}</td></tr>`
    ).join("");
    const up17 = MASTER.upagrahas_17 || {};
    const upHtml = Object.entries(up17).map(([n, v]) => `<span class="badge">${esc(n)}: ${esc(RASHI_NAMES[LANG][v.sign] || v.sign)}</span>`).join(" ");
    const jEl = document.getElementById("sub-analysis-jaimini");
    if (jEl && (Object.keys(ex).length || avRows)) {
      jEl.innerHTML +=
        `<p class="muted" style="margin-top:8px;">${T("Indu Lagna", "इंदु लग्न")}: ${esc(RASHI_NAMES[LANG][ex.indu_lagna_sign] || ex.indu_lagna_sign || "-")} · ${T("Bhava Lagna", "भाव लग्न")}: ${esc(RASHI_NAMES[LANG][ex.bhava_lagna_sign] || ex.bhava_lagna_sign || "-")} · ${T("Sree Lagna", "श्री लग्न")}: ${esc(RASHI_NAMES[LANG][ex.sree_lagna_sign] || ex.sree_lagna_sign || "-")}</p>` +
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
      `<div style="display:flex;justify-content:space-between;"><b>${esc(d.title?.[LANG] || d.domain)}</b><span><b>${fmtDigits(sc)}/${fmtDigits(100)}</b></span></div>` +
      `<div style="height:8px;background:#e2e8f0;border-radius:4px;margin-top:6px;overflow:hidden;"><div style="width:${Math.min(100, sc)}%;height:100%;background:var(--accent);"></div></div>` +
      `<div class="muted" style="font-size:11px;margin-top:4px;">${esc(d.outlook?.[LANG] || "")}</div></div>`;
  }).join("");
  el.innerHTML =
    `<div class="card"><h3>${LANG === "hi" ? "कुंडली एवं भविष्यवाणी डैशबोर्ड" : "Executive Horoscope & Predictive Dashboard"}</h3>` +
    `<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px;margin:10px 0;">` +
    `<div class="rule-card" style="margin:0;"><span class="muted">${T("Lagna", "लग्न")}</span><div><b>${esc(rashiName(DATA.lagna.sign))}</b> (${fmtDeg(DATA.lagna.degree)})</div></div>` +
    `<div class="rule-card" style="margin:0;"><span class="muted">${T("Moon &amp; Nakshatra", "चंद्र एवं नक्षत्र")}</span><div><b>${esc(rashiName(mo.sign))}</b> · ${esc(nakName(mo.nakshatra, mo.nakshatra_name))}</div></div>` +
    `<div class="rule-card" style="margin:0;"><span class="muted">${T("Birth Dasha", "जन्म दशा")}</span><div><b>${esc(planetName(DATA.dasha.birth_lord))}</b> (${T("balance", "शेष")} ${fmtBalance(DATA.dasha.balance_years)})</div></div>` +
    `<div class="rule-card" style="margin:0;"><span class="muted">${T("Engine", "गणना इंजन")}</span><div><b>${esc(DATA.manifest?.config?.ayanamsa || "LAHIRI")}</b> · DE440s</div></div>` +
    `</div>` +
    `<div style="display:flex;gap:8px;flex-wrap:wrap;margin:10px 0;">` +
    `<button type="button" style="width:auto;" onclick="document.getElementById('m-kundali').click(); selectChart('SUDARSHAN', document.getElementById('c-SUDARSHAN'))">${T("Sudarshan Chakra", "सुदर्शन चक्र")}</button>` +
    `<button type="button" class="secondary" style="width:auto;" onclick="document.getElementById('m-predictions').click()">${T("AI Astrologer &amp; Evidence", "AI ज्योतिषी एवं साक्ष्य")}</button>` +
    `<button type="button" class="secondary" style="width:auto;" onclick="document.getElementById('m-tools').click()">${T("Varshaphal &amp; 36 Sahams", `वर्षफल एवं ${fmtDigits(36)} सहम`)}</button>` +
    `<button type="button" class="secondary" style="width:auto;" onclick="document.getElementById('m-workspace').click()">${T("Client CRM &amp; Research Lab", "ग्राहक प्रबंधन एवं अनुसंधान प्रयोगशाला")}</button>` +
    `</div>` +
    (doms ? `<h4 style="margin-top:12px;">${T("Domain P/C/A/T Overview", "जीवन क्षेत्र P/C/A/T सारांश")}</h4><div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px;">${doms}</div>` : "") +
    `</div>`;
}

function renderAll() {
  const panel = document.getElementById("candidate-research");
  const research = PRED?.candidate_research;
  panel.hidden = !research;
  panel.textContent = research ? T("Research only • Unverified • Excluded from scores • Matching rules ", "केवल शोध हेतु • अप्रमाणित • अंकों पर प्रभाव नहीं • मेल खाते नियम ") + research.matched_count + " / " + research.total_rules_loaded : "";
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
      `<p class="muted">${T("Mode", "मोड")}: ${esc(UNCERTAINTY.mode)} | ${T("Window", "सीमा")}: ±${fmtDigits(UNCERTAINTY.window_minutes)} ${T("min", "मिनट")}</p>` +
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
      ? `<h3 style="margin-top:16px;">${esc(t("domainTableTitle"))}</h3>` +
        `<div class="table-wrap"><table><thead><tr><th>${esc(t("thDomain"))}</th><th>${esc(t("thNatal"))}</th><th>${esc(t("thTiming"))}</th><th>${esc(t("thPolarity"))}</th><th>${esc(t("thScore"))}</th><th>${esc(t("thOutlook"))}</th></tr></thead><tbody>` +
        PRED.domains.map(d =>
          `<tr><td>${esc(d.title[LANG])}</td><td>${fmtDigits(d.natal_score ?? Math.round((d.natal_index || 0)))}</td><td>${fmtDigits(d.timing_activation_score != null ? d.timing_activation_score : "—")}</td><td><span class="badge ${d.timing_polarity === "SUPPORTIVE" ? "ok" : (d.timing_polarity === "CAUTIOUS" ? "warn" : "info")}">${esc(d.timing_polarity || "—")}</span></td><td><strong>${fmtDigits(d.score)}/${fmtDigits(100)}</strong></td><td>${esc(d.outlook[LANG])}</td></tr>`
        ).join("") + `</tbody></table></div>`
      : "";
    const synHtml = (PRED.synthesis_statements || []).length
      ? `<h3 style="margin-top:16px;">${LANG === "hi" ? "विशेष बहु-स्तरीय समन्वय" : "Multi-Pillar Synthesis"} <span class="badge info">${esc(t("exploratoryBadge"))}</span></h3>` +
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
      ? `<p class="muted" style="font-size:12px;"><span class="badge info">${esc(t("exploratoryBadge"))}</span> ${esc(t("limitationsNote"))}</p>` +
        buckets.map(b => {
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
      ? `<h3 style="margin-top:16px;">${LANG === "hi" ? "नक्षत्र, पद, गोचर व दशा समन्वय (विस्तारित ज्ञान कोष)" : "Nakshatra, Pada, Gochara & Connective Insights"} <span class="badge info">${esc(t("exploratoryBadge"))}</span></h3>` +
        connList.map(c =>
          `<div class="rule-card">${esc(c[LANG] || c.hi)}<details class="pro-only muted"><summary style="cursor:pointer;">${LANG === "hi" ? "स्रोत व नियम विवरण" : "Source & Locator"}</summary><div><strong>${esc(c.id)}</strong> · ${esc(c.bank)} · ${esc(c.aspect_system)} · ${esc(c.source)} (${esc(c.locator)})</div></details></div>`
        ).join("")
      : "";
    document.getElementById("sub-predictions-profile").innerHTML = dashaReadingHtml(PRED.dasha_reading) + `<div id="predictive-matrix-panel" style="margin-top:16px;"></div>` + rankedHtml + profHtml + synHtml + connHtml + domHtml;
    loadPredictiveMatrixPanel();
    document.getElementById("sub-predictions-evidence").innerHTML =
      `<h3>${esc(t("evidenceTitle"))} <span class="badge info">${esc(t("exploratoryBadge"))}</span></h3>` +
      `<p class="muted" style="font-size:12px;">${esc(t("limitationsNote"))}</p>` +
      rankedList.map(st => {
        const tr = st.evidence_trace || {};
        return `<div class="rule-card"><b>${esc(st.rule_id)}</b> · Tier ${esc(st.tier)} · Confidence ${fmtDigits(Math.round((tr.confidence || 1) * 100))}%<div>${esc(st.text[LANG])}</div><div class="muted">Families: <code>${esc((tr.independent_evidence_families || []).join(", "))}</code> · Facts: <code>${esc((tr.matched_facts || []).join(", "))}</code></div></div>`;
      }).join("");
  }

  if (FORECAST) {
    const mCards = (FORECAST.monthly_phaladesh || []).map(m => {
      const plainTxt = (m.plain_narrative && (m.plain_narrative[LANG] || m.plain_narrative.hi)) || m.text[LANG] || m.text.hi;
      const proTxt = (m.professional_narrative && (m.professional_narrative[LANG] || m.professional_narrative.hi)) || m.text[LANG] || m.text.hi;
      const prac = m.practical_guidance ? (m.practical_guidance[LANG] || m.practical_guidance.hi) : "";
      const upa = m.traditional_upaya ? (m.traditional_upaya[LANG] || m.traditional_upaya.hi) : "";
      const refs = Array.isArray(m.source_references) && m.source_references.length ? m.source_references.slice(0, 4).join(", ") : "";
      return `<div class="rule-card" style="margin-bottom:10px;">
        <div style="font-weight:700; color:var(--accent);">${esc(m.title[LANG] || m.title.hi)}</div>
        <div class="muted" style="font-size:12px; margin-bottom:6px;">(${esc(m.basis[LANG] || m.basis.hi)})</div>
        <div class="standard-only" style="line-height:1.6;">${esc(plainTxt)}</div>
        <div class="pro-only" style="line-height:1.6;">
          <div>${esc(proTxt)}</div>
          ${prac ? `<div class="muted" style="margin-top:6px; font-size:12px;"><strong>${T("Practical guidance", "व्यावहारिक मार्गदर्शन")}:</strong> ${esc(prac)}</div>` : ""}
          ${upa ? `<div class="muted" style="margin-top:4px; font-size:12px;"><strong>${T("Traditional Upaya", "पारंपरिक उपाय")}:</strong> ${esc(upa)}</div>` : ""}
          ${refs ? `<div class="muted" style="margin-top:4px; font-size:11px;"><strong>${T("Sources", "स्रोत")}:</strong> ${esc(refs)}</div>` : ""}
        </div>
      </div>`;
    }).join("");
    const mHeading = `<h3>${esc(t("forecastTitle"))}</h3>`;
    const evRows = FORECAST.events.slice(0, 40).map(e =>
      `<tr><td>${fmtDigits(e.utc.slice(0, 16))}</td><td>${esc(planetName(e.body))}</td><td>${esc(LANG === "hi" ? (EVENT_HI[e.type] || e.type) : String(e.type || "").toLowerCase().replace(/_/g, " "))}</td><td>${fmtDigits(e.sign || "")}</td><td>${fmtDigits(e.house_from_lagna || "")}</td></tr>`
    ).join("");
    document.getElementById("sub-dasha-forecast").innerHTML =
      (mCards ? mHeading + mCards : "") +
      `<p class="muted" style="margin-top:14px;">${T("Events", "घटनाएँ")}: ${fmtDigits(FORECAST.events.length)} | ${T("Sade Sati", "साढ़ेसाती")}: ${fmtDigits(FORECAST.sade_sati_intervals.length)} | ${T("Double transit", "दोहरा गोचर")}: ${fmtDigits(FORECAST.double_transit_windows.length)}</p>` +
      `<div class="table-wrap"><table><thead><tr><th>${esc(t("thUtc"))}</th><th>${esc(t("thBody"))}</th><th>${esc(t("thType"))}</th><th>${esc(t("thSign"))}</th><th>${esc(t("thHouse"))}</th></tr></thead><tbody>${evRows}</tbody></table></div>` +
      (V27 ? (() => {
        const dSec = V27.daily || {};
        const secs = Object.entries((V27.annual_24 && V27.annual_24.sections_24) || {}).map(([code, s]) =>
          `<div class="rule-card" style="margin-bottom:6px;"><b>${esc(code)} · ${esc(s["title_"+LANG] || "")}</b><div style="margin-top:3px; line-height:1.5;">${esc(s["content_"+LANG] || "")}</div></div>`
        ).join("");
        const mds = ((V27.lifetime && V27.lifetime.mahadashas) || []).map(md =>
          `<tr><td><b>${esc(planetName(md.lord))}</b></td><td>${fmtDigits(String(md.start || "").slice(0, 10))}</td><td>${fmtDigits(String(md.end || "").slice(0, 10))}</td></tr>`
        ).join("");
        return `<h3 style="margin-top:18px;">${T("Unified Annual Report (24 Sections)", "समेकित वार्षिक फलादेश (२४ खण्ड)")}</h3>` +
          (dSec.summary ? `<div class="rule-card"><b>${T("Daily Note", "दैनिक संकेत")} (${fmtDigits(dSec.date_local || dSec.date_utc || "")})</b><div>${esc(dSec.summary[LANG] || dSec.summary.hi || "")}</div></div>` : "") +
          secs +
          (mds ? `<h3 style="margin-top:14px;">${T("Lifetime Mahadasha Horizon", "आजीवन महादशा क्रम")}</h3><div class="table-wrap"><table><thead><tr><th>${T("Lord", "स्वामी")}</th><th>${T("Start", "आरम्भ")}</th><th>${T("End", "समाप्ति")}</th></tr></thead><tbody>${mds}</tbody></table></div>` : "");
      })() : "");
  }

  if (PRED && PRED.yearly_outlook) {
    const yearRows = PRED.yearly_outlook;
    const yDomains = {
      career: ["Professional affairs", "कार्यक्षेत्र"],
      wealth: ["Financial affairs", "आर्थिक स्थिति"],
      relationships: ["Relationships", "संबंध"],
      education: ["Education", "विद्या"],
      health: ["Health-related indicators", "स्वास्थ्य संबंधी संकेत"],
      siblings: ["Siblings and initiative", "सहोदर एवं पुरुषार्थ"],
      general: ["General affairs", "सामान्य विषय"]
    };
    const localized = code => yDomains[code] ? T(...yDomains[code]) : T("Other", "अन्य");
    const yPhase = y => ({
      PAST: T("Past snapshot", "गत वर्ष की स्थिति"),
      PRESENT: T("Reference year", "संदर्भ वर्ष"),
      FUTURE: T("Future snapshot", "आगामी वर्ष की स्थिति")
    }[y.phase] || "");
    const yearPlanet = p => PLANET_NAMES[LANG][p] || "—";
    const av = v => v == null ? "—" : fmtDigits(v);
    const transit = (y, body) => {
      const house = y[body + "_house"];
      const sav = y[body + "_sav"] ?? y["sav_" + body];
      return esc((house == null ? "—" : T("House ", "भाव ") + fmtDigits(house)) +
        " · " + T("SAV ", "सर्वाष्टकवर्ग ") + av(sav));
    };
    const yoRows = yearRows.map(y => {
      const dashaTxt = [y.md, y.ad, y.pd].map(yearPlanet).join(" / ");
      const noReading = y.narrative_basis?.prebirth;
      const unstable = y.narrative_basis?.house_interpretations_available === false;
      return `<tr><td><b>${fmtDigits(y.year)}</b><div class="muted">${esc(yPhase(y))}</div></td>` +
        (noReading ? `<td colspan="4">${T("Before birth — not applicable", "जन्म से पूर्व — लागू नहीं")}</td></tr>` :
        `<td>${esc(dashaTxt)}</td><td>${unstable ? "—" : transit(y, "ju")}</td><td>${unstable ? "—" : transit(y, "sa")}</td><td>${unstable ? "—" : esc((y.activated_domains || []).map(localized).join(", "))}</td></tr>`);
    }).join("");
    const renderItems = (title, items) => Array.isArray(items) && items.length
      ? `<div style="margin-top:10px;"><strong>${esc(title)}</strong><ul style="margin:6px 0;padding-inline-start:22px;">${items.map(item => `<li>${esc(fmtDigits(item))}</li>`).join("")}</ul></div>`
      : "";
    const readings = yearRows.map(y => {
      const narrative = y.narrative?.[LANG];
      if (!narrative) return "";
      const paragraphs = String(narrative).split(String.fromCharCode(10, 10))
        .filter(p => p.trim()).map(p => `<p style="margin:8px 0;line-height:1.65;">${esc(fmtDigits(p))}</p>`).join("");
      const guidance = y.practical_guidance?.[LANG] ?? y.solutions?.[LANG] ?? [];
      const upaya = y.traditional_upaya?.[LANG] ?? [];
      return `<details class="rule-card" style="margin-bottom:10px;" ${y.phase === "PRESENT" ? "open" : ""}>` +
        `<summary style="cursor:pointer;font-weight:700;">${fmtDigits(y.year)} · ${esc(yPhase(y))}${y.narrative_basis?.prebirth ? "" : " · " + esc([y.md,y.ad].map(yearPlanet).join(" / "))}</summary>` +
        paragraphs +
        renderItems(T("Period coverage from (UTC) · MD / AD / PD", "दशा खंडों की आरंभ तिथियाँ (UTC) · महादशा / अंतर्दशा / प्रत्यंतरदशा"), y.period_starts?.[LANG]) +
        renderItems(T("Practical considerations", "व्यावहारिक विचार"), guidance) +
        renderItems(T("Optional traditional observances (no promised effect)", "वैकल्पिक पारंपरिक आचरण (फल की गारंटी नहीं)"), upaya) +
        `</details>`;
    }).join("");
    document.getElementById("sub-dasha-timeline").innerHTML =
      `<h3>${T("Yearly Jyotish Outlook", "वार्षिक ज्योतिषीय फल-विचार")}</h3>` +
      `<p class="muted">${T("Each row represents July 1, not a full-year event forecast. Calculated indices are not event probabilities.", "प्रत्येक पंक्ति १ जुलाई की स्थिति दर्शाती है, पूरे वर्ष की घटना-भविष्यवाणी नहीं। गणितीय अंक घटना की संभावना नहीं हैं।")}</p>` +
      `<div class="table-wrap"><table><thead><tr><th>${T("Year", "वर्ष")}</th><th>${T("Dasha (MD/AD/PD)", "महादशा / अंतर्दशा / प्रत्यंतरदशा")}</th><th>${T("Jupiter", "गुरु")}</th><th>${T("Saturn", "शनि")}</th><th>${T("Focus areas", "प्रमुख क्षेत्र")}</th></tr></thead><tbody>${yoRows}</tbody></table></div>` +
      (readings ? `<h3 style="margin-top:16px;">${T("Interpretation by year", "वर्षवार व्याख्या")}</h3>${readings}` : "") +
      `<p class="muted">${T("Traditional interpretation, not a validated prediction or a substitute for professional advice.", "पारंपरिक ज्योतिषीय व्याख्या, प्रमाणित भविष्यवाणी या विशेषज्ञ परामर्श का विकल्प नहीं।")}</p>`;
  }

  const ctxPill = document.getElementById("active-ctx-pill");
  if (ctxPill && DATA) {
    const subjName = document.getElementById("name")?.value?.trim() || (LANG === "hi" ? "कुंडली" : "Chart");
    const lagnaR = rashiName(DATA.lagna?.sign || 1);
    const bDate = String(document.getElementById("local")?.value || "").slice(0, 10);
    ctxPill.textContent = `${subjName} · ${fmtDigits(bDate)} · ${lagnaR}`;
    ctxPill.style.display = "inline-flex";
  }

  initInteractiveTools();
  localizeTree(document.getElementById("main"));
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
        <input id="ask-input" aria-label="${T("Your question", "आपका प्रश्न")}" type="text" style="flex:1; min-width:220px;" value="${esc(prevQ)}" placeholder="${LANG === "hi" ? "अपना प्रश्न लिखें..." : "Type your question..."}" />
        <select id="ask-interval" aria-label="${T("Birth time window", "जन्म समय सीमा")}" style="width:auto;">
          <option value="0">±${fmtDigits(0)} ${T("min", "मिनट")}</option><option value="5">±${fmtDigits(5)} ${T("min", "मिनट")}</option><option value="15" selected>±${fmtDigits(15)} ${T("min", "मिनट")}</option><option value="30">±${fmtDigits(30)} ${T("min", "मिनट")}</option>
        </select>
        <select id="ask-lang" aria-label="${T("Answer language", "उत्तर की भाषा")}" style="width:auto;">
          <option value="en">English</option><option value="hi">हिन्दी</option><option value="hinglish">Hinglish</option>
        </select>
        <button type="button" style="width:auto; margin:0;" onclick="askQuestion()">${LANG === "hi" ? "विश्लेषण करें" : "Analyze"}</button>
        <button type="button" class="secondary" style="width:auto;" onclick="runWhatIfAsk()">${LANG === "hi" ? "समय-परिवर्तन विश्लेषण" : "What-If (±Δm)"}</button>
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
        <h3>${LANG === "hi" ? "प्रश्न कुंडली विश्लेषण" : "Prashna (Horary) Evaluation"}</h3>
        <div style="display:flex; gap:8px; flex-wrap:wrap; margin-bottom:10px;">
          <input id="prasna-q" aria-label="${T("Horary question", "प्रश्न")}" type="text" style="flex:1;" placeholder="${LANG === "hi" ? "प्रश्न लिखें..." : "Enter horary question..."}" />
          <select id="prasna-cat" aria-label="${T("Question category", "प्रश्न श्रेणी")}" style="width:auto;">
            <option value="general">${T("General", "सामान्य")}</option><option value="career">${T("Career", "करियर")}</option><option value="marriage">${T("Marriage", "विवाह")}</option><option value="health">${T("Health", "स्वास्थ्य")}</option>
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
          <input id="muh-date" aria-label="${T("Muhurta date", "मुहूर्त तिथि")}" type="date" value="2026-12-15" style="width:auto;" />
          <select id="muh-act" aria-label="${T("Activity", "कार्य")}" style="width:auto;">
            <option value="general">${T("General", "सामान्य")}</option><option value="career">${T("Career", "करियर")}</option><option value="marriage">${T("Marriage", "विवाह")}</option><option value="property">${T("Property", "संपत्ति")}</option><option value="travel">${T("Travel", "यात्रा")}</option>
          </select>
          <button type="button" style="width:auto; margin:0;" onclick="runMuhurtaDecision()">${LANG === "hi" ? "मुहूर्त जाँचें" : "Evaluate Muhurta"}</button>
        </div>
        <div id="muh-result" style="margin-top:10px;"></div>
      </div>
      <div class="card" style="margin-top:12px;">
        <h3>${LANG === "hi" ? fmtDigits(118) + " मुहूर्त कार्यक्रम एवं स्कोरिंग" : "118-Event Electional Muhurta Scorer"}</h3>
        <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center; margin-bottom:8px;">
          <select id="muh-ev-select" aria-label="${T("Muhurta event", "मुहूर्त कार्यक्रम")}" style="width:auto; max-width:320px;"></select>
          <input id="muh-ev-elems" aria-label="${T("Active elements", "सक्रिय तत्व")}" type="text" value="T,D,N,L,M12,TG" placeholder="${T("Active elements (e.g. T,D,N,L)", "सक्रिय तत्व (जैसे T,D,N,L)")}" style="width:220px;" />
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
        <h3>${LANG === "hi" ? `ताजिक वर्षफल (पंचवर्गीय बल, मुद्धा दशा एवं ${fmtDigits(36)} सहम)` : "Tajika Varshaphal (Panchavargiya Bala, Mudda Dasha & 36 Sahams)"}</h3>
        <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center; margin-bottom:8px;">
          <input id="vp-year" aria-label="${T("Varshaphal year", "वर्षफल वर्ष")}" type="number" value="2026" min="1900" max="2100" style="width:110px;" />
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
        <h3>${LANG === "hi" ? fmtDigits(30) + "-वर्षीय साढ़ेसाती एवं ढैय्या अवधि" : "30-Year Saturn Sade Sati & Dhaiyya Windows"}</h3>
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
          <select id="cs-domain" aria-label="${T("Life domain", "जीवन क्षेत्र")}" style="width:auto;">
            <option value="career">${T("Career", "करियर")}</option><option value="marriage">${T("Marriage", "विवाह")}</option><option value="wealth">${T("Wealth", "धन")}</option><option value="education">${T("Education", "शिक्षा")}</option><option value="family">${T("Family", "परिवार")}</option>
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
        <h3>${LANG === "hi" ? "ग्राहक एवं परामर्श प्रबंधन" : "Client CRM & Consultation Copilot"}</h3>
        <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center; margin-bottom:8px;">
          <input id="crm-name" aria-label="${T("Client name", "ग्राहक का नाम")}" type="text" placeholder="${T("Client Name", "ग्राहक का नाम")}" style="width:180px;" />
          <input id="crm-phone" aria-label="${T("Phone or email", "फ़ोन या ईमेल")}" type="text" placeholder="${T("Phone / Email", "फ़ोन / ईमेल")}" style="width:160px;" />
          <button type="button" style="width:auto; margin:0;" onclick="createCrmClient()">${T("Add Client", "ग्राहक जोड़ें")}</button>
          <button type="button" class="secondary" style="width:auto;" onclick="loadCrmClients()">${T("Refresh Clients", "ग्राहक सूची ताज़ा करें")}</button>
        </div>
        <div id="crm-clients-list"></div>
      </div>
      <div class="card" style="margin-top:12px;">
        <h3>${LANG === "hi" ? "परामर्श अपॉइंटमेंट कैलेंडर" : "Consultation Appointment Calendar"}</h3>
        <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center; margin-bottom:8px;">
          <input id="appt-title" aria-label="${T("Appointment title", "अपॉइंटमेंट शीर्षक")}" type="text" value="Kundali Consultation" style="width:180px;" />
          <input id="appt-dt" aria-label="${T("Appointment date and time", "अपॉइंटमेंट तिथि व समय")}" type="datetime-local" value="2026-12-15T11:00" style="width:auto;" />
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
        <h3>${T("Traditional Chakras, KP 1–249 Horary, BNN &amp; Lal Kitab", `पारंपरिक चक्र, केपी ${fmtDigits(1)}–${fmtDigits(249)} प्रश्न, BNN एवं लाल किताब`)}</h3>
        <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-bottom:8px;">
          <button type="button" style="width:auto;margin:0;" onclick="runTraditionalChakras()">${T("Compute Chakras &amp; BNN", "चक्र एवं BNN गणना")}</button>
          <input id="kp-num" aria-label="${T("KP horary number (1 to 249)", "केपी प्रश्न संख्या (१ से २४९)")}" type="number" min="1" max="249" value="108" style="width:90px;" />
          <button type="button" class="secondary" style="width:auto;" onclick="runKpHorary()">${T("KP 1–249 Horary", `केपी ${fmtDigits(1)}–${fmtDigits(249)} प्रश्न`)}</button>
        </div>
        <div id="chakras-result"></div>
      </div>
      <div class="card" style="margin-top:12px;">
        <h3>${T("Numerology (Lo Shu Grid) &amp; Vastu (Kua)", "अंक ज्योतिष (लो शू ग्रिड) एवं वास्तु (कुआ)")}</h3>
        <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-bottom:8px;">
          <select id="vastu-facing" aria-label="${T("Building facing direction", "भवन की दिशा")}" style="width:auto;"><option value="North">${T("North", "उत्तर")}</option><option value="East">${T("East", "पूर्व")}</option><option value="South">${T("South", "दक्षिण")}</option><option value="West">${T("West", "पश्चिम")}</option></select>
          <button type="button" style="width:auto;margin:0;" onclick="runNumVastu()">${T("Evaluate Numerology &amp; Vastu", "अंक ज्योतिष एवं वास्तु देखें")}</button>
        </div>
        <div id="num-vastu-result"></div>
      </div>`;
  }

  const labEl = document.getElementById("sub-workspace-lab");
  if (labEl && labEl.dataset.lang !== LANG) {
    labEl.dataset.lang = LANG;
    labEl.innerHTML = `
      <div class="card">
        <h3>${LANG === "hi" ? "ज्योतिष अनुसंधान प्रयोगशाला" : "Astrology Research Laboratory"}</h3>
        <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center; margin-bottom:8px;">
          <input id="res-ev-dom" aria-label="${T("Event domain", "घटना क्षेत्र")}" type="text" value="career" placeholder="${T("Event domain", "घटना क्षेत्र")}" style="width:120px;" />
          <button type="button" style="width:auto; margin:0;" onclick="importResearchChart()">${LANG === "hi" ? "वर्तमान कुंडली जोड़ें" : "Import Current Chart"}</button>
          <input id="res-q-pih" aria-label="${T("Planet in house filter", "ग्रह-भाव फ़िल्टर")}" type="text" placeholder="${T("Planet:House (e.g. JU:10)", "ग्रह:भाव (जैसे JU:10)")}" style="width:165px;" />
          <input id="res-q-deg" aria-label="${T("Degree range filter", "अंश सीमा फ़िल्टर")}" type="text" placeholder="${T("Deg (e.g. SU:0-360)", "अंश (जैसे SU:0-360)")}" style="width:140px;" />
          <button type="button" class="secondary" style="width:auto;" onclick="searchResearchCharts()">${LANG === "hi" ? "खोजें" : "Search Charts"}</button>
          <button type="button" class="secondary" style="width:auto;" onclick="runResearchExperiment()">${LANG === "hi" ? "नियम परीक्षण" : "Run Hypothesis"}</button>
          <button type="button" class="secondary" style="width:auto;" onclick="loadResearchDashboard()">${LANG === "hi" ? "डैशबोर्ड" : "Lab Dashboard"}</button>
        </div>
        <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center; margin-bottom:8px;">
          <input id="sme-case-id" aria-label="${T("Case ID for expert review", "विशेषज्ञ समीक्षा केस ID")}" type="text" placeholder="${T("Case ID for SME Review", "विशेषज्ञ समीक्षा केस ID")}" style="width:165px;" />
          <input id="sme-rating" aria-label="${T("Expert rating (0 to 4)", "विशेषज्ञ रेटिंग (० से ४)")}" type="number" min="0" max="4" value="4" style="width:70px;" />
          <input id="sme-notes" aria-label="${T("Expert notes", "विशेषज्ञ टिप्पणी")}" type="text" placeholder="${T("SME annotation notes", "विशेषज्ञ टिप्पणी")}" style="width:220px;" />
          <button type="button" class="secondary" style="width:auto;" onclick="submitSmeAnnotation()">${T("Save SME Annotation", "विशेषज्ञ टिप्पणी सहेजें")}</button>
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
          <select id="btr-window" aria-label="${T("Rectification window", "संशोधन सीमा")}" style="width:auto;"><option value="15">±${fmtDigits(15)} ${T("min", "मिनट")}</option><option value="30" selected>±${fmtDigits(30)} ${T("min", "मिनट")}</option><option value="60">±${fmtDigits(60)} ${T("min", "मिनट")}</option></select>
          <input id="btr-ev-date" aria-label="${T("Event date", "घटना तिथि")}" type="date" value="2015-06-15" style="width:auto;" />
          <select id="btr-ev-dom" aria-label="${T("Event type", "घटना प्रकार")}" style="width:auto;"><option value="career">${T("Career", "करियर")}</option><option value="marriage">${T("Marriage", "विवाह")}</option><option value="education">${T("Education", "शिक्षा")}</option><option value="progeny">${T("Progeny", "संतान")}</option></select>
          <button type="button" style="width:auto; margin:0;" onclick="runBtr()">${LANG === "hi" ? "BTR जाँचें" : "Run Rectification"}</button>
          <button type="button" class="secondary" style="width:auto;" onclick="exportNotes()">${LANG === "hi" ? "नोट्स निर्यात (.md)" : "Export Notes (.md)"}</button>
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
          <div><label for="syn-local">${T("Partner Birth Time", "साथी का जन्म समय")}</label><input id="syn-local" type="datetime-local" value="1992-08-20T14:15" /></div>
          <div><label for="syn-zone">${T("Timezone", "समय क्षेत्र")}</label><input id="syn-zone" type="text" value="Asia/Kolkata" /></div>
          <div><label for="syn-lat">${T("Lat", "अक्षांश")}</label><input id="syn-lat" type="number" step="0.0001" value="28.6139" /></div>
          <div><label for="syn-lon">${T("Lon", "देशांतर")}</label><input id="syn-lon" type="number" step="0.0001" value="77.2090" /></div>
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
  const hdr = { "Content-Type": "application/json" };
  const body = JSON.stringify(payload());
  try {
    const [res, v27Res] = await Promise.all([
      fetch("/v1/forecast", { method: "POST", headers: hdr, body }),
      fetch("/v1/kundali/predictions/v27", { method: "POST", headers: hdr, body }),
    ]);
    FORECAST = res.ok ? await res.json() : null;
    V27 = v27Res.ok ? await v27Res.json() : null;
    if (!res.ok) {
      document.getElementById("sub-dasha-forecast").innerHTML = `<p class="err">${T("Forecast failed", "फलादेश गणना विफल रही")}</p>`;
      return;
    }
    renderAll();
  } catch (e) {
    document.getElementById("sub-dasha-forecast").innerHTML = `<p class="err">${esc(String(e))}</p>`;
  }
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
  clearInvalid();
  if (err) {
    errBox.textContent = err.msg;
    errBox.style.display = "block";
    updateCalcPill("err", T("Validation error", "विवरण में त्रुटि"));
    markInvalid(err.field);
    return;
  }
  errBox.style.display = "none";
  document.getElementById("dirty-banner").style.display = "none";
  IS_DIRTY = false;
  st.textContent = I18N[LANG].computing;
  updateCalcPill("warn", I18N[LANG].computing);
  FORECAST = null; V27 = null; UNCERTAINTY = null; ANALYSIS = null; MASTER = null; window.ASK_DATA = null;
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
      updateCalcPill("err", T("Calculation failed", "गणना विफल"));
      return;
    }
    DATA = await kRes.json();
    computedBirthBody = body;
    KB = kbRes.ok ? await kbRes.json() : null;
    PRED = pRes.ok ? await pRes.json() : null;
    ANALYSIS = aRes.ok ? await aRes.json() : null;
    SVGS = {}; SELECTED_MD = 0; SELECTED_AD = 0;
    // North style is drawn client-side (buildNorthSvg); server SVGs are only needed for South/East.
    if ((document.getElementById("chart-style")?.value || "NORTH") !== "NORTH") {
      await Promise.all(["D1", "CHANDRA", "D9", "CHALIT"].map(ch => ensureSvg(ch, LANG, DEV_DIGITS)));
    }
    const cfg = DATA.manifest.config;
    st.textContent = I18N[LANG].ready;
    updateCalcPill("ok", `${I18N[LANG].ready} · ${cfg.ayanamsa} · ${cfg.bhava_system} · DE440s`);
    renderAll();
  } catch (e) {
    st.textContent = "";
    errBox.textContent = String(e);
    errBox.style.display = "block";
    updateCalcPill("err", T("Error", "त्रुटि"));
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

function libraryMessage(message) {
  for (const id of ["library-message", "lib-message"]) {
    const el = document.getElementById(id);
    if (el) el.textContent = message;
  }
}
let libraryUser = null, changingAccount = false;
const devicePrefix = "pc.kundali.v1.";
const accountChannel = typeof BroadcastChannel === "function" ? new BroadcastChannel("pc.account") : null;
if (accountChannel) accountChannel.onmessage = () => location.reload();
function showLibraryMode() {
  document.getElementById("library-access").style.display = libraryUser ? "none" : "";
  document.getElementById("account-logout").style.display = libraryUser ? "" : "none";
  document.getElementById("library-mode").textContent = libraryUser
    ? T("Saving to account · ", "खाते में सहेजें · ") + libraryUser.username
    : T("Guest · Saved only in this browser. Clearing site data removes these charts.",
        "अतिथि · कुंडली केवल इस ब्राउज़र में रहेगी। साइट डेटा मिटाने पर कुंडलियाँ हट जाएँगी।");
}
async function readSession() {
  try {
    const res = await fetch("/v1/account/session", {cache:"no-store"});
    if (!res.ok) throw new Error();
    const user = await res.json();
    libraryUser = user.id ? user : null;
    return true;
  } catch {
    libraryMessage(T("Session unavailable. Reload before saving.", "खाता जाँच नहीं हुई। सहेजने से पहले पृष्ठ फिर खोलें।"));
    return false;
  } finally { showLibraryMode(); }
}
const sessionReady = readSession();
function libraryBusy(busy) {
  for (const id of ["account-login","account-register","account-logout","btn-save-quick","library-save-current"]) {
    const button = document.getElementById(id);
    if (button) button.disabled = busy;
  }
}
async function changeAccount(action) {
  if (changingAccount || savingKundali) return;
  changingAccount = true;
  libraryBusy(true);
  const password = document.getElementById("account-password");
  const username = document.getElementById("account-user").value.trim();
  try {
    await sessionReady;
    const res = await fetch("/v1/account/" + action, {
      method:"POST", headers:{"Content-Type":"application/json","X-PC-Client":"web"},
      body:action === "logout" ? undefined : JSON.stringify({username, password:password.value})
    });
    if (!res.ok) {
      const messages = {
        401:T("Check your username and password.", "उपयोगकर्ता नाम और पासवर्ड जाँचें।"),
        409:T("Username unavailable.", "यह नाम उपलब्ध नहीं है।"),
        422:T("Check the username and password requirements.", "नाम और पासवर्ड के नियम जाँचें।"),
        429:T("Too many attempts. Try later.", "कुछ समय बाद फिर प्रयास करें।")
      };
      return libraryMessage(messages[res.status] || T("Account request failed.", "खाता अनुरोध असफल।"));
    }
    accountChannel?.postMessage("changed");
    if (action === "logout") return location.reload();
    libraryUser = await res.json();
    showLibraryMode();
    document.getElementById("library-access").open=false;
    libraryMessage(T("Signed in. Save to add the current chart to your account.", "प्रवेश सफल। वर्तमान कुंडली खाते में जोड़ने के लिए सहेजें।"));
    QUICK_KUNDALIS = []; LIB_KUNDALIS = [];
    await refreshQuickSaved();
    if (document.getElementById("lib-search-q")) await loadLibrary();
  } catch { libraryMessage(T("Could not reach the server.", "सर्वर से संपर्क नहीं हुआ।")); }
  finally { password.value=""; changingAccount=false; libraryBusy(false); }
}
function libraryDenied() {
  libraryMessage(T("Session changed. Reload and sign in again.", "सत्र बदल गया। पृष्ठ फिर खोलकर प्रवेश करें।"));
}
function guestProfiles() {
  const profiles = [];
  for (const key of Object.keys(localStorage)) {
    if (!key.startsWith(devicePrefix)) continue;
    const row = JSON.parse(localStorage.getItem(key));
    if (row && /^G-[a-f0-9]{32}$/.test(row.id) && key === devicePrefix + row.id && row.birth) profiles.push(row);
  }
  return profiles.sort((a,b)=>b.savedAt-a.savedAt);
}
function deviceLibrary(path, options) {
  const url = new URL(path, location.origin);
  if (url.pathname === "/v1/library/reports") return Response.json([], {status:options.method ? 401 : 200});
  if (url.pathname === "/v1/library/kundalis/compare") {
    const {kundali_id_a, kundali_id_b} = JSON.parse(options.body);
    const profiles = guestProfiles();
    const a = profiles.find(x=>x.id===kundali_id_a), b = profiles.find(x=>x.id===kundali_id_b);
    if (!a || !b) return Response.json({}, {status:404});
    return fetch("/v1/kundali/synastry-brief", {method:"POST", headers:{"Content-Type":"application/json"},
      body:JSON.stringify({chart_a:a.birth,chart_b:b.birth})}).then(async res =>
      Response.json({profile_a:a,profile_b:b,synastry:await res.json()},{status:res.status}));
  }
  if (options.method === "DELETE") {
    const id = url.pathname.split("/").pop();
    if (!/^G-[a-f0-9]{32}$/.test(id)) return Response.json({}, {status:404});
    localStorage.removeItem(devicePrefix + id);
    return Response.json({ok:true});
  }
  if (url.pathname !== "/v1/library/kundalis") throw new Error("Unknown device operation");
  if (options.method === "POST") {
    const data = JSON.parse(options.body);
    const id = "G-" + Array.from(crypto.getRandomValues(new Uint8Array(16)), n=>n.toString(16).padStart(2,"0")).join("");
    const row = {...data,id,dob:data.birth.local.slice(0,10),savedAt:Date.now()};
    localStorage.setItem(devicePrefix + id, JSON.stringify(row));
    return Response.json(row);
  }
  const query = (url.searchParams.get("q") || "").toLowerCase(), tag = url.searchParams.get("tag");
  return Response.json(guestProfiles().filter(k => (!tag || k.tags.includes(tag)) &&
    [k.name,k.mobile,k.dob].join(" ").toLowerCase().includes(query)));
}
async function libraryFetch(path,options={}) {
  if (!path.startsWith("/v1/library/")) throw new Error("Invalid route");
  if (!await sessionReady && !libraryUser) throw new Error("Session unavailable");
  if (!libraryUser) return deviceLibrary(path, options);
  const headers = new Headers(options.headers);
  headers.set("X-PC-Client","web");
  headers.set("X-Library-Owner",libraryUser.id);
  const res = await fetch("/v1/account" + path.slice(3), {...options,headers,redirect:"error",cache:"no-store"});
  if (res.status === 401 || res.status === 403) libraryDenied();
  return res;
}
let savingKundali = false;
async function saveKundaliForm(fromLibrary) {
  if (savingKundali || changingAccount) return;
  const error = validateForm();
  if (error) return libraryMessage(error.msg);
  const b = payload();
  const read = id => fromLibrary ? document.getElementById(id)?.value?.trim() : "";
  const name = read("lib-save-name") || b.name || "Personal Kundali";
  const data = {name, mobile: read("lib-save-mobile") || "", birth: b,
    calc_config: {ayanamsa:b.ayanamsa, bhava_system:b.bhava_system},
    tags:[read("lib-save-tag") || "Personal"]};
  savingKundali = true;
  libraryBusy(true);
  let saved = false;
  try {
    const res = await libraryFetch("/v1/library/kundalis", {
      method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(data)
    });
    if (res.status === 401 || res.status === 403) return libraryDenied();
    if (!res.ok) return libraryMessage(T("Save failed", "कुंडली नहीं सहेजी गई") + " (" + res.status + ")");
    saved = true;
    const record = await res.json();
    if (!await refreshQuickSaved(record.id)) throw new Error("Refresh failed");
    if (fromLibrary) await loadLibrary();
    libraryMessage(libraryUser ? T("Saved to your account.", "खाते में सहेजा गया।") : T("Saved in this browser.", "इस ब्राउज़र में सहेजा गया।"));
  } catch {
    libraryMessage(saved ? T("Saved. Reload to update the list.", "सहेजा गया। सूची के लिए पृष्ठ फिर खोलें।")
      : !libraryUser ? T("Unable to save. Check browser storage and connection.", "सहेज नहीं सके। ब्राउज़र स्टोरेज और कनेक्शन जाँचें।") : T("Save unconfirmed. Check the library before retrying.", "सहेजने की पुष्टि नहीं हुई। पहले सूची जाँचें।"));
  } finally { savingKundali = false; libraryBusy(false); }
}
function saveQuickKundali() { return saveKundaliForm(false); }

let QUICK_KUNDALIS = [];
async function refreshQuickSaved(selected = "") {
  try {
    const res = await libraryFetch("/v1/library/kundalis");
    if (!res.ok) {
      if (res.status === 401 || res.status === 403) libraryDenied();
      else libraryMessage(T("Library unavailable.", "लाइब्रेरी उपलब्ध नहीं है।"));
      return false;
    }
    QUICK_KUNDALIS = await res.json();
    const sel = document.getElementById("quick-saved-select");
    sel.replaceChildren(new Option(T("-- Current / New Entry --", "-- वर्तमान / नई प्रविष्टि --"), ""),
      ...QUICK_KUNDALIS.map(k => new Option(k.name + " (" + k.dob + ")", k.id)));
    sel.value = selected;
    return !selected || sel.value === selected;
  } catch {
    libraryMessage(T("Library unavailable.", "लाइब्रेरी उपलब्ध नहीं है।"));
    return false;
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
  ["yearly_outlook", "Annual Readings and Guidance", "वार्षिक फल-विचार एवं मार्गदर्शन"],
  ["life_profile", "Marriage, Career & Life Profile", "जीवन विवरण (विवाह, करियर)"],
  ["jaimini", "Jaimini Analysis", "जैमिनी विश्लेषण"],
  ["remedies", "Remedies & Traditional Upaya", "शास्त्रीय उपाय"],
  ["provenance", "Detailed Source Provenance", "शास्त्र संदर्भ"]
];
let LIB_SUB = "kundalis", LIB_PRESETS = [], LIB_KUNDALIS = [], LIB_REPORTS = [];

function showLibSub(sub) {
  LIB_SUB = sub;
  const lt = [...document.querySelectorAll("#tab-library [role=tab]")].find(t => (t.getAttribute("onclick") || "").includes(`'${sub}'`));
  if (lt) markTabActive(lt);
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
    `<label style="display:flex; gap:6px; align-items:center; font-size:12px;"><input type="checkbox" class="lib-sec-cb" value="${k}" checked aria-label="${esc(LANG === "hi" ? hi : en)}" /> ${esc(LANG === "hi" ? hi : en)}</label>`
  ).join("");
  host.innerHTML = `
    <div class="subtabs" role="tablist" aria-label="${T("Reports and library", "रिपोर्ट व संग्रह")}">
      <button type="button" class="tab active" role="tab" onclick="showLibSub('kundalis')">${LANG === "hi" ? "सहेजी गई कुंडलियाँ" : "Saved Kundalis"}</button>
      <button type="button" class="tab" role="tab" onclick="showLibSub('reports')">${LANG === "hi" ? "बनाई गई रिपोर्ट" : "Generated Reports"}</button>
      <button type="button" class="tab" role="tab" onclick="showLibSub('settings')">${LANG === "hi" ? "टेम्पलेट व PDF सेटिंग्स" : "Templates & Settings"}</button>
    </div>
    <div id="lib-sub-kundalis">
      <div class="card" style="margin-bottom:10px; display:flex; gap:8px; flex-wrap:wrap; align-items:center;">
        <input id="lib-save-name" aria-label="${T("Profile name", "प्रोफ़ाइल नाम")}" type="text" placeholder="Profile Name" style="flex:1; min-width:160px;" />
        <input id="lib-save-mobile" aria-label="${T("Mobile number (optional)", "मोबाइल नंबर (वैकल्पिक)")}" type="text" placeholder="Mobile (optional)" style="width:140px;" />
        <select id="lib-save-tag" aria-label="${T("Tag", "टैग")}" style="width:auto;"><option value="Personal">Personal</option><option value="Family">Family</option><option value="Client">Client</option><option value="Research">Research</option></select>
        <button type="button" style="width:auto; margin:0;" id="library-save-current" onclick="saveCurrentKundali()">Save Current</button><span role="status" id="lib-message"></span>
      </div>
      <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center; margin-bottom:10px;">
        <input id="lib-search-q" aria-label="${T("Search saved Kundalis", "सहेजी कुंडलियाँ खोजें")}" type="text" placeholder="Search name, mobile, DOB..." oninput="loadLibrary()" style="flex:1;" />
        <select id="lib-filter-tag" aria-label="${T("Filter by tag", "टैग से छाँटें")}" onchange="loadLibrary()" style="width:auto;"><option value="">All Tags</option><option value="Personal">Personal</option><option value="Family">Family</option><option value="Client">Client</option></select>
        <label style="font-size:12px;"><input id="lib-show-arch" type="checkbox" aria-label="${T("Show archived", "संग्रहीत दिखाएँ")}" onchange="loadLibrary()" /> ${T("Archived", "संग्रहीत")}</label>
      </div>
      <div id="lib-kundali-list"></div>
      <div class="card" style="margin-top:10px;">
        <b>Compare Two Saved Kundalis</b>
        <div style="display:flex; gap:8px; flex-wrap:wrap; margin-top:6px;">
          <select id="cmp-a" aria-label="${T("First Kundali", "पहली कुंडली")}" style="width:auto;"></select><select id="cmp-b" aria-label="${T("Second Kundali", "दूसरी कुंडली")}" style="width:auto;"></select>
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
          <select id="lib-preset-sel" aria-label="${T("PDF preset", "PDF प्रीसेट")}" style="width:auto;" onchange="applyPreset(this.value)"></select>
          <input id="lib-preset-name" aria-label="${T("New preset name", "नए प्रीसेट का नाम")}" type="text" style="width:auto;" placeholder="New preset name" />
          <button type="button" class="secondary" style="width:auto;" onclick="saveCustomPreset()">Save Preset</button>
        </div>
      </div>
      <div class="card" style="margin-bottom:10px;">
        <b>Report Identity &amp; Attribution</b>
        <div class="row" style="margin-top:6px;">
          <input id="cfg-title" aria-label="${T("Report title", "रिपोर्ट शीर्षक")}" type="text" value="Comprehensive Vedic Birth Horoscope" placeholder="Report Title" />
          <select id="cfg-type" aria-label="${T("Report type", "रिपोर्ट प्रकार")}"><option>Complete Birth Horoscope</option><option>Quick Kundali</option><option>Professional Astrologer Report</option></select>
          <input id="cfg-prep" aria-label="${T("Prepared by", "तैयारकर्ता")}" type="text" value="Astrologer" placeholder="Prepared By" />
          <input id="cfg-rev" aria-label="${T("Reviewed by", "समीक्षक")}" type="text" value="" placeholder="Reviewed By" />
          <input id="cfg-org" aria-label="${T("Organization", "संस्था")}" type="text" value="ParasharChakshu Practice" placeholder="Organization" />
          <input id="cfg-wm" aria-label="${T("Watermark", "वॉटरमार्क")}" type="text" value="" placeholder="Watermark" />
        </div>
        <label class="chk-row"><input id="cfg-print" type="checkbox" aria-label="${T("Print-friendly (reduced ink)", "प्रिंट-अनुकूल (कम स्याही)")}" /> ${T("Print-friendly (Reduced ink)", "प्रिंट-अनुकूल (कम स्याही)")}</label>
      </div>
      <div class="card">
        <b>Select Report Sections</b>
        <div style="display:grid; grid-template-columns:repeat(auto-fill, minmax(220px, 1fr)); gap:6px; margin-top:8px;">${secBoxes}</div>
      </div>
    </div>`;
  initTabs(host);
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
  const [kRes, rRes, pRes] = await Promise.all([libraryFetch(`/v1/library/kundalis?q=${q}&tag=${tag}&include_archived=${arch}`), libraryFetch("/v1/library/reports"), fetch("/v1/library/presets")]);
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
          <a class="btn-sec" style="padding:5px 9px; text-decoration:none; border-radius:8px;" href="/v1/account/library/reports/${esc(r.id)}/pdf" target="_blank">Download PDF</a>
          <button type="button" class="secondary" style="width:auto;" onclick="verifyReport('${esc(r.id)}')">Verify</button>
        </div>
      </div>`).join("") : `<p class="muted">No generated reports yet.</p>`;
  }
  localizeTree(document.getElementById("tab-library"));
}

function saveCurrentKundali() { return saveKundaliForm(true); }
async function loadKundaliIntoForm(kid) {
  const k = [...QUICK_KUNDALIS, ...LIB_KUNDALIS].find(x => x.id === kid);
  if (!k) return libraryMessage(T("Profile unavailable.", "कुंडली उपलब्ध नहीं है।"));
  const b = k.birth;
  clearTimeout(_PLACE_TIMER);
  _PLACE_UNCONFIRMED = false;
  closePlaces();
  const fields = {
    local: String(b.local || "").slice(0, 16), lat: b.latitude, lon: b.longitude,
    zone: b.zone, name: b.name || k.name, gender: b.gender || "O",
    "place-q": b.place_name, "place-name": b.place_name,
    "father-name": b.father_name, "mother-name": b.mother_name, gotra: b.gotra,
    fold: b.fold, ayanamsa: b.ayanamsa, bhava: b.bhava_system, node: b.node,
    "year-length": b.year_length
  };
  for (const [id,value] of Object.entries(fields)) {
    const el = document.getElementById(id);
    el.value = value ?? "";
    if (el.tagName === "SELECT" && el.selectedIndex < 0) el.selectedIndex = 0;
  }
  document.getElementById("use-lmt").checked = !!b.use_lmt;
  libraryMessage("");
  updateCoordHint();
  showModule("kundali", document.getElementById("m-kundali"));
  await computeAll();
}
async function delKundali(kid) {
  if (!confirm("Delete this Kundali profile?")) return;
  const res = await libraryFetch(`/v1/library/kundalis/${kid}`, { method: "DELETE" });
  if (!res.ok) return libraryMessage(T("Delete failed.", "हटाने में त्रुटि।"));
  await loadLibrary();
  await refreshQuickSaved();
}
async function compareKundalis() {
  const a = document.getElementById("cmp-a")?.value, b = document.getElementById("cmp-b")?.value;
  if (!a || !b) return;
  const res = await libraryFetch("/v1/library/kundalis/compare", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ kundali_id_a: a, kundali_id_b: b }) });
  const d = await res.json();
  document.getElementById("cmp-result").innerHTML = `<p><b>${esc(d.profile_a?.name)} vs ${esc(d.profile_b?.name)}</b>: ${esc(d.synastry?.summary?.[LANG] || d.synastry?.summary?.en || "")}</p>`;
}
async function generateReportFor(kid) {
  if (!libraryUser) { await loadKundaliIntoForm(kid); openPdfModal(); return; }
  const cfg = getSelectedConfig();
  await libraryFetch("/v1/library/reports", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ kundali_id: kid, title: document.getElementById("cfg-title")?.value || "Comprehensive Vedic Birth Horoscope", report_type: cfg.report_type, language: LANG, created_by: { name: document.getElementById("cfg-prep")?.value || "Astrologer" }, reviewed_by: { name: document.getElementById("cfg-rev")?.value || null }, organization: { name: document.getElementById("cfg-org")?.value || "ParasharChakshu Practice" }, config: cfg }) });
  showLibSub("reports");
  await loadLibrary();
}
async function verifyReport(rid) {
  const res = await fetch(`/v1/account/reports/verify/${rid}`);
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
    closePlaces();
  }
});

initTabs();
applyLabels();
updateCoordHint();
refreshQuickSaved();
computeAll();
</script>
</body>
</html>
"""
