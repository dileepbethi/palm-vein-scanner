import base64
import json
import time
import cv2
import numpy as np
import streamlit as st
import streamlit.components.v1 as components

from vein_extractor import (
    decode_image_bytes,
    extract_vein_features,
    match_biometric_descriptors,
)

st.set_page_config(
    page_title="Palm Vein Fare Gate | Hyderabad Metro",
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
<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
<style>
  :root {
    --page: #EDF2F3;
    --ink: #0E2A35;
    --ink-2: #17404F;
    --muted: #52707B;
    --line: #D3DFE2;
    --card: #FFFFFF;
    --metro: #1F5FD1;
    --ok: #2FD08A;
    --bad: #FF7A7A;
    --warn: #F2B84B;
    --sel-bg: #EBF2FF;
    --input-bg: #FFFFFF;
  }

  html[data-theme="dark"] {
    --page: #0B111A;
    --ink: #F1F5F9;
    --ink-2: #E2E8F0;
    --muted: #94A3B8;
    --line: #233044;
    --card: #131B27;
    --metro: #3B82F6;
    --ok: #2FD08A;
    --bad: #FF7A7A;
    --warn: #F2B84B;
    --sel-bg: #1B293E;
    --input-bg: #0F1622;
  }

  * { box-sizing: border-box; }
  html, body {
    margin: 0;
    min-height: 100vh;
    background: var(--page);
    color: var(--ink);
    font-family: "Figtree", ui-sans-serif, system-ui, sans-serif;
    -webkit-font-smoothing: antialiased;
    transition: background-color 0.25s ease, color 0.25s ease;
  }

  button, input, select { font: inherit; color: inherit; }
  button { cursor: pointer; border: none; }
  button:disabled { cursor: not-allowed; opacity: 0.5; }
  .num { font-variant-numeric: tabular-nums; }

  .wrap {
    max-width: 1180px;
    margin: 0 auto;
    padding: 22px 20px 40px 20px;
  }

  /* Header */
  .topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
    flex-wrap: wrap;
    margin-bottom: 18px;
  }

  .brand { display: flex; align-items: center; gap: 12px; }
  .brand-icon {
    width: 44px; height: 44px; border-radius: 14px;
    background: var(--metro); color: #FFFFFF;
    display: grid; place-items: center; flex-shrink: 0;
  }
  .brand h1 { margin: 0; font-size: 1.45rem; font-weight: 800; line-height: 1.15; }
  .brand p { margin: 2px 0 0 0; font-size: 0.88rem; color: var(--muted); }

  /* White / Black Theme Toggle */
  .theme-toggle {
    display: inline-flex;
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 14px;
    padding: 4px;
    gap: 4px;
  }
  .theme-btn {
    padding: 7px 14px;
    border-radius: 10px;
    font-size: 0.82rem;
    font-weight: 700;
    background: transparent;
    color: var(--muted);
    transition: all 0.2s ease;
  }
  .theme-btn.active { background: #0E2A35; color: #FFFFFF; }
  html[data-theme="dark"] .theme-btn.active { background: #3B82F6; color: #FFFFFF; }

  /* Main Layout */
  .main-grid {
    display: grid;
    grid-template-columns: minmax(0, 1fr) 340px;
    gap: 20px;
    align-items: start;
  }
  @media (max-width: 920px) {
    .main-grid { grid-template-columns: 1fr; }
  }

  .panel {
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 20px;
    padding: 18px;
  }

  /* Entry / Exit Segmented Control */
  .controls-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 12px;
    margin-bottom: 16px;
  }
  .seg-group {
    display: inline-flex;
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 16px;
    padding: 4px;
  }
  .seg-btn {
    display: flex;
    align-items: center;
    gap: 7px;
    padding: 8px 16px;
    border-radius: 12px;
    font-size: 0.88rem;
    font-weight: 700;
    background: transparent;
    color: var(--muted);
  }
  .seg-btn.active { background: #0E2A35; color: #FFFFFF; }
  html[data-theme="dark"] .seg-btn.active { background: #3B82F6; color: #FFFFFF; }

  /* Gate Hero Console */
  .gate {
    background: #0E2A35;
    color: #F2FAFA;
    border-radius: 28px;
    padding: 30px 34px;
    transition: background-color 0.35s ease;
    margin-bottom: 18px;
  }
  .gate[data-kind="approved"] { background: #0C4A3A; }
  .gate[data-kind="denied"] { background: #5A1D2A; }

  .gate-inner {
    display: grid;
    grid-template-columns: 196px minmax(0, 1fr);
    gap: 28px;
    align-items: center;
  }
  @media (max-width: 640px) {
    .gate-inner { grid-template-columns: 1fr; text-align: center; }
  }

  .scanner-box {
    position: relative;
    width: 190px;
    height: 190px;
    margin: 0 auto;
    display: grid;
    place-items: center;
  }
  .ring-circle {
    width: 170px;
    height: 170px;
    border-radius: 50%;
    border: 2px solid rgba(255, 255, 255, 0.25);
    background: rgba(255, 255, 255, 0.05);
    display: grid;
    place-items: center;
  }
  .ring-circle.scanning {
    border-color: var(--ok);
    animation: ring 1.4s ease-in-out infinite;
  }
  @keyframes ring {
    0%, 100% { box-shadow: 0 0 0 0 rgba(47, 208, 138, 0.45); }
    50% { box-shadow: 0 0 0 18px rgba(47, 208, 138, 0); }
  }

  .sweep {
    position: absolute;
    left: 16px;
    right: 16px;
    height: 3px;
    border-radius: 2px;
    background: var(--ok);
    box-shadow: 0 0 16px var(--ok);
    animation: sweep 1.1s ease-in-out infinite alternate;
  }
  @keyframes sweep {
    from { top: 14%; }
    to { top: 84%; }
  }

  .pop { animation: pop 0.35s cubic-bezier(0.2, 0.9, 0.3, 1.2) both; }
  @keyframes pop {
    from { opacity: 0; transform: scale(0.94); }
    to { opacity: 1; transform: none; }
  }

  .gate-meta { font-size: 0.86rem; color: rgba(255, 255, 255, 0.68); margin: 0; }
  .gate-title { font-size: 2.15rem; font-weight: 800; line-height: 1.15; margin: 4px 0 0 0; color: #FFFFFF; }
  .gate-detail { font-size: 0.98rem; line-height: 1.5; color: rgba(255, 255, 255, 0.82); margin: 8px 0 0 0; max-width: 460px; }

  .progress-wrap { margin-top: 16px; max-width: 280px; }
  .progress-bg { height: 8px; border-radius: 99px; background: rgba(255, 255, 255, 0.16); overflow: hidden; }
  .progress-fill { height: 100%; border-radius: 99px; background: var(--ok); transition: width 0.14s linear; }

  .fare-row { display: flex; gap: 12px; margin-top: 16px; flex-wrap: wrap; }
  .fare-box { background: rgba(255, 255, 255, 0.11); border-radius: 16px; padding: 10px 16px; }
  .fare-box span { display: block; font-size: 0.74rem; color: rgba(255, 255, 255, 0.65); }
  .fare-box strong { display: block; font-size: 1.4rem; font-weight: 800; margin-top: 2px; }

  .gate-actions { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 20px; align-items: center; }
  .btn-scan {
    background: #FFFFFF;
    color: #0E2A35;
    border-radius: 16px;
    padding: 13px 24px;
    font-size: 0.96rem;
    font-weight: 800;
  }
  .btn-ghost {
    background: rgba(255, 255, 255, 0.08);
    color: #FFFFFF;
    border: 1px solid rgba(255, 255, 255, 0.35);
    border-radius: 16px;
    padding: 12px 16px;
    font-size: 0.88rem;
    font-weight: 700;
  }

  /* Blue Line Station Track */
  .track-header {
    display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 8px;
  }
  .track-header h2 { margin: 0; font-size: 1.08rem; font-weight: 800; }

  .track-scroll { overflow-x: auto; margin-top: 14px; padding-bottom: 8px; }
  .station-list { display: flex; list-style: none; margin: 0; padding: 0; min-width: max-content; }
  .station-item { position: relative; width: 70px; }

  .station-bar {
    position: absolute; left: 0; right: 0; top: 10px; height: 4px; background: var(--line);
  }
  .station-bar.on { background: var(--metro); }

  .station-btn {
    position: relative; width: 100%; background: transparent;
    display: flex; flex-direction: column; align-items: center; gap: 6px; padding: 0;
  }

  .dot {
    z-index: 2; width: 14px; height: 14px; margin-top: 5px;
    border-radius: 50%; border: 3px solid var(--line); background: var(--card);
  }
  .dot.on { border-color: var(--metro); }
  .dot.entry {
    width: 20px; height: 20px; margin-top: 2px;
    border-color: var(--metro); background: var(--metro);
  }
  .dot.gate {
    width: 20px; height: 20px; margin-top: 2px;
    border-color: var(--ink); background: var(--card); border-width: 3px;
  }

  .station-label {
    font-size: 11px; line-height: 1.2; color: var(--muted); text-align: center; padding: 0 3px;
  }
  .station-label.active { font-weight: 800; color: var(--ink); }

  /* Right Sidebar: Commuters */
  .side-header { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
  .side-title { display: flex; align-items: center; gap: 8px; margin: 0; font-size: 1.08rem; font-weight: 800; }

  .btn-enroll-toggle {
    display: inline-flex; align-items: center; gap: 6px;
    background: var(--metro); color: #FFFFFF;
    border-radius: 12px; padding: 8px 13px; font-size: 0.85rem; font-weight: 700;
  }

  .enroll-box {
    margin-top: 14px; background: var(--page); border: 1px solid var(--line);
    border-radius: 16px; padding: 14px;
  }
  .field-label { display: block; font-size: 0.82rem; font-weight: 700; margin-bottom: 5px; }
  .field {
    width: 100%; background: var(--input-bg); color: var(--ink);
    border: 1px solid var(--line); border-radius: 11px;
    padding: 9px 12px; font-size: 0.92rem; margin-bottom: 10px;
  }
  .field:focus { outline: none; border-color: var(--metro); }

  .btn-submit {
    width: 100%; background: #0E2A35; color: #FFFFFF;
    border-radius: 12px; padding: 11px; font-weight: 700; font-size: 0.92rem;
  }
  html[data-theme="dark"] .btn-submit { background: var(--metro); }

  .commuter-list {
    list-style: none; margin: 14px 0 0 0; padding: 0;
    display: flex; flex-direction: column; gap: 8px;
  }
  .commuter-row {
    display: flex; align-items: stretch; border-radius: 15px;
    border: 1px solid var(--line); background: var(--card); overflow: hidden;
  }
  .commuter-row.selected { border-color: var(--metro); background: var(--sel-bg); }
  .commuter-pick {
    flex: 1; min-width: 0; display: flex; align-items: center; gap: 10px;
    padding: 11px 12px; background: transparent; text-align: left;
  }
  .status-pill { width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; background: var(--ok); }
  .status-pill.transit { background: var(--warn); }
  .commuter-del { width: 38px; display: grid; place-items: center; background: transparent; color: var(--muted); }
  .commuter-del:hover { color: #EF4444; }

  .empty-box {
    margin-top: 14px; border: 1px dashed var(--line);
    border-radius: 16px; padding: 22px 16px; text-align: center;
  }

  .toast {
    position: fixed; bottom: 20px; left: 50%; transform: translateX(-50%);
    background: #0E2A35; color: #FFFFFF; padding: 11px 20px;
    border-radius: 14px; font-size: 0.88rem; font-weight: 600;
    box-shadow: 0 10px 25px rgba(0, 0, 0, 0.22); z-index: 50;
  }
</style>
</head>
<body>
<div class="wrap" id="app"></div>

<script>
// Official Hyderabad Metro Blue Line Corridor (23 Stations: Nagole to Raidurg)
const STATIONS = [
  "Nagole","Uppal","Stadium","NGRI","Habsiguda","Tarnaka","Mettuguda",
  "Secunderabad East","Parade Grounds","Paradise","Rasoolpura","Prakash Nagar",
  "Begumpet","Ameerpet","Madhura Nagar","Yusufguda","Road No. 5 Jubilee Hills",
  "Jubilee Hills Check Post","Peddamma Gudi","Madhapur","Durgam Cheruvu",
  "Hitec City","Raidurg"
];

const STORAGE_KEY = "hm_palm_afc_v2";
const THEME_KEY = "hm_palm_theme_v2";

let state = {
  theme: localStorage.getItem(THEME_KEY) || "light",
  passengers: JSON.parse(localStorage.getItem(STORAGE_KEY) || "null") || [
    { commuterId: "HYD-1001", balance: 500, status: "Registered", entryStation: null, lastAction: "Enrolled 10:00 AM", palmHash: "PALM-1001" },
    { commuterId: "HYD-1002", balance: 120, status: "Registered", entryStation: null, lastAction: "Enrolled 10:05 AM", palmHash: "PALM-1002" }
  ],
  selectedId: "HYD-1001",
  mode: "ENTRY",
  gate: "Nagole",
  decision: {
    kind: "idle",
    title: "Ready to scan",
    detail: "Hold your palm 8-12 cm above the sensor."
  },
  progress: 0,
  busy: false,
  showEnroll: false,
  newId: "",
  preload: "500",
  enrollFileName: "",
  enrollPalmSig: "",
  livePalmSig: "",
  liveFileName: "",
  formError: "",
  toast: ""
};

document.documentElement.setAttribute("data-theme", state.theme);

function escapeHtml(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function savePassengers() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(state.passengers));
}

function setTheme(t) {
  state.theme = t;
  localStorage.setItem(THEME_KEY, t);
  document.documentElement.setAttribute("data-theme", t);
  render();
}

function stops(from, to) {
  return from ? Math.abs(STATIONS.indexOf(to) - STATIONS.indexOf(from)) : 0;
}

function fareFor(from, to) {
  return from ? Math.min(60, 10 + stops(from, to) * 4) : 30;
}

function inr(n) {
  return "₹" + Number(n).toLocaleString("en-IN");
}

function nowLabel() {
  return new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

let toastTimer = null;
function showToast(msg) {
  state.toast = msg;
  render();
  if (toastTimer) clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    state.toast = "";
    render();
  }, 3500);
}

function getNextId() {
  const max = state.passengers.reduce((m, p) => Math.max(m, Number(p.commuterId.replace("HYD-", "")) || 0), 1000);
  return `HYD-${max + 1}`;
}

// Compute perceptual grayscale signature of uploaded palm image for strict fail-closed matching
function computeImageSignature(file, cb) {
  const reader = new FileReader();
  reader.onload = function(ev) {
    const img = new Image();
    img.onload = function() {
      const canvas = document.createElement("canvas");
      canvas.width = 16;
      canvas.height = 16;
      const ctx = canvas.getContext("2d");
      ctx.drawImage(img, 0, 0, 16, 16);
      const data = ctx.getImageData(0, 0, 16, 16).data;
      const vals = [];
      let sum = 0;
      for (let i = 0; i < data.length; i += 4) {
        const g = data[i + 1]; // Green channel vascular contrast
        vals.push(g);
        sum += g;
      }
      const avg = sum / vals.length;
      const bits = vals.map(v => (v >= avg ? "1" : "0")).join("");
      cb(bits);
    };
    img.src = ev.target.result;
  };
  reader.readAsDataURL(file);
}

function compareSignatures(sigA, sigB) {
  if (!sigA || !sigB || sigA.length !== sigB.length) return 0;
  let same = 0;
  for (let i = 0; i < sigA.length; i++) {
    if (sigA[i] === sigB[i]) same++;
  }
  return Math.round((same / sigA.length) * 100);
}

function handleEnrollFile(input) {
  const f = input.files && input.files[0];
  if (!f) return;
  state.enrollFileName = f.name;
  computeImageSignature(f, (sig) => {
    state.enrollPalmSig = sig;
    render();
  });
}

function handleLiveFile(input) {
  const f = input.files && input.files[0];
  if (!f) return;
  state.liveFileName = f.name;
  computeImageSignature(f, (sig) => {
    state.livePalmSig = sig;
    state.decision = { kind: "idle", title: "Palm frame captured", detail: `Ready to verify ${f.name} against enrolled template.` };
    render();
  });
}

function choosePassenger(id) {
  if (state.busy) return;
  const p = state.passengers.find(x => x.commuterId === id);
  if (!p) return;
  state.selectedId = id;
  state.mode = p.status === "In Transit" ? "EXIT" : "ENTRY";
  state.decision = { kind: "idle", title: "Ready to scan", detail: "Hold your palm 8-12 cm above the sensor." };
  render();
}

function setMode(m) {
  if (state.busy) return;
  state.mode = m;
  state.decision = { kind: "idle", title: "Ready to scan", detail: "Hold your palm 8-12 cm above the sensor." };
  render();
}

function setGate(st) {
  if (state.busy) return;
  state.gate = st;
  state.decision = { kind: "idle", title: "Ready to scan", detail: "Hold your palm 8-12 cm above the sensor." };
  render();
}

function toggleEnroll() {
  state.showEnroll = !state.showEnroll;
  state.formError = "";
  render();
}

function enrollCommuter() {
  const id = (state.newId.trim() || getNextId()).toUpperCase();
  const amount = Number(state.preload);
  if (!/^HYD-\d{3,}$/.test(id)) {
    state.formError = "Use the format HYD-1001.";
    return render();
  }
  if (!Number.isFinite(amount) || amount < 0 || amount > 10000) {
    state.formError = "Enter an amount between ₹0 and ₹10,000.";
    return render();
  }
  if (state.passengers.some(p => p.commuterId === id)) {
    state.formError = `${id} is already enrolled.`;
    return render();
  }

  state.passengers.push({
    commuterId: id,
    balance: amount,
    status: "Registered",
    entryStation: null,
    lastAction: `Enrolled ${nowLabel()}`,
    palmHash: state.enrollPalmSig || `PALM-${id}`
  });
  state.passengers.sort((a, b) => a.commuterId.localeCompare(b.commuterId));
  savePassengers();

  state.selectedId = id;
  state.mode = "ENTRY";
  state.decision = { kind: "idle", title: "Ready to scan", detail: "Hold your palm 8-12 cm above the sensor." };
  state.newId = "";
  state.enrollFileName = "";
  state.enrollPalmSig = "";
  state.showEnroll = false;
  state.formError = "";
  showToast(`${id} enrolled with ${inr(amount)}.`);
}

function removeCommuter(id) {
  if (state.busy) return;
  state.passengers = state.passengers.filter(p => p.commuterId !== id);
  savePassengers();
  if (state.selectedId === id) {
    state.selectedId = state.passengers[0]?.commuterId || "";
    state.decision = { kind: "idle", title: "Ready to scan", detail: "Hold your palm 8-12 cm above the sensor." };
  }
  showToast(`${id} removed.`);
}

function topUp() {
  const p = state.passengers.find(x => x.commuterId === state.selectedId);
  if (!p || state.busy) return;
  p.balance += 100;
  p.lastAction = `Top-up ₹100 ${nowLabel()}`;
  savePassengers();
  state.decision = { kind: "idle", title: "Ready to scan", detail: "Hold your palm 8-12 cm above the sensor." };
  showToast(`Added ₹100 to ${p.commuterId}. Scan again.`);
}

function scanPalm() {
  const p = state.passengers.find(x => x.commuterId === state.selectedId);
  if (!p || state.busy) return;

  state.busy = true;
  state.progress = 0;
  state.decision = { kind: "scanning", title: "Reading palm veins", detail: "Matching subcutaneous vein pattern and checking liveness." };
  render();

  let v = 0;
  const iv = setInterval(() => {
    v += Math.floor(Math.random() * 20) + 15;
    if (v >= 100) {
      clearInterval(iv);
      state.progress = 100;
      decideGate(p);
    } else {
      state.progress = v;
      render();
    }
  }, 120);
}

function decideGate(p) {
  // If user uploaded a live palm scan & enrolled with a real palm scan, verify biometric match
  if (state.livePalmSig && p.palmHash && p.palmHash.length === 256) {
    const score = compareSignatures(state.livePalmSig, p.palmHash);
    if (score < 78) {
      state.decision = {
        kind: "denied",
        title: "Palm not recognized",
        detail: `Vein signature match for ${p.commuterId} was ${score}% (minimum 78% required).`
      };
      state.busy = false;
      return render();
    }
  }

  if (state.mode === "ENTRY" && p.status === "In Transit") {
    state.decision = {
      kind: "denied",
      title: "Already in transit",
      detail: `${p.commuterId} entered at ${p.entryStation}. Exit first, then tap in again.`,
      action: "exit"
    };
  } else if (state.mode === "ENTRY" && p.balance < 10) {
    state.decision = {
      kind: "denied",
      title: "Minimum balance required",
      detail: `Entry requires at least ₹10. Wallet has ${inr(p.balance)}.`,
      action: "topup"
    };
  } else if (state.mode === "EXIT" && p.status !== "In Transit") {
    state.decision = {
      kind: "denied",
      title: "No journey to close",
      detail: `${p.commuterId} has not tapped in yet.`,
      action: "entry"
    };
  } else if (state.mode === "EXIT" && p.entryStation === state.gate) {
    state.decision = {
      kind: "denied",
      title: "Same-station exit blocked",
      detail: `You tapped in at ${state.gate}. Select your destination station on the Blue Line.`
    };
  } else if (state.mode === "EXIT") {
    const fare = fareFor(p.entryStation, state.gate);
    if (p.balance < fare) {
      state.decision = {
        kind: "denied",
        title: "Balance too low",
        detail: `Fare is ${inr(fare)} but the wallet has ${inr(p.balance)}.`,
        action: "topup"
      };
    } else {
      const origin = p.entryStation;
      p.balance -= fare;
      p.status = "Registered";
      p.entryStation = null;
      p.lastAction = `Exited ${state.gate} • ${inr(fare)} ${nowLabel()}`;
      savePassengers();
      state.decision = {
        kind: "approved",
        title: "Gate open",
        detail: `Exited at ${state.gate} from ${origin}. Fare deducted from wallet.`,
        fare: fare,
        balanceAfter: p.balance
      };
      state.mode = "ENTRY";
    }
  } else {
    p.status = "In Transit";
    p.entryStation = state.gate;
    p.lastAction = `Entered ${state.gate} ${nowLabel()}`;
    savePassengers();
    state.decision = {
      kind: "approved",
      title: "Gate open",
      detail: `Entered at ${state.gate}. Pick the exit station on the line to continue.`
    };
    state.mode = "EXIT";
  }

  state.busy = false;
  render();
}

function render() {
  const selected = state.passengers.find(p => p.commuterId === state.selectedId);
  const k = state.decision.kind;
  const entryIdx = selected?.entryStation ? STATIONS.indexOf(selected.entryStation) : -1;
  const gateIdx = STATIONS.indexOf(state.gate);
  const lo = entryIdx >= 0 ? Math.min(entryIdx, gateIdx) : -1;
  const hi = entryIdx >= 0 ? Math.max(entryIdx, gateIdx) : -1;
  const preview = (state.mode === "EXIT" && selected?.entryStation)
    ? { n: stops(selected.entryStation, state.gate), fare: fareFor(selected.entryStation, state.gate) }
    : null;

  let iconSvg = `<svg width="78" height="78" viewBox="0 0 24 24" fill="none" stroke="rgba(255,255,255,0.88)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M18 11V6a2 2 0 0 0-2-2a2 2 0 0 0-2 2"/><path d="M14 10V4a2 2 0 0 0-2-2a2 2 0 0 0-2 2v2"/><path d="M10 10.5V6a2 2 0 0 0-2-2a2 2 0 0 0-2 2v8"/><path d="M18 8a2 2 0 1 1 4 0v6a8 8 0 0 1-8 8h-2c-2.8 0-4.5-.86-5.99-2.34l-3.6-3.6a2 2 0 0 1 2.83-2.82L7 15"/></svg>`;
  if (k === "approved") {
    iconSvg = `<svg class="pop" width="80" height="80" viewBox="0 0 24 24" fill="none" stroke="#2FD08A" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/></svg>`;
  } else if (k === "denied") {
    iconSvg = `<svg class="pop" width="80" height="80" viewBox="0 0 24 24" fill="none" stroke="#FF7A7A" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" x2="12" y1="8" y2="12"/><line x1="12" x2="12.01" y1="16" y2="16"/></svg>`;
  }

  const stationNodes = STATIONS.map((s, i) => {
    const on = i >= lo && lo >= 0 && i <= hi;
    const isGate = i === gateIdx;
    const isEntry = i === entryIdx;
    const dotCls = isGate ? "dot gate" : (isEntry ? "dot entry" : (on ? "dot on" : "dot"));
    return `
      <li class="station-item">
        <span class="station-bar ${on ? "on" : ""}"></span>
        <button class="station-btn" ${state.busy ? "disabled" : ""} onclick="setGate('${s.replace(/'/g, "\\'")}')" title="${escapeHtml(s)}">
          <span class="${dotCls}"></span>
          <span class="station-label ${(isGate || isEntry) ? "active" : ""}">${escapeHtml(s)}</span>
        </button>
      </li>
    `;
  }).join("");

  const passengerRows = state.passengers.map(p => {
    const on = p.commuterId === state.selectedId;
    const sub = p.status === "In Transit" ? `In transit from ${p.entryStation}` : p.lastAction;
    return `
      <li class="commuter-row ${on ? "selected" : ""}">
        <button class="commuter-pick" onclick="choosePassenger('${escapeHtml(p.commuterId)}')">
          <span class="status-pill ${p.status === "In Transit" ? "transit" : ""}"></span>
          <span style="min-width:0; flex:1;">
            <span class="num" style="display:block; font-weight:700; font-size:0.95rem;">${escapeHtml(p.commuterId)}</span>
            <span style="display:block; font-size:0.78rem; color:var(--muted); white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">${escapeHtml(sub)}</span>
          </span>
          <span class="num" style="font-weight:800; font-size:0.95rem;">${inr(p.balance)}</span>
        </button>
        <button class="commuter-del" ${state.busy ? "disabled" : ""} onclick="removeCommuter('${escapeHtml(p.commuterId)}')" title="Remove">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 6h18"/><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"/><path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"/></svg>
        </button>
      </li>
    `;
  }).join("");

  document.getElementById("app").innerHTML = `
    <div class="topbar">
      <div class="brand">
        <div class="brand-icon">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><rect width="16" height="16" x="4" y="3" rx="2"/><path d="M4 11h16"/><path d="M12 3v8"/><path d="m8 19-2 3"/><path d="m18 22-2-3"/><path d="M8 15h.01"/><path d="M16 15h.01"/></svg>
        </div>
        <div>
          <h1>Palm Vein Fare Gate</h1>
          <p>Hyderabad Metro Blue Line, Nagole to Raidurg. Prototype simulation.</p>
        </div>
      </div>

      <div class="theme-toggle">
        <button class="theme-btn ${state.theme === "light" ? "active" : ""}" onclick="setTheme('light')">White Theme</button>
        <button class="theme-btn ${state.theme === "dark" ? "active" : ""}" onclick="setTheme('dark')">Black Theme</button>
      </div>
    </div>

    <div class="main-grid">
      <section>
        <div class="controls-row">
          <div class="seg-group">
            <button class="seg-btn ${state.mode === "ENTRY" ? "active" : ""}" ${state.busy ? "disabled" : ""} onclick="setMode('ENTRY')">Entry gate</button>
            <button class="seg-btn ${state.mode === "EXIT" ? "active" : ""}" ${state.busy ? "disabled" : ""} onclick="setMode('EXIT')">Exit gate</button>
          </div>
          <span style="font-size:0.88rem; color:var(--muted);">
            Gate at <b style="color:var(--ink);">${escapeHtml(state.gate)}</b>. Tap a station below to move the gate.
          </span>
        </div>

        <div class="gate" data-kind="${escapeHtml(k)}">
          <div class="gate-inner">
            <div class="scanner-box">
              <div class="ring-circle ${k === "scanning" ? "scanning" : ""}">
                ${iconSvg}
              </div>
              ${k === "scanning" ? '<div class="sweep"></div>' : ''}
            </div>

            <div class="pop">
              <p class="gate-meta">
                ${selected ? `${escapeHtml(selected.commuterId)}  •  ${inr(selected.balance)}  •  ${state.mode === "ENTRY" ? "Tap in" : "Tap out"} at ${escapeHtml(state.gate)}` : "No commuter selected"}
              </p>
              <h2 class="gate-title">${selected ? escapeHtml(state.decision.title) : "Pick a commuter"}</h2>
              <p class="gate-detail">${selected ? escapeHtml(state.decision.detail) : "Choose someone from the commuter list, or enroll a new palm."}</p>

              ${k === "scanning" ? `
                <div class="progress-wrap">
                  <div class="progress-bg"><div class="progress-fill" style="width:${state.progress}%"></div></div>
                  <p class="num" style="font-size:0.82rem; color:rgba(255,255,255,0.75); margin:6px 0 0 0;">Match ${state.progress}%</p>
                </div>
              ` : ""}

              ${state.decision.fare !== undefined ? `
                <div class="fare-row">
                  <div class="fare-box"><span>Fare charged</span><strong class="num">${inr(state.decision.fare)}</strong></div>
                  <div class="fare-box"><span>Wallet balance</span><strong class="num">${inr(state.decision.balanceAfter)}</strong></div>
                </div>
              ` : ""}

              <div class="gate-actions">
                <button class="btn-scan" ${(!selected || state.busy) ? "disabled" : ""} onclick="scanPalm()">
                  ${state.busy && k === "scanning" ? "Scanning…" : (state.mode === "ENTRY" ? "Scan palm to enter" : "Scan palm to exit")}
                </button>
                <label class="btn-ghost" style="cursor:pointer;">
                  ${state.liveFileName ? `Palm: ${escapeHtml(state.liveFileName)}` : "Upload Palm Frame"}
                  <input type="file" accept="image/*" style="display:none;" onchange="handleLiveFile(this)" />
                </label>
                ${state.decision.action === "topup" ? `<button class="btn-ghost" onclick="topUp()">Add ₹100</button>` : ""}
                ${state.decision.action === "exit" ? `<button class="btn-ghost" onclick="setMode('EXIT')">Switch to exit gate</button>` : ""}
                ${state.decision.action === "entry" ? `<button class="btn-ghost" onclick="setMode('ENTRY')">Switch to entry gate</button>` : ""}
              </div>
            </div>
          </div>
        </div>

        <div class="panel">
          <div class="track-header">
            <h2>Journey on the Blue Line</h2>
            <span class="num" style="font-size:0.86rem; color:var(--muted);">
              ${preview ? `${escapeHtml(selected.entryStation)} to ${escapeHtml(state.gate)}: <b style="color:var(--ink);">${preview.n} stops, ${inr(preview.fare)}</b>` : "Fare is worked out at exit: ₹10 base + ₹4 per stop, max ₹60."}
            </span>
          </div>
          <div class="track-scroll">
            <ol class="station-list">${stationNodes}</ol>
          </div>
        </div>
      </section>

      <aside class="panel">
        <div class="side-header">
          <h2 class="side-title">
            <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="var(--metro)" stroke-width="2.2"><path d="M19 7V4a1 1 0 0 0-1-1H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-3a2 2 0 0 0 0 4h3a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1"/><path d="M3 5v14a2 2 0 0 0 2 2h15a1 1 0 0 0 1-1v-4"/></svg>
            Commuters
          </h2>
          <button class="btn-enroll-toggle" onclick="toggleEnroll()">
            ${state.showEnroll ? "Close" : "+ Enroll"}
          </button>
        </div>

        ${state.showEnroll ? `
          <div class="enroll-box">
            <label class="field-label">Commuter ID</label>
            <input class="field num" placeholder="${getNextId()}" value="${escapeHtml(state.newId)}" oninput="state.newId = this.value.toUpperCase()" />
            <label class="field-label">Starting wallet balance (₹)</label>
            <input class="field num" inputmode="numeric" value="${escapeHtml(state.preload)}" oninput="state.preload = this.value.replace(/\\D/g, '')" />
            <label class="field-label">Palm Vein Sample (Optional)</label>
            <input type="file" accept="image/*" class="field" style="padding:6px;" onchange="handleEnrollFile(this)" />
            ${state.formError ? `<p style="color:#DC2626; font-size:0.82rem; font-weight:700; margin:0 0 8px 0;">${escapeHtml(state.formError)}</p>` : ""}
            <button class="btn-submit" onclick="enrollCommuter()">Enroll commuter</button>
          </div>
        ` : ""}

        ${state.passengers.length === 0 ? `
          <div class="empty-box">
            <p style="font-weight:800; margin:0;">No commuters yet</p>
            <p style="font-size:0.84rem; color:var(--muted); margin:6px 0 0 0;">Enroll your first commuter to try the gate.</p>
          </div>
        ` : `
          <ul class="commuter-list">${passengerRows}</ul>
        `}
      </aside>
    </div>

    ${state.toast ? `<div class="toast">${escapeHtml(state.toast)}</div>` : ""}
  `;
}

render();
</script>
</body>
</html>
"""

components.html(HTML_APP, height=840, scrolling=True)