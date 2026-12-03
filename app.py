import base64
import json
import time
import cv2
import numpy as np
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Palm Vein Fare Gate | Hyderabad Metro",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Remove Streamlit default chrome padding so the custom UI fills cleanly
st.markdown(
    """
    <style>
        #MainMenu, header, footer { visibility: hidden; }
        .block-container {
            padding-top: 0.75rem !important;
            padding-bottom: 1rem !important;
            max-width: 1240px !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


def extract_vein_map(rgb_img: np.ndarray) -> np.ndarray:
    green = rgb_img[:, :, 1]
    resized = cv2.resize(green, (300, 300))
    denoised = cv2.bilateralFilter(resized, d=9, sigmaColor=75, sigmaSpace=75)
    clahe = cv2.createCLAHE(clipLimit=3.5, tileGridSize=(8, 8))
    enhanced = clahe.apply(denoised)
    return cv2.adaptiveThreshold(
        enhanced, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 17, 3
    )


def match_templates(template_a: np.ndarray, template_b: np.ndarray) -> float:
    orb = cv2.ORB_create(nfeatures=500)
    kp1, des1 = orb.detectAndCompute(template_a, None)
    kp2, des2 = orb.detectAndCompute(template_b, None)

    if des1 is None or des2 is None or not kp1 or not kp2:
        return 0.0

    matcher = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
    matches = matcher.match(des1, des2)
    valid = [m for m in matches if m.distance < 55]
    score = (len(valid) / min(len(kp1), len(kp2))) * 100.0
    return round(min(score, 100.0), 2)


def decode_image(file_buffer) -> np.ndarray:
    raw_bytes = np.asarray(bytearray(file_buffer.read()), dtype=np.uint8)
    bgr = cv2.imdecode(raw_bytes, cv2.IMREAD_COLOR)
    return cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)


def encode_png_b64(img: np.ndarray) -> str:
    bgr = cv2.cvtColor(img, cv2.COLOR_RGB2BGR) if img.ndim == 3 else img
    ok, buf = cv2.imencode(".png", bgr)
    if not ok:
        return ""
    return base64.b64encode(buf.tobytes()).decode("ascii")


# Optional real OpenCV biometric verification payload passed into the UI
biometric_payload = {"hasScan": False, "score": 0.0, "latencyMs": 0.0, "veinB64": ""}

with st.expander("Optical Sensor Hardware Bridge (Upload / Webcam OpenCV Pipeline)", expanded=False):
    c1, c2 = st.columns(2)
    with c1:
        ref_file = st.file_uploader("Enrolled Reference Palm Frame", type=["jpg", "jpeg", "png"], key="ref_f")
    with c2:
        live_file = st.file_uploader("Live Turnstile Sensor Frame", type=["jpg", "jpeg", "png"], key="live_f")

    if ref_file and live_file:
        t0 = time.perf_counter()
        ref_vein = extract_vein_map(decode_image(ref_file))
        live_vein = extract_vein_map(decode_image(live_file))
        score = match_templates(live_vein, ref_vein)
        latency = round((time.perf_counter() - t0) * 1000, 2)
        biometric_payload = {
            "hasScan": True,
            "score": score,
            "latencyMs": latency,
            "veinB64": encode_png_b64(live_vein),
        }
        p1, p2 = st.columns(2)
        p1.image(ref_vein, caption="Reference Vein Template", width=180)
        p2.image(live_vein, caption=f"Live Vein Map (ORB Match: {score}% | {latency} ms)", width=180)

payload_json = json.dumps(biometric_payload)

HTML_APP = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
<style>
  :root {{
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
  }}

  html[data-theme="dark"] {{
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
  }}

  * {{ box-sizing: border-box; }}
  html, body {{
    margin: 0;
    background: var(--page);
    color: var(--ink);
    font-family: "Figtree", ui-sans-serif, system-ui, sans-serif;
    -webkit-font-smoothing: antialiased;
    transition: background-color 0.25s ease, color 0.25s ease;
  }}

  button, input, select {{ font: inherit; color: inherit; }}
  button {{ cursor: pointer; border: none; }}
  button:disabled {{ cursor: not-allowed; opacity: 0.5; }}
  .num {{ font-variant-numeric: tabular-nums; }}

  .wrap {{
    max-width: 1180px;
    margin: 0 auto;
    padding: 16px 18px 32px 18px;
  }}

  /* Header */
  .topbar {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
    flex-wrap: wrap;
    margin-bottom: 18px;
  }}

  .brand {{
    display: flex;
    align-items: center;
    gap: 12px;
  }}

  .brand-icon {{
    width: 44px;
    height: 44px;
    border-radius: 14px;
    background: var(--metro);
    color: #FFFFFF;
    display: grid;
    place-items: center;
    flex-shrink: 0;
  }}

  .brand h1 {{
    margin: 0;
    font-size: 1.45rem;
    font-weight: 800;
    line-height: 1.15;
  }}

  .brand p {{
    margin: 2px 0 0 0;
    font-size: 0.88rem;
    color: var(--muted);
  }}

  /* Theme Switcher Pill */
  .theme-toggle {{
    display: inline-flex;
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 14px;
    padding: 4px;
    gap: 4px;
  }}

  .theme-btn {{
    padding: 7px 14px;
    border-radius: 10px;
    font-size: 0.82rem;
    font-weight: 700;
    background: transparent;
    color: var(--muted);
    transition: all 0.2s ease;
  }}

  .theme-btn.active {{
    background: #0E2A35;
    color: #FFFFFF;
  }}

  html[data-theme="dark"] .theme-btn.active {{
    background: #3B82F6;
    color: #FFFFFF;
  }}

  /* Main Layout Grid */
  .main-grid {{
    display: grid;
    grid-template-columns: minmax(0, 1fr) 340px;
    gap: 20px;
    align-items: start;
  }}

  @media (max-width: 920px) {{
    .main-grid {{ grid-template-columns: 1fr; }}
  }}

  .panel {{
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 20px;
    padding: 18px;
  }}

  /* Gate Mode Segmented Control */
  .controls-row {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 12px;
    margin-bottom: 16px;
  }}

  .seg-group {{
    display: inline-flex;
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 16px;
    padding: 4px;
  }}

  .seg-btn {{
    display: flex;
    align-items: center;
    gap: 7px;
    padding: 8px 16px;
    border-radius: 12px;
    font-size: 0.88rem;
    font-weight: 700;
    background: transparent;
    color: var(--muted);
  }}

  .seg-btn.active {{
    background: #0E2A35;
    color: #FFFFFF;
  }}

  html[data-theme="dark"] .seg-btn.active {{
    background: #3B82F6;
    color: #FFFFFF;
  }}

  /* Turnstile Gate Console */
  .gate {{
    background: #0E2A35;
    color: #F2FAFA;
    border-radius: 26px;
    padding: 28px 32px;
    transition: background-color 0.35s ease;
    margin-bottom: 18px;
  }}

  .gate[data-kind="approved"] {{ background: #0C4A3A; }}
  .gate[data-kind="denied"] {{ background: #5A1D2A; }}

  .gate-inner {{
    display: grid;
    grid-template-columns: 190px minmax(0, 1fr);
    gap: 28px;
    align-items: center;
  }}

  @media (max-width: 640px) {{
    .gate-inner {{ grid-template-columns: 1fr; text-align: center; }}
  }}

  .scanner-box {{
    position: relative;
    width: 184px;
    height: 184px;
    margin: 0 auto;
    display: grid;
    place-items: center;
  }}

  .ring-circle {{
    width: 164px;
    height: 164px;
    border-radius: 50%;
    border: 2px solid rgba(255, 255, 255, 0.25);
    background: rgba(255, 255, 255, 0.05);
    display: grid;
    place-items: center;
  }}

  .ring-circle.scanning {{
    border-color: var(--ok);
    animation: ring 1.4s ease-in-out infinite;
  }}

  @keyframes ring {{
    0%, 100% {{ box-shadow: 0 0 0 0 rgba(47, 208, 138, 0.45); }}
    50% {{ box-shadow: 0 0 0 18px rgba(47, 208, 138, 0); }}
  }}

  .sweep {{
    position: absolute;
    left: 16px;
    right: 16px;
    height: 3px;
    border-radius: 2px;
    background: var(--ok);
    box-shadow: 0 0 16px var(--ok);
    animation: sweep 1.1s ease-in-out infinite alternate;
  }}

  @keyframes sweep {{
    from {{ top: 14%; }}
    to {{ top: 84%; }}
  }}

  .pop {{ animation: pop 0.35s cubic-bezier(0.2, 0.9, 0.3, 1.2) both; }}
  @keyframes pop {{
    from {{ opacity: 0; transform: scale(0.94); }}
    to {{ opacity: 1; transform: none; }}
  }}

  .gate-meta {{
    font-size: 0.86rem;
    color: rgba(255, 255, 255, 0.68);
    margin: 0;
  }}

  .gate-title {{
    font-size: 2.1rem;
    font-weight: 800;
    line-height: 1.15;
    margin: 4px 0 0 0;
    color: #FFFFFF;
  }}

  .gate-detail {{
    font-size: 0.98rem;
    line-height: 1.5;
    color: rgba(255, 255, 255, 0.82);
    margin: 8px 0 0 0;
    max-width: 460px;
  }}

  .progress-wrap {{
    margin-top: 16px;
    max-width: 280px;
  }}

  .progress-bg {{
    height: 8px;
    border-radius: 99px;
    background: rgba(255, 255, 255, 0.16);
    overflow: hidden;
  }}

  .progress-fill {{
    height: 100%;
    border-radius: 99px;
    background: var(--ok);
    transition: width 0.14s linear;
  }}

  .fare-row {{
    display: flex;
    gap: 12px;
    margin-top: 16px;
    flex-wrap: wrap;
  }}

  .fare-box {{
    background: rgba(255, 255, 255, 0.11);
    border-radius: 16px;
    padding: 10px 16px;
  }}

  .fare-box span {{
    display: block;
    font-size: 0.74rem;
    color: rgba(255, 255, 255, 0.65);
  }}

  .fare-box strong {{
    display: block;
    font-size: 1.4rem;
    font-weight: 800;
    margin-top: 2px;
  }}

  .gate-actions {{
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    margin-top: 20px;
  }}

  .btn-scan {{
    background: #FFFFFF;
    color: #0E2A35;
    border-radius: 16px;
    padding: 13px 24px;
    font-size: 0.96rem;
    font-weight: 800;
  }}

  .btn-ghost {{
    background: transparent;
    color: #FFFFFF;
    border: 1px solid rgba(255, 255, 255, 0.4);
    border-radius: 16px;
    padding: 13px 18px;
    font-size: 0.92rem;
    font-weight: 700;
  }}

  /* Blue Line Station Track */
  .track-header {{
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    justify-content: space-between;
    gap: 8px;
  }}

  .track-header h2 {{
    margin: 0;
    font-size: 1.08rem;
    font-weight: 800;
  }}

  .track-scroll {{
    overflow-x: auto;
    margin-top: 14px;
    padding-bottom: 8px;
  }}

  .station-list {{
    display: flex;
    list-style: none;
    margin: 0;
    padding: 0;
    min-width: max-content;
  }}

  .station-item {{
    position: relative;
    width: 72px;
  }}

  .station-bar {{
    position: absolute;
    left: 0;
    right: 0;
    top: 11px;
    height: 4px;
    background: var(--line);
  }}

  .station-bar.on {{ background: var(--metro); }}

  .station-btn {{
    position: relative;
    width: 100%;
    background: transparent;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6px;
    padding: 0;
  }}

  .dot {{
    z-index: 2;
    width: 15px;
    height: 15px;
    margin-top: 4px;
    border-radius: 50%;
    border: 3px solid var(--line);
    background: var(--card);
  }}

  .dot.on {{ border-color: var(--metro); }}

  .dot.entry {{
    width: 22px;
    height: 22px;
    margin-top: 1px;
    border-color: var(--metro);
    background: var(--metro);
  }}

  .dot.gate {{
    width: 22px;
    height: 22px;
    margin-top: 1px;
    border-color: var(--ink);
    background: var(--card);
    border-width: 4px;
  }}

  .station-label {{
    font-size: 11px;
    line-height: 1.2;
    color: var(--muted);
    text-align: center;
    padding: 0 3px;
  }}

  .station-label.active {{
    font-weight: 800;
    color: var(--ink);
  }}

  /* Right Sidebar: Commuters */
  .side-header {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }}

  .side-title {{
    display: flex;
    align-items: center;
    gap: 8px;
    margin: 0;
    font-size: 1.08rem;
    font-weight: 800;
  }}

  .btn-enroll-toggle {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: var(--metro);
    color: #FFFFFF;
    border-radius: 12px;
    padding: 8px 13px;
    font-size: 0.85rem;
    font-weight: 700;
  }}

  .enroll-box {{
    margin-top: 14px;
    background: var(--page);
    border: 1px solid var(--line);
    border-radius: 16px;
    padding: 14px;
  }}

  .field-label {{
    display: block;
    font-size: 0.82rem;
    font-weight: 700;
    margin-bottom: 5px;
  }}

  .field {{
    width: 100%;
    background: var(--input-bg);
    color: var(--ink);
    border: 1px solid var(--line);
    border-radius: 11px;
    padding: 9px 12px;
    font-size: 0.92rem;
    margin-bottom: 10px;
  }}

  .field:focus {{
    outline: none;
    border-color: var(--metro);
  }}

  .btn-submit {{
    width: 100%;
    background: #0E2A35;
    color: #FFFFFF;
    border-radius: 12px;
    padding: 11px;
    font-weight: 700;
    font-size: 0.92rem;
  }}

  html[data-theme="dark"] .btn-submit {{
    background: var(--metro);
  }}

  .commuter-list {{
    list-style: none;
    margin: 14px 0 0 0;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }}

  .commuter-row {{
    display: flex;
    align-items: stretch;
    border-radius: 15px;
    border: 1px solid var(--line);
    background: var(--card);
    overflow: hidden;
  }}

  .commuter-row.selected {{
    border-color: var(--metro);
    background: var(--sel-bg);
  }}

  .commuter-pick {{
    flex: 1;
    min-width: 0;
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 11px 12px;
    background: transparent;
    text-align: left;
  }}

  .status-pill {{
    width: 10px;
    height: 10px;
    border-radius: 50%;
    flex-shrink: 0;
    background: var(--ok);
  }}

  .status-pill.transit {{ background: var(--warn); }}

  .commuter-del {{
    width: 38px;
    display: grid;
    place-items: center;
    background: transparent;
    color: var(--muted);
  }}

  .commuter-del:hover {{ color: #EF4444; }}

  .empty-box {{
    margin-top: 14px;
    border: 1px dashed var(--line);
    border-radius: 16px;
    padding: 22px 16px;
    text-align: center;
  }}

  .toast {{
    position: fixed;
    bottom: 20px;
    left: 50%;
    transform: translateX(-50%);
    background: #0E2A35;
    color: #FFFFFF;
    padding: 11px 20px;
    border-radius: 14px;
    font-size: 0.88rem;
    font-weight: 600;
    box-shadow: 0 10px 25px rgba(0, 0, 0, 0.22);
    z-index: 50;
  }}
</style>
</head>
<body>
<div class="wrap" id="app"></div>

<script>
const STATIONS = [
  "Nagole","Uppal","Stadium","NGRI","Habsiguda","Tarnaka","Mettuguda",
  "Secunderabad East","Parade Ground","Paradise","Assembly","Lakdi-ka-pul",
  "Khairatabad","Irrigation","Erramanzil","Punjagutta","Ameerpet",
  "Madhura Nagar","Yusufguda","Road No.5 Jubilee Hills",
  "Jubilee Hills Check Post","Peddamma Gudi","Madhapur",
  "Durgam Cheruvu","Hitec City","Raidurg"
];

const BIOMETRIC_DATA = {payload_json};
const STORAGE_KEY = "hm_palm_afc_passengers_v1";
const THEME_KEY = "hm_palm_afc_theme_v1";

let state = {{
  theme: localStorage.getItem(THEME_KEY) || "light",
  passengers: JSON.parse(localStorage.getItem(STORAGE_KEY) || "null") || [
    {{ commuterId: "HYD-1001", balance: 500, status: "Registered", entryStation: null, lastAction: "Enrolled 10:00 AM" }},
    {{ commuterId: "HYD-1002", balance: 120, status: "Registered", entryStation: null, lastAction: "Enrolled 10:05 AM" }}
  ],
  selectedId: "HYD-1001",
  mode: "ENTRY",
  gate: "Nagole",
  decision: {{
    kind: "idle",
    title: "Ready to scan",
    detail: "Hold your palm 8-12 cm above the sensor."
  }},
  progress: 0,
  busy: false,
  showEnroll: false,
  newId: "",
  preload: "500",
  formError: "",
  toast: ""
}};

document.documentElement.setAttribute("data-theme", state.theme);

function savePassengers() {{
  localStorage.setItem(STORAGE_KEY, JSON.stringify(state.passengers));
}}

function setTheme(t) {{
  state.theme = t;
  localStorage.setItem(THEME_KEY, t);
  document.documentElement.setAttribute("data-theme", t);
  render();
}}

function stops(from, to) {{
  return from ? Math.abs(STATIONS.indexOf(to) - STATIONS.indexOf(from)) : 0;
}}

function fareFor(from, to) {{
  return from ? Math.min(60, 10 + stops(from, to) * 4) : 30;
}}

function inr(n) {{
  return "Rs. " + Number(n).toLocaleString("en-IN");
}}

function nowLabel() {{
  return new Date().toLocaleTimeString([], {{ hour: "2-digit", minute: "2-digit" }});
}}

function showToast(msg) {{
  state.toast = msg;
  render();
  setTimeout(() => {{
    state.toast = "";
    render();
  }}, 3500);
}}

function getNextId() {{
  const max = state.passengers.reduce((m, p) => Math.max(m, Number(p.commuterId.replace("HYD-", "")) || 0), 1000);
  return `HYD-${{max + 1}}`;
}}

function choosePassenger(id) {{
  if (state.busy) return;
  const p = state.passengers.find(x => x.commuterId === id);
  if (!p) return;
  state.selectedId = id;
  state.mode = p.status === "In Transit" ? "EXIT" : "ENTRY";
  state.decision = {{ kind: "idle", title: "Ready to scan", detail: "Hold your palm 8-12 cm above the sensor." }};
  render();
}}

function setMode(m) {{
  if (state.busy) return;
  state.mode = m;
  state.decision = {{ kind: "idle", title: "Ready to scan", detail: "Hold your palm 8-12 cm above the sensor." }};
  render();
}}

function setGate(st) {{
  if (state.busy) return;
  state.gate = st;
  state.decision = {{ kind: "idle", title: "Ready to scan", detail: "Hold your palm 8-12 cm above the sensor." }};
  render();
}}

function toggleEnroll() {{
  state.showEnroll = !state.showEnroll;
  state.formError = "";
  render();
}}

function enrollCommuter() {{
  const id = (state.newId.trim() || getNextId()).toUpperCase();
  const amount = Number(state.preload);
  if (!/^HYD-\d{{3,}}$/.test(id)) {{
    state.formError = "Use the format HYD-1001.";
    return render();
  }}
  if (!Number.isFinite(amount) || amount < 0 || amount > 10000) {{
    state.formError = "Enter an amount between Rs. 0 and Rs. 10,000.";
    return render();
  }}
  if (state.passengers.some(p => p.commuterId === id)) {{
    state.formError = `${{id}} is already enrolled.`;
    return render();
  }}

  state.passengers.push({{
    commuterId: id,
    balance: amount,
    status: "Registered",
    entryStation: null,
    lastAction: `Enrolled ${{nowLabel()}}`
  }});
  state.passengers.sort((a, b) => a.commuterId.localeCompare(b.commuterId));
  savePassengers();

  state.selectedId = id;
  state.mode = "ENTRY";
  state.decision = {{ kind: "idle", title: "Ready to scan", detail: "Hold your palm 8-12 cm above the sensor." }};
  state.newId = "";
  state.showEnroll = false;
  state.formError = "";
  showToast(`${{id}} enrolled with ${{inr(amount)}}.`);
}}

function removeCommuter(id) {{
  if (state.busy) return;
  state.passengers = state.passengers.filter(p => p.commuterId !== id);
  savePassengers();
  if (state.selectedId === id) {{
    state.selectedId = state.passengers[0]?.commuterId || "";
    state.decision = {{ kind: "idle", title: "Ready to scan", detail: "Hold your palm 8-12 cm above the sensor." }};
  }}
  showToast(`${{id}} removed.`);
}}

function topUp() {{
  const p = state.passengers.find(x => x.commuterId === state.selectedId);
  if (!p || state.busy) return;
  p.balance += 100;
  p.lastAction = `Top-up Rs. 100 ${{nowLabel()}}`;
  savePassengers();
  state.decision = {{ kind: "idle", title: "Ready to scan", detail: "Hold your palm 8-12 cm above the sensor." }};
  showToast(`Added Rs. 100 to ${{p.commuterId}}. Scan again.`);
}}

function scanPalm() {{
  const p = state.passengers.find(x => x.commuterId === state.selectedId);
  if (!p || state.busy) return;

  state.busy = true;
  state.progress = 0;
  state.decision = {{ kind: "scanning", title: "Reading palm veins", detail: "Extracting 850nm NIR vein pattern and matching ORB keypoints." }};
  render();

  let v = 0;
  const iv = setInterval(() => {{
    v += Math.floor(Math.random() * 22) + 18;
    if (v >= 100) {{
      clearInterval(iv);
      state.progress = 100;
      decideGate(p);
    }} else {{
      state.progress = v;
      render();
    }}
  }}, 110);
}}

function decideGate(p) {{
  // If real OpenCV frames were uploaded in the bridge above and failed threshold (<35%)
  if (BIOMETRIC_DATA.hasScan && BIOMETRIC_DATA.score < 35.0) {{
    state.decision = {{
      kind: "denied",
      title: "Palm not recognized",
      detail: `OpenCV ORB match score was ${{BIOMETRIC_DATA.score}}% (minimum 35% required). Re-align palm.`
    }};
    state.busy = false;
    return render();
  }}

  const telemetryNote = BIOMETRIC_DATA.hasScan
    ? ` (ORB Match: ${{BIOMETRIC_DATA.score}}%, ${{BIOMETRIC_DATA.latencyMs}} ms)`
    : "";

  if (state.mode === "ENTRY" && p.status === "In Transit") {{
    state.decision = {{
      kind: "denied",
      title: "Already in transit",
      detail: `${{p.commuterId}} entered at ${{p.entryStation}}. Exit first, then tap in again.`,
      action: "exit"
    }};
  }} else if (state.mode === "EXIT" && p.status !== "In Transit") {{
    state.decision = {{
      kind: "denied",
      title: "No journey to close",
      detail: `${{p.commuterId}} has not tapped in yet.`,
      action: "entry"
    }};
  }} else if (state.mode === "EXIT") {{
    const fare = fareFor(p.entryStation, state.gate);
    if (p.balance < fare) {{
      state.decision = {{
        kind: "denied",
        title: "Balance too low",
        detail: `Fare is ${{inr(fare)}} but the wallet has ${{inr(p.balance)}}.`,
        action: "topup"
      }};
    }} else {{
      const origin = p.entryStation;
      p.balance -= fare;
      p.status = "Registered";
      p.entryStation = null;
      p.lastAction = `Exited ${{state.gate}} • ${{inr(fare)}} ${{nowLabel()}}`;
      savePassengers();
      state.decision = {{
        kind: "approved",
        title: "Gate open",
        detail: `Exited at ${{state.gate}} from ${{origin}}. Fare deducted from wallet.${{telemetryNote}}`,
        fare: fare,
        balanceAfter: p.balance
      }};
      state.mode = "ENTRY";
    }}
  }} else {{
    p.status = "In Transit";
    p.entryStation = state.gate;
    p.lastAction = `Entered ${{state.gate}} ${{nowLabel()}}`;
    savePassengers();
    state.decision = {{
      kind: "approved",
      title: "Gate open",
      detail: `Entered at ${{state.gate}}. Pick the exit station on the line below to continue.${{telemetryNote}}`
    }};
    state.mode = "EXIT";
  }}

  state.busy = false;
  render();
}}

function render() {{
  const selected = state.passengers.find(p => p.commuterId === state.selectedId);
  const k = state.decision.kind;
  const entryIdx = selected?.entryStation ? STATIONS.indexOf(selected.entryStation) : -1;
  const gateIdx = STATIONS.indexOf(state.gate);
  const lo = entryIdx >= 0 ? Math.min(entryIdx, gateIdx) : -1;
  const hi = entryIdx >= 0 ? Math.max(entryIdx, gateIdx) : -1;
  const preview = (state.mode === "EXIT" && selected?.entryStation)
    ? {{ n: stops(selected.entryStation, state.gate), fare: fareFor(selected.entryStation, state.gate) }}
    : null;

  let iconSvg = `<svg width="74" height="74" viewBox="0 0 24 24" fill="none" stroke="rgba(255,255,255,0.88)" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M18 11V6a2 2 0 0 0-2-2a2 2 0 0 0-2 2"/><path d="M14 10V4a2 2 0 0 0-2-2a2 2 0 0 0-2 2v2"/><path d="M10 10.5V6a2 2 0 0 0-2-2a2 2 0 0 0-2 2v8"/><path d="M18 8a2 2 0 1 1 4 0v6a8 8 0 0 1-8 8h-2c-2.8 0-4.5-.86-5.99-2.34l-3.6-3.6a2 2 0 0 1 2.83-2.82L7 15"/></svg>`;
  if (k === "approved") {{
    iconSvg = `<svg class="pop" width="76" height="76" viewBox="0 0 24 24" fill="none" stroke="#2FD08A" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/></svg>`;
  }} else if (k === "denied") {{
    iconSvg = `<svg class="pop" width="76" height="76" viewBox="0 0 24 24" fill="none" stroke="#FF7A7A" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" x2="12" y1="8" y2="12"/><line x1="12" x2="12.01" y1="16" y2="16"/></svg>`;
  }}

  const stationNodes = STATIONS.map((s, i) => {{
    const on = i >= lo && lo >= 0 && i <= hi;
    const isGate = i === gateIdx;
    const isEntry = i === entryIdx;
    const dotCls = isGate ? "dot gate" : (isEntry ? "dot entry" : (on ? "dot on" : "dot"));
    return `
      <li class="station-item">
        <span class="station-bar ${{on ? "on" : ""}}"></span>
        <button class="station-btn" ${{state.busy ? "disabled" : ""}} onclick="setGate('${{s.replace(/'/g, "\\'")}}')" title="${{s}}">
          <span class="${{dotCls}}"></span>
          <span class="station-label ${{(isGate || isEntry) ? "active" : ""}}">${{s}}</span>
        </button>
      </li>
    `;
  }}).join("");

  const passengerRows = state.passengers.map(p => {{
    const on = p.commuterId === state.selectedId;
    return `
      <li class="commuter-row ${{on ? "selected" : ""}}">
        <button class="commuter-pick" onclick="choosePassenger('${{p.commuterId}}')">
          <span class="status-pill ${{p.status === "In Transit" ? "transit" : ""}}"></span>
          <span style="min-width:0; flex:1;">
            <span class="num" style="display:block; font-weight:700; font-size:0.95rem;">${{p.commuterId}}</span>
            <span style="display:block; font-size:0.78rem; color:var(--muted); white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">
              ${{p.status === "In Transit" ? `In transit from ${{p.entryStation}}` : p.lastAction}}
            </span>
          </span>
          <span class="num" style="font-weight:800; font-size:0.95rem;">${{inr(p.balance)}}</span>
        </button>
        <button class="commuter-del" ${{state.busy ? "disabled" : ""}} onclick="removeCommuter('${{p.commuterId}}')" title="Remove">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 6h18"/><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"/><path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"/></svg>
        </button>
      </li>
    `;
  }}).join("");

  document.getElementById("app").innerHTML = `
    <div class="topbar">
      <div class="brand">
        <div class="brand-icon">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect width="16" height="16" x="4" y="3" rx="2"/><path d="M4 11h16"/><path d="M12 3v8"/><path d="m8 19-2 3"/><path d="m18 22-2-3"/><path d="M8 15h.01"/><path d="M16 15h.01"/></svg>
        </div>
        <div>
          <h1>Palm Vein Fare Gate</h1>
          <p>Hyderabad Metro Blue Line, Nagole to Raidurg. Contactless AFC Terminal.</p>
        </div>
      </div>

      <div class="theme-toggle" role="group" aria-label="Color Theme">
        <button class="theme-btn ${{state.theme === "light" ? "active" : ""}}" onclick="setTheme('light')">White Theme</button>
        <button class="theme-btn ${{state.theme === "dark" ? "active" : ""}}" onclick="setTheme('dark')">Black Theme</button>
      </div>
    </div>

    <div class="main-grid">
      <section>
        <div class="controls-row">
          <div class="seg-group">
            <button class="seg-btn ${{state.mode === "ENTRY" ? "active" : ""}}" ${{state.busy ? "disabled" : ""}} onclick="setMode('ENTRY')">Entry gate</button>
            <button class="seg-btn ${{state.mode === "EXIT" ? "active" : ""}}" ${{state.busy ? "disabled" : ""}} onclick="setMode('EXIT')">Exit gate</button>
          </div>
          <span style="font-size:0.88rem; color:var(--muted);">
            Gate at <b style="color:var(--ink);">${{state.gate}}</b>. Tap any station on the track below to move the gate.
          </span>
        </div>

        <div class="gate" data-kind="${{k}}">
          <div class="gate-inner">
            <div class="scanner-box">
              <div class="ring-circle ${{k === "scanning" ? "scanning" : ""}}">
                ${{iconSvg}}
              </div>
              ${{k === "scanning" ? '<div class="sweep"></div>' : ''}}
            </div>

            <div class="pop">
              <p class="gate-meta">
                ${{selected ? `${{selected.commuterId}}  •  ${{inr(selected.balance)}}  •  ${{state.mode === "ENTRY" ? "Tap in" : "Tap out"}} at ${{state.gate}}` : "No commuter selected"}}
              </p>
              <h2 class="gate-title">${{selected ? state.decision.title : "Pick a commuter"}}</h2>
              <p class="gate-detail">${{selected ? state.decision.detail : "Choose someone from the commuter list, or enroll a new palm."}}</p>

              ${{k === "scanning" ? `
                <div class="progress-wrap">
                  <div class="progress-bg"><div class="progress-fill" style="width:${{state.progress}}%"></div></div>
                  <p class="num" style="font-size:0.82rem; color:rgba(255,255,255,0.75); margin:6px 0 0 0;">Biometric Match ${{state.progress}}%</p>
                </div>
              ` : ""}}

              ${{state.decision.fare !== undefined ? `
                <div class="fare-row">
                  <div class="fare-box"><span>Fare charged</span><strong class="num">${{inr(state.decision.fare)}}</strong></div>
                  <div class="fare-box"><span>Wallet balance</span><strong class="num">${{inr(state.decision.balanceAfter)}}</strong></div>
                </div>
              ` : ""}}

              <div class="gate-actions">
                <button class="btn-scan" ${{(!selected || state.busy) ? "disabled" : ""}} onclick="scanPalm()">
                  ${{state.busy && k === "scanning" ? "Scanning..." : (state.mode === "ENTRY" ? "Scan palm to enter" : "Scan palm to exit")}}
                </button>
                ${{state.decision.action === "topup" ? `<button class="btn-ghost" onclick="topUp()">Add Rs. 100</button>` : ""}}
                ${{state.decision.action === "exit" ? `<button class="btn-ghost" onclick="setMode('EXIT')">Switch to exit gate</button>` : ""}}
                ${{state.decision.action === "entry" ? `<button class="btn-ghost" onclick="setMode('ENTRY')">Switch to entry gate</button>` : ""}}
              </div>
            </div>
          </div>
        </div>

        <div class="panel">
          <div class="track-header">
            <h2>Journey on the Blue Line</h2>
            <span class="num" style="font-size:0.86rem; color:var(--muted);">
              ${{preview ? `${{selected.entryStation}} to ${{state.gate}}: <b style="color:var(--ink);">${{preview.n}} stops, ${{inr(preview.fare)}}</b>` : "Fare calculated at exit: Rs. 10 base + Rs. 4 per stop, max Rs. 60."}}
            </span>
          </div>
          <div class="track-scroll">
            <ol class="station-list">${{stationNodes}}</ol>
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
            ${{state.showEnroll ? "Close" : "+ Enroll"}}
          </button>
        </div>

        ${{state.showEnroll ? `
          <div class="enroll-box">
            <label class="field-label">Commuter ID</label>
            <input class="field num" placeholder="${{getNextId()}}" value="${{state.newId}}" oninput="state.newId = this.value.toUpperCase()" />
            <label class="field-label">Starting wallet balance (Rs.)</label>
            <input class="field num" inputmode="numeric" value="${{state.preload}}" oninput="state.preload = this.value.replace(/\\D/g, '')" />
            ${{state.formError ? `<p style="color:#DC2626; font-size:0.82rem; font-weight:700; margin:0 0 8px 0;">${{state.formError}}</p>` : ""}}
            <button class="btn-submit" onclick="enrollCommuter()">Enroll commuter</button>
          </div>
        ` : ""}}

        ${{state.passengers.length === 0 ? `
          <div class="empty-box">
            <p style="font-weight:800; margin:0;">No commuters yet</p>
            <p style="font-size:0.84rem; color:var(--muted); margin:6px 0 0 0;">Enroll your first commuter to try the gate.</p>
          </div>
        ` : `
          <ul class="commuter-list">${{passengerRows}}</ul>
        `}}
      </aside>
    </div>

    ${{state.toast ? `<div class="toast">${{state.toast}}</div>` : ""}}
  `;
}}

render();
</script>
</body>
</html>
"""

components.html(HTML_APP, height=820, scrolling=True)
