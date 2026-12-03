import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Hyderabad Metro | Palm Vein AFC Terminal",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
        #MainMenu, header, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] {
            display: none !important;
        }
        .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
            background: transparent !important;
            padding: 0 !important;
            margin: 0 !important;
        }
        .block-container {
            padding: 0 !important;
            margin: 0 !important;
            max-width: 100% !important;
        }
        iframe {
            display: block;
            width: 100vw !important;
            min-height: 100vh !important;
            border: none !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

HTML_APP = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600;700&display=swap" rel="stylesheet" />
<style>
  :root {
    --bg-canvas: #F6F7F9;
    --bg-surface: #FFFFFF;
    --bg-subtle: #EEF1F5;
    --text-primary: #111827;
    --text-secondary: #4B5563;
    --text-muted: #6B7280;
    --border-hairline: #E2E6EC;
    --border-strong: #CBD2DC;
    --brand-blue: #0057B8;
    --brand-blue-hover: #004494;
    --brand-blue-soft: #EBF3FC;
    --accent-amber: #D97706;
    --accent-amber-soft: #FEF3C7;
    --status-ok: #059669;
    --status-ok-soft: #D1FAE5;
    --status-err: #DC2626;
    --status-err-soft: #FEE2E2;
    --gate-idle-bg: #111827;
    --gate-ok-bg: #064E3B;
    --gate-err-bg: #7F1D1D;
    --shadow-sm: 0 1px 2px rgba(16, 24, 40, 0.04);
    --shadow-md: 0 4px 12px rgba(16, 24, 40, 0.06);
  }

  html[data-theme="dark"] {
    --bg-canvas: #090B0E;
    --bg-surface: #12151B;
    --bg-subtle: #1A1F28;
    --text-primary: #F9FAFB;
    --text-secondary: #D1D5DB;
    --text-muted: #9CA3AF;
    --border-hairline: #222732;
    --border-strong: #323949;
    --brand-blue: #3B82F6;
    --brand-blue-hover: #2563EB;
    --brand-blue-soft: #17253B;
    --accent-amber: #F59E0B;
    --accent-amber-soft: #2D210E;
    --status-ok: #10B981;
    --status-ok-soft: #0C2E24;
    --status-err: #F87171;
    --status-err-soft: #361518;
    --gate-idle-bg: #141923;
    --gate-ok-bg: #064E3B;
    --gate-err-bg: #7F1D1D;
    --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.3);
    --shadow-md: 0 6px 16px rgba(0, 0, 0, 0.45);
  }

  * {
    box-sizing: border-box;
    -webkit-tap-highlight-color: transparent;
  }

  html, body {
    margin: 0;
    min-height: 100vh;
    background: var(--bg-canvas);
    color: var(--text-primary);
    font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    -webkit-font-smoothing: antialiased;
    transition: background-color 0.2s ease, color 0.2s ease;
  }

  .mono {
    font-family: "JetBrains Mono", ui-monospace, monospace;
    font-variant-numeric: tabular-nums;
  }

  /* Strict Tactile Button System */
  button, .btn-label {
    font-family: inherit;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    line-height: 1;
    white-space: nowrap;
    border-radius: 10px;
    font-weight: 600;
    cursor: pointer;
    user-select: none;
    transition: transform 0.1s ease, background-color 0.15s ease, border-color 0.15s ease, opacity 0.15s ease;
  }

  button:active:not(:disabled), .btn-label:active {
    transform: scale(0.98);
  }

  button:disabled {
    opacity: 0.45;
    cursor: not-allowed;
  }

  .shell {
    max-width: 1200px;
    margin: 0 auto;
    padding: 20px 24px 44px 24px;
  }

  /* Top Navigation Bar */
  .topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    flex-wrap: wrap;
    padding-bottom: 18px;
    border-bottom: 1px solid var(--border-hairline);
    margin-bottom: 20px;
  }

  .brand {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .brand-mark {
    width: 40px;
    height: 40px;
    border-radius: 10px;
    background: var(--brand-blue);
    color: #FFFFFF;
    display: grid;
    place-items: center;
    flex-shrink: 0;
  }

  .brand-title {
    margin: 0;
    font-size: 1.15rem;
    font-weight: 700;
    letter-spacing: -0.015em;
  }

  .brand-sub {
    margin: 3px 0 0 0;
    font-size: 0.8rem;
    color: var(--text-muted);
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .corridor-pill {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 2px 8px;
    border-radius: 6px;
    background: var(--brand-blue-soft);
    color: var(--brand-blue);
    font-size: 0.72rem;
    font-weight: 600;
  }

  /* Segmented Controls */
  .segmented {
    display: inline-flex;
    align-items: center;
    background: var(--bg-subtle);
    border: 1px solid var(--border-hairline);
    border-radius: 11px;
    padding: 3px;
    gap: 3px;
  }

  .seg-item {
    height: 32px;
    padding: 0 13px;
    border-radius: 8px;
    border: 1px solid transparent;
    background: transparent;
    color: var(--text-secondary);
    font-size: 0.8rem;
  }

  .seg-item.active {
    background: var(--bg-surface);
    color: var(--text-primary);
    border-color: var(--border-hairline);
    box-shadow: var(--shadow-sm);
  }

  /* Workspace Grid */
  .grid-main {
    display: grid;
    grid-template-columns: minmax(0, 1fr) 360px;
    gap: 20px;
    align-items: start;
  }

  @media (max-width: 960px) {
    .grid-main { grid-template-columns: 1fr; }
  }

  .card {
    background: var(--bg-surface);
    border: 1px solid var(--border-hairline);
    border-radius: 16px;
    padding: 18px 20px;
    box-shadow: var(--shadow-sm);
  }

  /* Gate Toolbar */
  .gate-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    flex-wrap: wrap;
    margin-bottom: 14px;
  }

  .station-picker {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: var(--bg-surface);
    border: 1px solid var(--border-hairline);
    border-radius: 10px;
    padding: 0 12px;
    height: 38px;
  }

  .station-picker label {
    font-size: 0.78rem;
    font-weight: 600;
    color: var(--text-muted);
    white-space: nowrap;
  }

  .station-select {
    border: none;
    background: transparent;
    color: var(--text-primary);
    font-size: 0.85rem;
    font-weight: 600;
    outline: none;
    cursor: pointer;
  }

  .station-select option {
    background: var(--bg-surface);
    color: var(--text-primary);
  }

  /* Turnstile Optical Console */
  .turnstile {
    background: var(--gate-idle-bg);
    color: #F9FAFB;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 20px;
    padding: 26px 28px;
    margin-bottom: 18px;
    transition: background-color 0.3s ease;
    box-shadow: var(--shadow-md);
  }

  .turnstile[data-state="approved"] { background: var(--gate-ok-bg); }
  .turnstile[data-state="denied"] { background: var(--gate-err-bg); }

  .turnstile-grid {
    display: grid;
    grid-template-columns: 188px minmax(0, 1fr);
    gap: 26px;
    align-items: center;
  }

  @media (max-width: 640px) {
    .turnstile-grid { grid-template-columns: 1fr; }
  }

  /* Sensor Aperture */
  .aperture {
    position: relative;
    width: 188px;
    height: 188px;
    margin: 0 auto;
    border-radius: 20px;
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.14);
    display: grid;
    place-items: center;
    overflow: hidden;
  }

  .aperture video {
    width: 100%;
    height: 100%;
    object-fit: cover;
    transform: scaleX(-1);
    filter: contrast(1.25) saturate(0.2) sepia(0.3) hue-rotate(95deg);
  }

  .reticle {
    position: absolute;
    inset: 14px;
    border: 1.5px dashed rgba(255, 255, 255, 0.28);
    border-radius: 14px;
    pointer-events: none;
  }

  .aperture.scanning .reticle {
    border-color: #34D399;
    box-shadow: inset 0 0 20px rgba(52, 211, 153, 0.2);
  }

  .laser-beam {
    position: absolute;
    left: 10px;
    right: 10px;
    height: 2px;
    background: #34D399;
    box-shadow: 0 0 12px #34D399;
    animation: scanBeam 1s ease-in-out infinite alternate;
  }

  @keyframes scanBeam {
    from { top: 14px; }
    to { top: 172px; }
  }

  .status-kicker {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
    font-size: 0.78rem;
    color: rgba(255, 255, 255, 0.72);
    margin: 0 0 6px 0;
  }

  .kicker-badge {
    padding: 3px 8px;
    border-radius: 6px;
    background: rgba(255, 255, 255, 0.12);
    color: #FFFFFF;
    font-weight: 600;
    font-size: 0.72rem;
  }

  .gate-headline {
    margin: 0;
    font-size: 1.75rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    line-height: 1.2;
    color: #FFFFFF;
  }

  .gate-copy {
    margin: 8px 0 0 0;
    font-size: 0.9rem;
    line-height: 1.5;
    color: rgba(255, 255, 255, 0.82);
    max-width: 480px;
  }

  /* Scan Progress */
  .scan-meter {
    margin-top: 14px;
    max-width: 300px;
  }
  .meter-track {
    height: 6px;
    border-radius: 99px;
    background: rgba(255, 255, 255, 0.15);
    overflow: hidden;
  }
  .meter-fill {
    height: 100%;
    background: #34D399;
    transition: width 0.12s linear;
  }

  /* Receipt Chips */
  .receipt-strip {
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
    margin-top: 14px;
  }
  .receipt-cell {
    background: rgba(255, 255, 255, 0.1);
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 10px;
    padding: 8px 14px;
  }
  .receipt-cell span {
    display: block;
    font-size: 0.7rem;
    color: rgba(255, 255, 255, 0.68);
    text-transform: uppercase;
    letter-spacing: 0.04em;
  }
  .receipt-cell strong {
    display: block;
    font-size: 1.15rem;
    font-weight: 700;
    margin-top: 2px;
    color: #FFFFFF;
  }

  /* Action Button Row */
  .action-bar {
    display: flex;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
    margin-top: 18px;
  }

  .btn-primary-gate {
    height: 40px;
    padding: 0 18px;
    background: #FFFFFF;
    color: #111827;
    border: 1px solid #FFFFFF;
    font-size: 0.85rem;
  }
  .btn-primary-gate:hover:not(:disabled) {
    background: #F3F4F6;
  }

  .btn-secondary-gate {
    height: 40px;
    padding: 0 14px;
    background: rgba(255, 255, 255, 0.08);
    color: #FFFFFF;
    border: 1px solid rgba(255, 255, 255, 0.24);
    font-size: 0.82rem;
  }
  .btn-secondary-gate:hover:not(:disabled) {
    background: rgba(255, 255, 255, 0.15);
    border-color: rgba(255, 255, 255, 0.4);
  }

  /* Sample Preset Bar */
  .preset-row {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
    margin-top: 14px;
    padding-top: 12px;
    border-top: 1px solid rgba(255, 255, 255, 0.1);
  }
  .preset-label {
    font-size: 0.74rem;
    color: rgba(255, 255, 255, 0.6);
    font-weight: 500;
  }
  .preset-chip {
    height: 28px;
    padding: 0 10px;
    border-radius: 7px;
    font-size: 0.74rem;
    background: rgba(255, 255, 255, 0.06);
    color: rgba(255, 255, 255, 0.85);
    border: 1px solid rgba(255, 255, 255, 0.16);
  }
  .preset-chip.selected {
    background: rgba(52, 211, 153, 0.18);
    border-color: #34D399;
    color: #FFFFFF;
  }

  /* Blue Line Corridor Map */
  .corridor-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    flex-wrap: wrap;
    margin-bottom: 14px;
  }
  .corridor-head h2 {
    margin: 0;
    font-size: 0.95rem;
    font-weight: 700;
  }

  .fare-summary {
    font-size: 0.8rem;
    color: var(--text-secondary);
    background: var(--bg-subtle);
    border: 1px solid var(--border-hairline);
    padding: 5px 10px;
    border-radius: 8px;
  }

  .rail-scroll {
    overflow-x: auto;
    padding-bottom: 6px;
  }

  .rail-list {
    display: flex;
    list-style: none;
    margin: 0;
    padding: 4px 0;
    min-width: max-content;
  }

  .rail-stop {
    position: relative;
    width: 74px;
  }

  .rail-line {
    position: absolute;
    left: 0;
    right: 0;
    top: 10px;
    height: 3px;
    background: var(--border-hairline);
  }
  .rail-line.active { background: var(--brand-blue); }

  .rail-btn {
    width: 100%;
    background: transparent;
    border: none;
    padding: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 7px;
    white-space: normal;
  }

  .node {
    position: relative;
    z-index: 2;
    width: 12px;
    height: 12px;
    margin-top: 5px;
    border-radius: 50%;
    background: var(--bg-surface);
    border: 2.5px solid var(--border-strong);
  }
  .node.active { border-color: var(--brand-blue); }
  .node.origin {
    width: 18px;
    height: 18px;
    margin-top: 2px;
    background: var(--brand-blue);
    border-color: var(--brand-blue);
  }
  .node.current {
    width: 18px;
    height: 18px;
    margin-top: 2px;
    background: var(--bg-surface);
    border: 3.5px solid var(--text-primary);
  }

  .stop-name {
    font-size: 0.7rem;
    line-height: 1.25;
    color: var(--text-muted);
    text-align: center;
    padding: 0 3px;
  }
  .stop-name.bold {
    color: var(--text-primary);
    font-weight: 700;
  }

  /* Commuter Directory Panel */
  .dir-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    margin-bottom: 14px;
  }
  .dir-head h2 {
    margin: 0;
    font-size: 0.95rem;
    font-weight: 700;
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .btn-enroll {
    height: 34px;
    padding: 0 12px;
    background: var(--brand-blue);
    color: #FFFFFF;
    border: 1px solid var(--brand-blue);
    font-size: 0.8rem;
  }
  .btn-enroll:hover { background: var(--brand-blue-hover); }

  .enroll-drawer {
    background: var(--bg-subtle);
    border: 1px solid var(--border-hairline);
    border-radius: 12px;
    padding: 14px;
    margin-bottom: 14px;
  }
  .enroll-drawer.hidden { display: none; }

  .form-lbl {
    display: block;
    font-size: 0.75rem;
    font-weight: 600;
    color: var(--text-secondary);
    margin-bottom: 5px;
  }

  .form-ctrl {
    width: 100%;
    height: 36px;
    background: var(--bg-surface);
    color: var(--text-primary);
    border: 1px solid var(--border-hairline);
    border-radius: 8px;
    padding: 0 10px;
    font-size: 0.85rem;
    margin-bottom: 10px;
    outline: none;
  }
  .form-ctrl:focus { border-color: var(--brand-blue); }

  .btn-save {
    width: 100%;
    height: 38px;
    background: var(--text-primary);
    color: var(--bg-surface);
    border: 1px solid var(--text-primary);
    font-size: 0.82rem;
  }

  .commuter-stack {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .commuter-card {
    border: 1px solid var(--border-hairline);
    border-radius: 12px;
    background: var(--bg-surface);
    padding: 10px 12px;
    transition: border-color 0.15s ease, background-color 0.15s ease;
  }
  .commuter-card.selected {
    border-color: var(--brand-blue);
    background: var(--brand-blue-soft);
  }

  .c-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    cursor: pointer;
  }

  .c-id-wrap {
    display: flex;
    align-items: center;
    gap: 8px;
    min-width: 0;
  }

  .dot-status {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--status-ok);
    flex-shrink: 0;
  }
  .dot-status.transit { background: var(--accent-amber); }

  .c-id {
    font-size: 0.88rem;
    font-weight: 700;
  }

  .c-bal {
    font-size: 0.9rem;
    font-weight: 700;
  }

  .c-meta {
    margin-top: 6px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    font-size: 0.74rem;
    color: var(--text-muted);
  }

  .c-actions {
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }

  .mini-btn {
    height: 24px;
    padding: 0 8px;
    border-radius: 6px;
    font-size: 0.72rem;
    background: var(--bg-surface);
    color: var(--text-secondary);
    border: 1px solid var(--border-hairline);
  }
  .mini-btn:hover { border-color: var(--border-strong); color: var(--text-primary); }
  .mini-btn.danger:hover { border-color: var(--status-err); color: var(--status-err); }

  .toast-bar {
    position: fixed;
    bottom: 20px;
    right: 24px;
    background: var(--text-primary);
    color: var(--bg-surface);
    padding: 10px 16px;
    border-radius: 10px;
    font-size: 0.82rem;
    font-weight: 600;
    box-shadow: var(--shadow-md);
    z-index: 100;
  }
</style>
</head>
<body>
<div class="shell">
  <!-- Header -->
  <header class="topbar">
    <div class="brand">
      <div class="brand-mark">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="3" width="16" height="16" rx="2"/><path d="M4 11h16"/><path d="M12 3v8"/><path d="m8 19-2 3"/><path d="m18 22-2-3"/><circle cx="8.5" cy="15" r="0.8" fill="currentColor"/><circle cx="15.5" cy="15" r="0.8" fill="currentColor"/></svg>
      </div>
      <div>
        <h1 class="brand-title">Palm Vein AFC Turnstile</h1>
        <div class="brand-sub">
          <span class="corridor-pill">BLUE LINE • 23 STATIONS</span>
          <span>Nagole — Raidurg Automated Fare Collection</span>
        </div>
      </div>
    </div>

    <div class="segmented" role="group" aria-label="Theme Switcher">
      <button id="btnThemeLight" class="seg-item" onclick="setTheme('light')">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M4.93 4.93l1.41 1.41m11.32 11.32 1.41 1.41M2 12h2m16 0h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></svg>
        White
      </button>
      <button id="btnThemeDark" class="seg-item" onclick="setTheme('dark')">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/></svg>
        Black
      </button>
    </div>
  </header>

  <main class="grid-main">
    <!-- Left Column: Gate Terminal & Corridor -->
    <section>
      <div class="gate-bar">
        <div class="segmented" role="group" aria-label="Gate Direction">
          <button id="btnModeEntry" class="seg-item" onclick="setMode('ENTRY')">Entry Gate</button>
          <button id="btnModeExit" class="seg-item" onclick="setMode('EXIT')">Exit Gate</button>
        </div>

        <div class="station-picker">
          <label for="gateSelect">Active Terminal</label>
          <select id="gateSelect" class="station-select" onchange="setGate(this.value)"></select>
        </div>
      </div>

      <!-- Turnstile Console -->
      <div id="turnstileBox" class="turnstile" data-state="idle">
        <div class="turnstile-grid">
          <div id="apertureBox" class="aperture">
            <div class="reticle"></div>
            <div id="apertureContent"></div>
            <div id="laserBeam" class="laser-beam" style="display:none;"></div>
          </div>

          <div>
            <p id="statusKicker" class="status-kicker"></p>
            <h2 id="gateHeadline" class="gate-headline"></h2>
            <p id="gateCopy" class="gate-copy"></p>

            <div id="scanMeter" class="scan-meter" style="display:none;">
              <div class="meter-track"><div id="meterFill" class="meter-fill" style="width:0%"></div></div>
              <div id="meterLabel" class="mono" style="font-size:0.75rem; color:rgba(255,255,255,0.75); margin-top:6px;"></div>
            </div>

            <div id="receiptStrip" class="receipt-strip" style="display:none;"></div>

            <div class="action-bar">
              <button id="btnPrimaryScan" class="btn-primary-gate" onclick="startScan()"></button>
              <button id="btnCameraToggle" class="btn-secondary-gate" onclick="toggleCamera()"></button>
              <label class="btn-secondary-gate btn-label">
                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>
                <span id="uploadBtnText">Upload Frame</span>
                <input type="file" accept="image/*" style="display:none;" onchange="handleLiveUpload(this)" />
              </label>
              <button id="btnQuickFix" class="btn-secondary-gate" style="display:none;" onclick="runQuickFix()"></button>
            </div>

            <div class="preset-row">
              <span class="preset-label">Optical Sensor Feed:</span>
              <button id="presetMatched" class="preset-chip selected" onclick="selectPreset('MATCHED')">Enrolled Palm (Match)</button>
              <button id="presetMismatch" class="preset-chip" onclick="selectPreset('MISMATCH')">Unregistered Palm (Reject)</button>
            </div>
          </div>
        </div>
      </div>

      <!-- Blue Line Corridor Map -->
      <div class="card">
        <div class="corridor-head">
          <h2>Blue Line Route &amp; Tariff Map</h2>
          <div id="fareSummary" class="fare-summary mono"></div>
        </div>
        <div class="rail-scroll">
          <ol id="railList" class="rail-list"></ol>
        </div>
      </div>
    </section>

    <!-- Right Column: Commuter Directory -->
    <aside class="card">
      <div class="dir-head">
        <h2>
          <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="var(--brand-blue)" stroke-width="2"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>
          Commuters (<span id="commuterCount" class="mono">0</span>)
        </h2>
        <button id="btnToggleEnroll" class="btn-enroll" onclick="toggleEnrollDrawer()">+ Enroll</button>
      </div>

      <!-- Focus-Safe Persistent Enrollment Form -->
      <div id="enrollDrawer" class="enroll-drawer hidden">
        <label class="form-lbl" for="inpCommuterId">Commuter ID</label>
        <input id="inpCommuterId" class="form-ctrl mono" type="text" placeholder="HYD-1003" />

        <label class="form-lbl" for="inpWalletBal">Initial Wallet Balance (₹)</label>
        <input id="inpWalletBal" class="form-ctrl mono" type="number" min="0" max="10000" step="50" value="500" />

        <label class="form-lbl" for="inpEnrollPalm">Biometric Palm Sample (Optional)</label>
        <input id="inpEnrollPalm" class="form-ctrl" type="file" accept="image/*" style="padding-top:5px;" onchange="handleEnrollUpload(this)" />

        <p id="enrollError" style="display:none; color:var(--status-err); font-size:0.76rem; font-weight:600; margin:0 0 8px 0;"></p>
        <button class="btn-save" onclick="submitEnrollment()">Register Biometric Profile</button>
      </div>

      <ul id="commuterStack" class="commuter-stack"></ul>
    </aside>
  </main>
</div>

<div id="toastBar" class="toast-bar" style="display:none;"></div>

<script>
const STATIONS = [
  "Nagole", "Uppal", "Stadium", "NGRI", "Habsiguda", "Tarnaka", "Mettuguda",
  "Secunderabad East", "Parade Grounds", "Paradise", "Rasoolpura", "Prakash Nagar",
  "Begumpet", "Ameerpet", "Madhura Nagar", "Yusufguda", "Road No. 5 Jubilee Hills",
  "Jubilee Hills Check Post", "Peddamma Gudi", "Madhapur", "Durgam Cheruvu",
  "Hitec City", "Raidurg"
];

const STORE_KEY = "hm_afc_pro_v1";
const THEME_KEY = "hm_afc_pro_theme";

let state = {
  theme: localStorage.getItem(THEME_KEY) || "light",
  commuters: JSON.parse(localStorage.getItem(STORE_KEY) || "null") || [
    { id: "HYD-1001", balance: 500, status: "Registered", entryStation: null, lastAction: "Enrolled 10:00 AM", sig: "PRESET_A" },
    { id: "HYD-1002", balance: 120, status: "Registered", entryStation: null, lastAction: "Enrolled 10:05 AM", sig: "PRESET_B" }
  ],
  selectedId: "HYD-1001",
  mode: "ENTRY",
  gate: "Nagole",
  sensorFeed: "MATCHED", // MATCHED | MISMATCH | UPLOADED | CAMERA
  uploadedLiveSig: "",
  uploadedLiveName: "",
  enrollSig: "",
  cameraStream: null,
  decision: {
    kind: "idle",
    title: "Ready for palm scan",
    detail: "Place palm 8–12 cm above the optical sensor to authenticate.",
    quickFix: null
  },
  busy: false,
  progress: 0
};

document.documentElement.setAttribute("data-theme", state.theme);

function escapeHtml(s) {
  return String(s ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function saveStore() {
  localStorage.setItem(STORE_KEY, JSON.stringify(state.commuters));
}

function inr(v) {
  return "₹" + Number(v).toLocaleString("en-IN");
}

function timeNow() {
  return new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

let toastHandle = null;
function notify(msg) {
  const el = document.getElementById("toastBar");
  el.textContent = msg;
  el.style.display = "block";
  if (toastHandle) clearTimeout(toastHandle);
  toastHandle = setTimeout(() => { el.style.display = "none"; }, 3000);
}

function computeGreenHash(file, callback) {
  const reader = new FileReader();
  reader.onload = (e) => {
    const img = new Image();
    img.onload = () => {
      const c = document.createElement("canvas");
      c.width = 16;
      c.height = 16;
      const ctx = c.getContext("2d");
      ctx.drawImage(img, 0, 0, 16, 16);
      const px = ctx.getImageData(0, 0, 16, 16).data;
      const greens = [];
      let sum = 0;
      for (let i = 0; i < px.length; i += 4) {
        greens.push(px[i + 1]);
        sum += px[i + 1];
      }
      const mean = sum / greens.length;
      callback(greens.map(g => (g >= mean ? "1" : "0")).join(""));
    };
    img.src = e.target.result;
  };
  reader.readAsDataURL(file);
}

function hashSimilarity(a, b) {
  if (!a || !b || a.length !== b.length) return 0;
  let hits = 0;
  for (let i = 0; i < a.length; i++) if (a[i] === b[i]) hits++;
  return Math.round((hits / a.length) * 100);
}

function setTheme(t) {
  state.theme = t;
  localStorage.setItem(THEME_KEY, t);
  document.documentElement.setAttribute("data-theme", t);
  renderAll();
}

function setMode(m) {
  if (state.busy) return;
  state.mode = m;
  state.decision = { kind: "idle", title: "Ready for palm scan", detail: "Place palm 8–12 cm above the optical sensor to authenticate.", quickFix: null };
  renderAll();
}

function setGate(st) {
  if (state.busy) return;
  state.gate = st;
  state.decision = { kind: "idle", title: "Ready for palm scan", detail: "Place palm 8–12 cm above the optical sensor to authenticate.", quickFix: null };
  renderAll();
}

function selectPreset(type) {
  if (state.busy) return;
  state.sensorFeed = type;
  state.uploadedLiveName = "";
  state.uploadedLiveSig = "";
  renderAll();
}

function handleLiveUpload(inp) {
  const f = inp.files && inp.files[0];
  if (!f) return;
  computeGreenHash(f, (sig) => {
    state.sensorFeed = "UPLOADED";
    state.uploadedLiveName = f.name;
    state.uploadedLiveSig = sig;
    state.decision = { kind: "idle", title: "Frame loaded", detail: `Ready to verify ${f.name} against enrolled template.`, quickFix: null };
    renderAll();
  });
}

function handleEnrollUpload(inp) {
  const f = inp.files && inp.files[0];
  if (!f) return;
  computeGreenHash(f, (sig) => { state.enrollSig = sig; });
}

async function toggleCamera() {
  if (state.cameraStream) {
    state.cameraStream.getTracks().forEach(t => t.stop());
    state.cameraStream = null;
    state.sensorFeed = "MATCHED";
    renderAll();
    return;
  }
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "user" } });
    state.cameraStream = stream;
    state.sensorFeed = "CAMERA";
    renderAll();
  } catch (err) {
    notify("Camera unavailable in browser. Use sample presets or upload a frame.");
  }
}

function toggleEnrollDrawer() {
  const drawer = document.getElementById("enrollDrawer");
  const isHidden = drawer.classList.contains("hidden");
  if (isHidden) {
    const maxNum = state.commuters.reduce((m, c) => Math.max(m, Number(c.id.replace("HYD-", "")) || 0), 1000);
    document.getElementById("inpCommuterId").value = `HYD-${maxNum + 1}`;
    document.getElementById("inpWalletBal").value = "500";
    document.getElementById("enrollError").style.display = "none";
    drawer.classList.remove("hidden");
    document.getElementById("btnToggleEnroll").textContent = "Close";
  } else {
    drawer.classList.add("hidden");
    document.getElementById("btnToggleEnroll").textContent = "+ Enroll";
  }
}

function submitEnrollment() {
  const id = document.getElementById("inpCommuterId").value.trim().toUpperCase();
  const bal = Number(document.getElementById("inpWalletBal").value);
  const errEl = document.getElementById("enrollError");

  if (!/^HYD-\d{3,}$/.test(id)) {
    errEl.textContent = "Enter ID in format HYD-1003.";
    errEl.style.display = "block";
    return;
  }
  if (!Number.isFinite(bal) || bal < 0 || bal > 10000) {
    errEl.textContent = "Wallet balance must be between ₹0 and ₹10,000.";
    errEl.style.display = "block";
    return;
  }
  if (state.commuters.some(c => c.id === id)) {
    errEl.textContent = `${id} is already registered.`;
    errEl.style.display = "block";
    return;
  }

  state.commuters.push({
    id,
    balance: bal,
    status: "Registered",
    entryStation: null,
    lastAction: `Enrolled ${timeNow()}`,
    sig: state.enrollSig || `PRESET_${id}`
  });
  state.commuters.sort((a, b) => a.id.localeCompare(b.id));
  saveStore();

  state.selectedId = id;
  state.mode = "ENTRY";
  state.enrollSig = "";
  document.getElementById("inpEnrollPalm").value = "";
  document.getElementById("enrollDrawer").classList.add("hidden");
  document.getElementById("btnToggleEnroll").textContent = "+ Enroll";
  state.decision = { kind: "idle", title: "Profile registered", detail: `${id} enrolled with ${inr(bal)}. Present palm to scan.`, quickFix: null };
  notify(`${id} enrolled.`);
  renderAll();
}

function pickCommuter(id) {
  if (state.busy) return;
  const c = state.commuters.find(x => x.id === id);
  if (!c) return;
  state.selectedId = id;
  state.mode = c.status === "In Transit" ? "EXIT" : "ENTRY";
  state.decision = { kind: "idle", title: "Ready for palm scan", detail: "Place palm 8–12 cm above the optical sensor to authenticate.", quickFix: null };
  renderAll();
}

function addBalance(id, amount) {
  if (state.busy) return;
  const c = state.commuters.find(x => x.id === id);
  if (!c) return;
  c.balance += amount;
  c.lastAction = `Top-up ${inr(amount)} • ${timeNow()}`;
  saveStore();
  if (state.selectedId === id) {
    state.decision = { kind: "idle", title: "Wallet credited", detail: `New balance: ${inr(c.balance)}. Ready to scan.`, quickFix: null };
  }
  notify(`Added ${inr(amount)} to ${id}.`);
  renderAll();
}

function deleteCommuter(id) {
  if (state.busy) return;
  state.commuters = state.commuters.filter(c => c.id !== id);
  saveStore();
  if (state.selectedId === id) {
    state.selectedId = state.commuters[0]?.id || "";
    state.decision = { kind: "idle", title: "Ready for palm scan", detail: "Select or enroll a commuter profile.", quickFix: null };
  }
  notify(`${id} removed.`);
  renderAll();
}

function runQuickFix() {
  const fix = state.decision.quickFix;
  if (!fix) return;
  if (fix === "TOPUP") addBalance(state.selectedId, 100);
  if (fix === "TO_EXIT") setMode("EXIT");
  if (fix === "TO_ENTRY") setMode("ENTRY");
}

function startScan() {
  const c = state.commuters.find(x => x.id === state.selectedId);
  if (!c || state.busy) return;

  state.busy = true;
  state.progress = 0;
  state.decision = { kind: "scanning", title: "Scanning palm veins...", detail: "Capturing NIR vascular pattern and verifying liveness.", quickFix: null };
  renderAll();

  const timer = setInterval(() => {
    state.progress += Math.floor(Math.random() * 22) + 18;
    if (state.progress >= 100) {
      state.progress = 100;
      clearInterval(timer);
      evaluateTurnstile(c);
    } else {
      document.getElementById("meterFill").style.width = state.progress + "%";
      document.getElementById("meterLabel").textContent = `Vascular feature extraction: ${state.progress}%`;
    }
  }, 110);
}

function evaluateTurnstile(c) {
  // 1. Biometric Verification (Fail-Closed)
  if (state.sensorFeed === "MISMATCH") {
    state.decision = {
      kind: "denied",
      title: "Biometric mismatch",
      detail: `Subcutaneous vein pattern did not match ${c.id} (confidence 18%, threshold 78%).`,
      quickFix: null
    };
    state.busy = false;
    return renderAll();
  }

  if (state.sensorFeed === "UPLOADED" && c.sig.length === 256) {
    const sim = hashSimilarity(state.uploadedLiveSig, c.sig);
    if (sim < 78) {
      state.decision = {
        kind: "denied",
        title: "Biometric mismatch",
        detail: `Uploaded palm match for ${c.id} was ${sim}% (minimum 78% required).`,
        quickFix: null
      };
      state.busy = false;
      return renderAll();
    }
  }

  // 2. Metro AFC Business Rules
  if (state.mode === "ENTRY") {
    if (c.status === "In Transit") {
      state.decision = {
        kind: "denied",
        title: "Already in transit",
        detail: `${c.id} tapped in at ${c.entryStation}. Complete exit before re-entering.`,
        quickFix: "TO_EXIT"
      };
    } else if (c.balance < 10) {
      state.decision = {
        kind: "denied",
        title: "Insufficient entry balance",
        detail: `Minimum ₹10 required to enter. Current wallet balance: ${inr(c.balance)}.`,
        quickFix: "TOPUP"
      };
    } else {
      c.status = "In Transit";
      c.entryStation = state.gate;
      c.lastAction = `Entered ${state.gate} • ${timeNow()}`;
      saveStore();
      state.mode = "EXIT";
      state.decision = {
        kind: "approved",
        title: "Gate unlocked — Proceed",
        detail: `Authenticated ${c.id} at ${state.gate}. Select destination station to tap out.`,
        quickFix: null
      };
    }
  } else {
    if (c.status !== "In Transit" || !c.entryStation) {
      state.decision = {
        kind: "denied",
        title: "No active entry record",
        detail: `${c.id} has not tapped in at an entry gate.`,
        quickFix: "TO_ENTRY"
      };
    } else if (c.entryStation === state.gate) {
      state.decision = {
        kind: "denied",
        title: "Same-station exit blocked",
        detail: `Origin and exit gates are both ${state.gate}. Choose a destination station.`,
        quickFix: null
      };
    } else {
      const stopsCount = Math.abs(STATIONS.indexOf(state.gate) - STATIONS.indexOf(c.entryStation));
      const fare = Math.min(60, 10 + stopsCount * 4);
      if (c.balance < fare) {
        state.decision = {
          kind: "denied",
          title: "Insufficient balance for exit",
          detail: `Trip fare from ${c.entryStation} is ${inr(fare)}; wallet holds ${inr(c.balance)}.`,
          quickFix: "TOPUP"
        };
      } else {
        const origin = c.entryStation;
        c.balance -= fare;
        c.status = "Registered";
        c.entryStation = null;
        c.lastAction = `Exited ${state.gate} (-${inr(fare)}) • ${timeNow()}`;
        saveStore();
        state.mode = "ENTRY";
        state.decision = {
          kind: "approved",
          title: "Gate unlocked — Thank you",
          detail: `Journey ${origin} → ${state.gate} (${stopsCount} stops) settled.`,
          fare,
          balanceAfter: c.balance,
          quickFix: null
        };
      }
    }
  }

  state.busy = false;
  renderAll();
}

function renderAll() {
  // Theme buttons
  document.getElementById("btnThemeLight").classList.toggle("active", state.theme === "light");
  document.getElementById("btnThemeDark").classList.toggle("active", state.theme === "dark");

  // Mode buttons
  const btnEntry = document.getElementById("btnModeEntry");
  const btnExit = document.getElementById("btnModeExit");
  btnEntry.classList.toggle("active", state.mode === "ENTRY");
  btnExit.classList.toggle("active", state.mode === "EXIT");
  btnEntry.disabled = state.busy;
  btnExit.disabled = state.busy;

  // Station dropdown
  const sel = document.getElementById("gateSelect");
  if (sel.options.length === 0) {
    STATIONS.forEach(s => {
      const opt = document.createElement("option");
      opt.value = s;
      opt.textContent = s;
      sel.appendChild(opt);
    });
  }
  sel.value = state.gate;
  sel.disabled = state.busy;

  // Turnstile state & aperture
  const selected = state.commuters.find(c => c.id === state.selectedId);
  const k = state.decision.kind;
  const turnstile = document.getElementById("turnstileBox");
  turnstile.setAttribute("data-state", k);

  const aperture = document.getElementById("apertureBox");
  aperture.classList.toggle("scanning", k === "scanning");
  document.getElementById("laserBeam").style.display = k === "scanning" ? "block" : "none";

  const apContent = document.getElementById("apertureContent");
  if (state.cameraStream) {
    if (!apContent.querySelector("video")) {
      apContent.innerHTML = `<video id="camVid" autoplay playsinline muted></video>`;
    }
    const vid = document.getElementById("camVid");
    if (vid && vid.srcObject !== state.cameraStream) vid.srcObject = state.cameraStream;
  } else if (k === "approved") {
    apContent.innerHTML = `<svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="#34D399" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/></svg>`;
  } else if (k === "denied") {
    apContent.innerHTML = `<svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="#F87171" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="15" y1="9" x2="9" y2="15"/><line x1="9" y1="9" x2="15" y2="15"/></svg>`;
  } else {
    apContent.innerHTML = `<svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="rgba(255,255,255,0.85)" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M18 11V6a2 2 0 0 0-2-2 2 2 0 0 0-2 2"/><path d="M14 10V4a2 2 0 0 0-2-2 2 2 0 0 0-2 2v2"/><path d="M10 10.5V6a2 2 0 0 0-2-2 2 2 0 0 0-2 2v8"/><path d="M18 8a2 2 0 1 1 4 0v6a8 8 0 0 1-8 8h-2c-2.8 0-4.5-.86-5.99-2.34l-3.6-3.6a2 2 0 0 1 2.83-2.82L7 15"/></svg>`;
  }

  // Kicker, Headline, Copy
  const kicker = document.getElementById("statusKicker");
  if (selected) {
    kicker.innerHTML = `
      <span class="kicker-badge mono">${escapeHtml(selected.id)}</span>
      <span class="mono">${inr(selected.balance)}</span>
      <span>•</span>
      <span>${state.mode === "ENTRY" ? "Tap In" : "Tap Out"} @ <strong>${escapeHtml(state.gate)}</strong></span>
    `;
  } else {
    kicker.innerHTML = `<span class="kicker-badge">NO ACTIVE PROFILE</span>`;
  }

  document.getElementById("gateHeadline").textContent = selected ? state.decision.title : "Select a commuter";
  document.getElementById("gateCopy").textContent = selected ? state.decision.detail : "Choose a profile on the right or enroll a new palm template.";

  // Scan meter
  const meter = document.getElementById("scanMeter");
  meter.style.display = k === "scanning" ? "block" : "none";
  if (k === "scanning") {
    document.getElementById("meterFill").style.width = state.progress + "%";
    document.getElementById("meterLabel").textContent = `Vascular feature extraction: ${state.progress}%`;
  }

  // Receipt strip
  const receipt = document.getElementById("receiptStrip");
  if (state.decision.fare !== undefined) {
    receipt.style.display = "flex";
    receipt.innerHTML = `
      <div class="receipt-cell"><span>Fare Deducted</span><strong class="mono">${inr(state.decision.fare)}</strong></div>
      <div class="receipt-cell"><span>Remaining Balance</span><strong class="mono">${inr(state.decision.balanceAfter)}</strong></div>
    `;
  } else {
    receipt.style.display = "none";
  }

  // Action buttons
  const btnScan = document.getElementById("btnPrimaryScan");
  btnScan.disabled = !selected || state.busy;
  btnScan.innerHTML = `
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M3 7V5a2 2 0 0 1 2-2h2"/><path d="M17 3h2a2 2 0 0 1 2 2v2"/><path d="M21 17v2a2 2 0 0 1-2 2h-2"/><path d="M7 21H5a2 2 0 0 1-2-2v-2"/><line x1="7" y1="12" x2="17" y2="12"/></svg>
    <span>${state.busy ? "Verifying..." : (state.mode === "ENTRY" ? "Scan Palm to Enter" : "Scan Palm to Exit")}</span>
  `;

  const btnCam = document.getElementById("btnCameraToggle");
  btnCam.disabled = state.busy;
  btnCam.innerHTML = `
    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14.5 4h-5L7 7H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-3l-2.5-3z"/><circle cx="12" cy="13" r="3"/></svg>
    <span>${state.cameraStream ? "Stop Camera" : "Live Camera"}</span>
  `;

  document.getElementById("uploadBtnText").textContent = state.uploadedLiveName ? state.uploadedLiveName : "Upload Frame";

  const btnFix = document.getElementById("btnQuickFix");
  if (state.decision.quickFix) {
    btnFix.style.display = "inline-flex";
    btnFix.textContent = state.decision.quickFix === "TOPUP"
      ? "Quick Top-Up +₹100"
      : (state.decision.quickFix === "TO_EXIT" ? "Switch to Exit Gate" : "Switch to Entry Gate");
  } else {
    btnFix.style.display = "none";
  }

  // Preset chips
  document.getElementById("presetMatched").classList.toggle("selected", state.sensorFeed === "MATCHED");
  document.getElementById("presetMismatch").classList.toggle("selected", state.sensorFeed === "MISMATCH");

  // Corridor Map
  const entryIdx = selected?.entryStation ? STATIONS.indexOf(selected.entryStation) : -1;
  const gateIdx = STATIONS.indexOf(state.gate);
  const lo = entryIdx >= 0 ? Math.min(entryIdx, gateIdx) : -1;
  const hi = entryIdx >= 0 ? Math.max(entryIdx, gateIdx) : -1;

  const summary = document.getElementById("fareSummary");
  if (state.mode === "EXIT" && selected?.entryStation) {
    const n = Math.abs(gateIdx - entryIdx);
    const est = Math.min(60, 10 + n * 4);
    summary.textContent = `${selected.entryStation} → ${state.gate} • ${n} stops • ${inr(est)}`;
  } else {
    summary.textContent = "Tariff: ₹10 base + ₹4/stop (Max ₹60)";
  }

  const rail = document.getElementById("railList");
  rail.innerHTML = STATIONS.map((s, i) => {
    const activeSeg = lo >= 0 && i >= lo && i <= hi;
    const isOrigin = i === entryIdx;
    const isCurrent = i === gateIdx;
    const nodeCls = isCurrent ? "node current" : (isOrigin ? "node origin" : (activeSeg ? "node active" : "node"));
    return `
      <li class="rail-stop">
        <span class="rail-line ${activeSeg ? "active" : ""}"></span>
        <button class="rail-btn" ${state.busy ? "disabled" : ""} onclick="setGate('${s.replace(/'/g, "\\'")}')">
          <span class="${nodeCls}"></span>
          <span class="stop-name ${(isOrigin || isCurrent) ? "bold" : ""}">${escapeHtml(s)}</span>
        </button>
      </li>
    `;
  }).join("");

  // Commuter Directory
  document.getElementById("commuterCount").textContent = state.commuters.length;
  const stack = document.getElementById("commuterStack");
  if (state.commuters.length === 0) {
    stack.innerHTML = `<li style="text-align:center; padding:24px 12px; color:var(--text-muted); font-size:0.84rem; border:1px dashed var(--border-hairline); border-radius:12px;">No commuters enrolled. Click <strong>+ Enroll</strong> above to create a profile.</li>`;
  } else {
    stack.innerHTML = state.commuters.map(c => {
      const isSel = c.id === state.selectedId;
      const inTransit = c.status === "In Transit";
      const subText = inTransit ? `In transit from ${c.entryStation}` : c.lastAction;
      return `
        <li class="commuter-card ${isSel ? "selected" : ""}">
          <div class="c-top" onclick="pickCommuter('${escapeHtml(c.id)}')">
            <div class="c-id-wrap">
              <span class="dot-status ${inTransit ? "transit" : ""}"></span>
              <span class="c-id mono">${escapeHtml(c.id)}</span>
            </div>
            <span class="c-bal mono">${inr(c.balance)}</span>
          </div>
          <div class="c-meta">
            <span style="white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">${escapeHtml(subText)}</span>
            <div class="c-actions">
              <button class="mini-btn mono" onclick="addBalance('${escapeHtml(c.id)}', 100)">+₹100</button>
              <button class="mini-btn danger" onclick="deleteCommuter('${escapeHtml(c.id)}')" title="Remove">×</button>
            </div>
          </div>
        </li>
      `;
    }).join("");
  }
}

renderAll();
</script>
</body>
</html>
"""

components.html(HTML_APP, height=880, scrolling=True)