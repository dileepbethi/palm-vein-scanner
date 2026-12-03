import json
import time
import numpy as np
import streamlit as st
import streamlit.components.v1 as components

from vein_extractor import (
    decode_image_bytes,
    extract_vein_features,
    match_biometric_descriptors,
)

st.set_page_config(
    page_title="Hyderabad Metro | Palm Vein AFC Terminal",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Official Hyderabad Metro Blue Line Corridor (23 Stations: Nagole to Raidurg)
BLUE_LINE_STATIONS = [
    "Nagole",
    "Uppal",
    "Stadium",
    "NGRI",
    "Habsiguda",
    "Tarnaka",
    "Mettuguda",
    "Secunderabad East",
    "Parade Grounds",
    "Paradise",
    "Rasoolpura",
    "Prakash Nagar",
    "Begumpet",
    "Ameerpet",
    "Madhura Nagar",
    "Yusufguda",
    "Road No. 5 Jubilee Hills",
    "Jubilee Hills Check Post",
    "Peddamma Gudi",
    "Madhapur",
    "Durgam Cheruvu",
    "Hitec City",
    "Raidurg",
]

MIN_ENTRY_BALANCE = 10
MATCH_THRESHOLD = 35.0


@st.cache_data(show_spinner=False)
def cached_extract(raw_bytes: bytes):
    rgb = decode_image_bytes(raw_bytes)
    if rgb is None:
        return None
    vein_map, kps, des = extract_vein_features(rgb)
    kp_pts = [(float(k.pt[0]), float(k.pt[1])) for k in kps]
    return rgb, vein_map, kp_pts, des


class _LightKeyPoint:
    def __init__(self, pt: tuple[float, float]):
        self.pt = pt


def stops_between(origin: str, dest: str) -> int:
    return abs(BLUE_LINE_STATIONS.index(dest) - BLUE_LINE_STATIONS.index(origin))


def calculate_fare(origin: str, dest: str) -> int:
    n_stops = stops_between(origin, dest)
    return min(60, 10 + n_stops * 4)


def format_inr(amount: int) -> str:
    return f"Rs. {amount:,}"


def now_label() -> str:
    return time.strftime("%I:%M %p").lstrip("0")


# Server-Side Session State (No client-side localStorage tampering)
if "commuters" not in st.session_state:
    st.session_state["commuters"] = {}

if "selected_id" not in st.session_state:
    st.session_state["selected_id"] = ""

if "gate_mode" not in st.session_state:
    st.session_state["gate_mode"] = "ENTRY"

if "gate_station" not in st.session_state:
    st.session_state["gate_station"] = "Nagole"

if "decision" not in st.session_state:
    st.session_state["decision"] = {
        "kind": "idle",
        "title": "Ready to scan",
        "detail": "Enroll a commuter palm profile, then capture a live or uploaded palm frame to verify.",
    }

st.markdown(
    """
    <style>
        #MainMenu, header, footer { visibility: hidden; }
        .block-container {
            padding-top: 0.75rem !important;
            padding-bottom: 1.5rem !important;
            max-width: 1220px !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==================== BIOMETRIC ENROLLMENT & TURNSTILE SENSOR BRIDGE ====================
with st.expander("Biometric Enrollment & Turnstile Optical Sensor (Server-Side OpenCV)", expanded=True):
    col_enr, col_scan = st.columns(2, gap="large")

    with col_enr:
        st.markdown("**1. Enroll Commuter Palm Template**")
        existing_nums = [
            int(cid.replace("HYD-", ""))
            for cid in st.session_state["commuters"]
            if cid.startswith("HYD-") and cid.replace("HYD-", "").isdigit()
        ]
        next_cid = f"HYD-{(max(existing_nums) if existing_nums else 1000) + 1}"

        c_id_col, c_bal_col = st.columns(2)
        with c_id_col:
            enroll_id = st.text_input("Commuter ID", value=next_cid).strip().upper()
        with c_bal_col:
            enroll_bal = st.number_input("Initial Wallet (Rs.)", min_value=0, max_value=10000, value=500, step=50)

        enr_file = st.file_uploader("Upload Enrollment Palm Frame", type=["jpg", "jpeg", "png"], key="enr_up")
        if st.button("Save Biometric Template", type="primary", use_container_width=True):
            if not enroll_id or not enroll_id.startswith("HYD-"):
                st.error("Use format HYD-1001.")
            elif enroll_id in st.session_state["commuters"]:
                st.error(f"{enroll_id} is already enrolled.")
            elif enr_file is None:
                st.error("Upload a clear palm image to extract and store biometric features.")
            else:
                parsed = cached_extract(enr_file.getvalue())
                if parsed is None:
                    st.error("Invalid or corrupted image file.")
                else:
                    _, vein_map, kp_pts, des = parsed
                    if des is None or len(kp_pts) < 12:
                        st.error("Insufficient palm ridge keypoints detected. Provide a clearer image.")
                    else:
                        st.session_state["commuters"][enroll_id] = {
                            "commuterId": enroll_id,
                            "balance": int(enroll_bal),
                            "status": "Registered",
                            "entryStation": None,
                            "lastAction": f"Enrolled {now_label()}",
                            "kp_pts": kp_pts,
                            "des": des,
                        }
                        st.session_state["selected_id"] = enroll_id
                        st.session_state["gate_mode"] = "ENTRY"
                        st.session_state["decision"] = {
                            "kind": "idle",
                            "title": "Template enrolled",
                            "detail": f"{enroll_id} registered ({len(kp_pts)} keypoints). Present palm at gate sensor.",
                        }
                        st.rerun()

    with col_scan:
        st.markdown("**2. Live Turnstile Gate Verification (Fail-Closed)**")
        commuter_ids = sorted(st.session_state["commuters"].keys())

        if commuter_ids:
            if st.session_state["selected_id"] not in commuter_ids:
                st.session_state["selected_id"] = commuter_ids[0]

            s1, s2, s3 = st.columns([1.1, 1.0, 1.3])
            with s1:
                picked_id = st.selectbox(
                    "Selected Commuter",
                    commuter_ids,
                    index=commuter_ids.index(st.session_state["selected_id"]),
                )
                if picked_id != st.session_state["selected_id"]:
                    st.session_state["selected_id"] = picked_id
                    st.session_state["gate_mode"] = (
                        "EXIT"
                        if st.session_state["commuters"][picked_id]["status"] == "In Transit"
                        else "ENTRY"
                    )
                    st.session_state["decision"] = {
                        "kind": "idle",
                        "title": "Ready to scan",
                        "detail": "Present palm frame to authenticate against stored template.",
                    }
                    st.rerun()

            with s2:
                mode_pick = st.radio(
                    "Gate Direction",
                    ["ENTRY", "EXIT"],
                    index=0 if st.session_state["gate_mode"] == "ENTRY" else 1,
                    horizontal=True,
                )
                st.session_state["gate_mode"] = mode_pick

            with s3:
                gate_pick = st.selectbox(
                    "Station Gate",
                    BLUE_LINE_STATIONS,
                    index=BLUE_LINE_STATIONS.index(st.session_state["gate_station"]),
                )
                st.session_state["gate_station"] = gate_pick

            live_file = st.file_uploader("Present Live Palm Frame to Gate", type=["jpg", "jpeg", "png"], key="live_up")

            b_scan, b_topup, b_del = st.columns([2, 1, 1])
            with b_scan:
                run_verify = st.button("Verify & Open Gate", type="primary", use_container_width=True)
            with b_topup:
                if st.button("+ Rs. 100", use_container_width=True):
                    c = st.session_state["commuters"][st.session_state["selected_id"]]
                    c["balance"] += 100
                    c["lastAction"] = f"Top-up Rs. 100 {now_label()}"
                    st.session_state["decision"] = {
                        "kind": "idle",
                        "title": "Wallet topped up",
                        "detail": f"Added Rs. 100 to {c['commuterId']}. New balance: {format_inr(c['balance'])}.",
                    }
                    st.rerun()
            with b_del:
                if st.button("Remove ID", use_container_width=True):
                    rem_id = st.session_state["selected_id"]
                    del st.session_state["commuters"][rem_id]
                    st.session_state["selected_id"] = ""
                    st.session_state["decision"] = {
                        "kind": "idle",
                        "title": "Commuter removed",
                        "detail": f"{rem_id} biometric template purged.",
                    }
                    st.rerun()

            if run_verify:
                commuter = st.session_state["commuters"][st.session_state["selected_id"]]
                # STRICT FAIL-CLOSED: Deny immediately if no live palm image is provided
                if live_file is None:
                    st.session_state["decision"] = {
                        "kind": "denied",
                        "title": "No palm detected",
                        "detail": "Fail-closed gate policy: present a live palm image before scanning.",
                    }
                    st.rerun()

                parsed_live = cached_extract(live_file.getvalue())
                if parsed_live is None:
                    st.session_state["decision"] = {
                        "kind": "denied",
                        "title": "Sensor read error",
                        "detail": "Corrupted or unreadable frame from optical sensor.",
                    }
                    st.rerun()

                t0 = time.perf_counter()
                _, live_vein_map, live_pts, live_des = parsed_live
                stored_kps = [_LightKeyPoint(pt) for pt in commuter["kp_pts"]]
                live_kps = [_LightKeyPoint(pt) for pt in live_pts]

                score = match_biometric_descriptors(
                    live_kps, live_des, stored_kps, commuter["des"]
                )
                latency_ms = round((time.perf_counter() - t0) * 1000, 2)

                if score < MATCH_THRESHOLD:
                    st.session_state["decision"] = {
                        "kind": "denied",
                        "title": "Biometric mismatch",
                        "detail": (
                            f"RANSAC ORB match for {commuter['commuterId']} was {score}% "
                            f"(minimum {MATCH_THRESHOLD}% required). Latency: {latency_ms} ms."
                        ),
                    }
                elif st.session_state["gate_mode"] == "ENTRY":
                    if commuter["status"] == "In Transit":
                        st.session_state["decision"] = {
                            "kind": "denied",
                            "title": "Already in transit",
                            "detail": f"{commuter['commuterId']} entered at {commuter['entryStation']}. Exit first before re-entering.",
                        }
                    elif commuter["balance"] < MIN_ENTRY_BALANCE:
                        st.session_state["decision"] = {
                            "kind": "denied",
                            "title": "Minimum balance required",
                            "detail": f"Entry requires at least {format_inr(MIN_ENTRY_BALANCE)}. Current balance: {format_inr(commuter['balance'])}.",
                        }
                    else:
                        commuter["status"] = "In Transit"
                        commuter["entryStation"] = st.session_state["gate_station"]
                        commuter["lastAction"] = f"Entered {st.session_state['gate_station']} {now_label()}"
                        st.session_state["gate_mode"] = "EXIT"
                        st.session_state["decision"] = {
                            "kind": "approved",
                            "title": "Gate open",
                            "detail": (
                                f"Verified {commuter['commuterId']} ({score}% match in {latency_ms} ms). "
                                f"Entered at {st.session_state['gate_station']}."
                            ),
                        }
                else:
                    # EXIT validation
                    if commuter["status"] != "In Transit" or not commuter["entryStation"]:
                        st.session_state["decision"] = {
                            "kind": "denied",
                            "title": "No journey to close",
                            "detail": f"{commuter['commuterId']} has no active entry record.",
                        }
                    elif commuter["entryStation"] == st.session_state["gate_station"]:
                        st.session_state["decision"] = {
                            "kind": "denied",
                            "title": "Same-station exit blocked",
                            "detail": f"Entry and exit are both at {st.session_state['gate_station']}. Select destination station.",
                        }
                    else:
                        origin = commuter["entryStation"]
                        fare = calculate_fare(origin, st.session_state["gate_station"])
                        if commuter["balance"] < fare:
                            st.session_state["decision"] = {
                                "kind": "denied",
                                "title": "Balance too low",
                                "detail": f"Fare from {origin} is {format_inr(fare)}, wallet has {format_inr(commuter['balance'])}.",
                            }
                        else:
                            commuter["balance"] -= fare
                            commuter["status"] = "Registered"
                            commuter["entryStation"] = None
                            commuter["lastAction"] = f"Exited {st.session_state['gate_station']} • {format_inr(fare)} {now_label()}"
                            st.session_state["gate_mode"] = "ENTRY"
                            st.session_state["decision"] = {
                                "kind": "approved",
                                "title": "Gate open",
                                "detail": (
                                    f"Verified {commuter['commuterId']} ({score}% match in {latency_ms} ms). "
                                    f"Exited at {st.session_state['gate_station']} from {origin}."
                                ),
                                "fare": fare,
                                "balanceAfter": commuter["balance"],
                            }
                st.rerun()
        else:
            st.info("Enroll at least one commuter palm template on the left to activate turnstile verification.")

# Serialize safe public state (excluding raw biometric descriptors) for the display console
public_passengers = [
    {
        "commuterId": c["commuterId"],
        "balance": c["balance"],
        "status": c["status"],
        "entryStation": c["entryStation"],
        "lastAction": c["lastAction"],
    }
    for c in sorted(st.session_state["commuters"].values(), key=lambda x: x["commuterId"])
]

ui_state = {
    "stations": BLUE_LINE_STATIONS,
    "passengers": public_passengers,
    "selectedId": st.session_state["selected_id"],
    "mode": st.session_state["gate_mode"],
    "gate": st.session_state["gate_station"],
    "decision": st.session_state["decision"],
}

state_json = json.dumps(ui_state)

HTML_CONSOLE = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
<style>
  :root {{
    --page: #EDF2F3;
    --ink: #0E2A35;
    --muted: #52707B;
    --line: #D3DFE2;
    --card: #FFFFFF;
    --metro: #1F5FD1;
    --ok: #2FD08A;
    --bad: #FF7A7A;
    --warn: #F2B84B;
    --sel-bg: #EBF2FF;
  }}

  html[data-theme="dark"] {{
    --page: #0B111A;
    --ink: #F1F5F9;
    --muted: #94A3B8;
    --line: #233044;
    --card: #131B27;
    --metro: #3B82F6;
    --ok: #2FD08A;
    --bad: #FF7A7A;
    --warn: #F2B84B;
    --sel-bg: #1B293E;
  }}

  * {{ box-sizing: border-box; }}
  html, body {{
    margin: 0;
    background: var(--page);
    color: var(--ink);
    font-family: "Figtree", ui-sans-serif, system-ui, sans-serif;
    -webkit-font-smoothing: antialiased;
  }}

  .num {{ font-variant-numeric: tabular-nums; }}
  .wrap {{ max-width: 1180px; margin: 0 auto; padding: 18px; }}

  .topbar {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
    flex-wrap: wrap;
    margin-bottom: 18px;
  }}

  .brand {{ display: flex; align-items: center; gap: 12px; }}
  .brand-icon {{
    width: 44px; height: 44px; border-radius: 14px;
    background: var(--metro); color: #FFFFFF;
    display: grid; place-items: center; flex-shrink: 0;
  }}
  .brand h1 {{ margin: 0; font-size: 1.45rem; font-weight: 800; line-height: 1.15; }}
  .brand p {{ margin: 2px 0 0 0; font-size: 0.88rem; color: var(--muted); }}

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
    border: none;
    cursor: pointer;
    background: transparent;
    color: var(--muted);
  }}

  .theme-btn.active {{ background: #0E2A35; color: #FFFFFF; }}
  html[data-theme="dark"] .theme-btn.active {{ background: #3B82F6; color: #FFFFFF; }}

  .main-grid {{
    display: grid;
    grid-template-columns: minmax(0, 1fr) 330px;
    gap: 20px;
    align-items: start;
  }}

  @media (max-width: 900px) {{
    .main-grid {{ grid-template-columns: 1fr; }}
  }}

  .panel {{
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 20px;
    padding: 18px;
  }}

  .gate {{
    background: #0E2A35;
    color: #F2FAFA;
    border-radius: 26px;
    padding: 28px 32px;
    margin-bottom: 18px;
  }}
  .gate[data-kind="approved"] {{ background: #0C4A3A; }}
  .gate[data-kind="denied"] {{ background: #5A1D2A; }}

  .gate-inner {{
    display: grid;
    grid-template-columns: 180px minmax(0, 1fr);
    gap: 26px;
    align-items: center;
  }}

  @media (max-width: 640px) {{
    .gate-inner {{ grid-template-columns: 1fr; text-align: center; }}
  }}

  .ring-circle {{
    width: 158px; height: 158px; margin: 0 auto;
    border-radius: 50%;
    border: 2px solid rgba(255, 255, 255, 0.28);
    background: rgba(255, 255, 255, 0.06);
    display: grid; place-items: center;
  }}

  .gate-meta {{ font-size: 0.86rem; color: rgba(255, 255, 255, 0.7); margin: 0; }}
  .gate-title {{ font-size: 2rem; font-weight: 800; line-height: 1.15; margin: 4px 0 0 0; color: #FFFFFF; }}
  .gate-detail {{ font-size: 0.96rem; line-height: 1.5; color: rgba(255, 255, 255, 0.85); margin: 8px 0 0 0; }}

  .fare-row {{ display: flex; gap: 12px; margin-top: 16px; flex-wrap: wrap; }}
  .fare-box {{ background: rgba(255, 255, 255, 0.12); border-radius: 16px; padding: 10px 16px; }}
  .fare-box span {{ display: block; font-size: 0.74rem; color: rgba(255, 255, 255, 0.7); }}
  .fare-box strong {{ display: block; font-size: 1.35rem; font-weight: 800; margin-top: 2px; }}

  .track-header {{
    display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 8px;
  }}
  .track-header h2 {{ margin: 0; font-size: 1.06rem; font-weight: 800; }}

  .track-scroll {{ overflow-x: auto; margin-top: 14px; padding-bottom: 8px; }}
  .station-list {{ display: flex; list-style: none; margin: 0; padding: 0; min-width: max-content; }}
  .station-item {{ position: relative; width: 74px; text-align: center; }}

  .station-bar {{
    position: absolute; left: 0; right: 0; top: 11px; height: 4px; background: var(--line);
  }}
  .station-bar.on {{ background: var(--metro); }}

  .dot {{
    position: relative; z-index: 2; width: 15px; height: 15px; margin: 4px auto 6px auto;
    border-radius: 50%; border: 3px solid var(--line); background: var(--card);
  }}
  .dot.on {{ border-color: var(--metro); }}
  .dot.entry {{
    width: 22px; height: 22px; margin: 1px auto 3px auto;
    border-color: var(--metro); background: var(--metro);
  }}
  .dot.gate {{
    width: 22px; height: 22px; margin: 1px auto 3px auto;
    border-color: var(--ink); background: var(--card); border-width: 4px;
  }}

  .station-label {{
    display: block; font-size: 11px; line-height: 1.2; color: var(--muted); padding: 0 3px;
  }}
  .station-label.active {{ font-weight: 800; color: var(--ink); }}

  .commuter-list {{ list-style: none; margin: 12px 0 0 0; padding: 0; display: flex; flex-direction: column; gap: 8px; }}
  .commuter-row {{
    display: flex; align-items: center; gap: 10px;
    padding: 11px 13px; border-radius: 15px;
    border: 1px solid var(--line); background: var(--card);
  }}
  .commuter-row.selected {{ border-color: var(--metro); background: var(--sel-bg); }}
  .status-pill {{ width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; background: var(--ok); }}
  .status-pill.transit {{ background: var(--warn); }}
</style>
</head>
<body>
<div class="wrap" id="root"></div>

<script>
const DATA = {state_json};
const THEME_KEY = "hm_afc_theme_pref";
let currentTheme = localStorage.getItem(THEME_KEY) || "light";
document.documentElement.setAttribute("data-theme", currentTheme);

function escapeHtml(str) {{
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}}

function setTheme(t) {{
  currentTheme = t;
  localStorage.setItem(THEME_KEY, t);
  document.documentElement.setAttribute("data-theme", t);
  render();
}}

function inr(n) {{
  return "Rs. " + Number(n).toLocaleString("en-IN");
}}

function render() {{
  const stations = DATA.stations;
  const selected = DATA.passengers.find(p => p.commuterId === DATA.selectedId);
  const k = DATA.decision.kind;

  const entryIdx = selected && selected.entryStation ? stations.indexOf(selected.entryStation) : -1;
  const gateIdx = stations.indexOf(DATA.gate);
  const lo = entryIdx >= 0 ? Math.min(entryIdx, gateIdx) : -1;
  const hi = entryIdx >= 0 ? Math.max(entryIdx, gateIdx) : -1;

  let previewText = "Fare calculated at exit: Rs. 10 base + Rs. 4 per stop, max Rs. 60.";
  if (DATA.mode === "EXIT" && selected && selected.entryStation) {{
    const nStops = Math.abs(gateIdx - entryIdx);
    const estFare = Math.min(60, 10 + nStops * 4);
    previewText = `${{escapeHtml(selected.entryStation)}} to ${{escapeHtml(DATA.gate)}}: <b style="color:var(--ink);">${{nStops}} stops, ${{inr(estFare)}}</b>`;
  }}

  let iconSvg = `<svg width="72" height="72" viewBox="0 0 24 24" fill="none" stroke="rgba(255,255,255,0.88)" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M18 11V6a2 2 0 0 0-2-2a2 2 0 0 0-2 2"/><path d="M14 10V4a2 2 0 0 0-2-2a2 2 0 0 0-2 2v2"/><path d="M10 10.5V6a2 2 0 0 0-2-2a2 2 0 0 0-2 2v8"/><path d="M18 8a2 2 0 1 1 4 0v6a8 8 0 0 1-8 8h-2c-2.8 0-4.5-.86-5.99-2.34l-3.6-3.6a2 2 0 0 1 2.83-2.82L7 15"/></svg>`;
  if (k === "approved") {{
    iconSvg = `<svg width="74" height="74" viewBox="0 0 24 24" fill="none" stroke="#2FD08A" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/></svg>`;
  }} else if (k === "denied") {{
    iconSvg = `<svg width="74" height="74" viewBox="0 0 24 24" fill="none" stroke="#FF7A7A" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" x2="12" y1="8" y2="12"/><line x1="12" x2="12.01" y1="16" y2="16"/></svg>`;
  }}

  const stationNodes = stations.map((s, i) => {{
    const on = i >= lo && lo >= 0 && i <= hi;
    const isGate = i === gateIdx;
    const isEntry = i === entryIdx;
    const dotCls = isGate ? "dot gate" : (isEntry ? "dot entry" : (on ? "dot on" : "dot"));
    return `
      <li class="station-item">
        <span class="station-bar ${{on ? "on" : ""}}"></span>
        <div class="${{dotCls}}"></div>
        <span class="station-label ${{(isGate || isEntry) ? "active" : ""}}">${{escapeHtml(s)}}</span>
      </li>
    `;
  }}).join("");

  const commuterRows = DATA.passengers.map(p => {{
    const on = p.commuterId === DATA.selectedId;
    const sub = p.status === "In Transit" ? `In transit from ${{p.entryStation}}` : p.lastAction;
    return `
      <li class="commuter-row ${{on ? "selected" : ""}}">
        <span class="status-pill ${{p.status === "In Transit" ? "transit" : ""}}"></span>
        <div style="min-width:0; flex:1;">
          <div class="num" style="font-weight:700; font-size:0.95rem;">${{escapeHtml(p.commuterId)}}</div>
          <div style="font-size:0.78rem; color:var(--muted); white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">${{escapeHtml(sub)}}</div>
        </div>
        <div class="num" style="font-weight:800; font-size:0.95rem;">${{inr(p.balance)}}</div>
      </li>
    `;
  }}).join("");

  document.getElementById("root").innerHTML = `
    <div class="topbar">
      <div class="brand">
        <div class="brand-icon">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><rect width="16" height="16" x="4" y="3" rx="2"/><path d="M4 11h16"/><path d="M12 3v8"/><path d="m8 19-2 3"/><path d="m18 22-2-3"/><path d="M8 15h.01"/><path d="M16 15h.01"/></svg>
        </div>
        <div>
          <h1>Palm Vein Fare Gate</h1>
          <p>Hyderabad Metro Blue Line (Nagole to Raidurg • 23 Stations). Fail-Closed Biometric AFC.</p>
        </div>
      </div>

      <div class="theme-toggle">
        <button class="theme-btn ${{currentTheme === "light" ? "active" : ""}}" onclick="setTheme('light')">White Theme</button>
        <button class="theme-btn ${{currentTheme === "dark" ? "active" : ""}}" onclick="setTheme('dark')">Black Theme</button>
      </div>
    </div>

    <div class="main-grid">
      <section>
        <div class="gate" data-kind="${{escapeHtml(k)}}">
          <div class="gate-inner">
            <div class="ring-circle">${{iconSvg}}</div>
            <div>
              <p class="gate-meta">
                ${{selected ? `${{escapeHtml(selected.commuterId)}}  •  ${{inr(selected.balance)}}  •  ${{DATA.mode === "ENTRY" ? "Tap in" : "Tap out"}} at ${{escapeHtml(DATA.gate)}}` : "No commuter enrolled"}}
              </p>
              <h2 class="gate-title">${{escapeHtml(DATA.decision.title)}}</h2>
              <p class="gate-detail">${{escapeHtml(DATA.decision.detail)}}</p>
              ${{DATA.decision.fare !== undefined ? `
                <div class="fare-row">
                  <div class="fare-box"><span>Fare charged</span><strong class="num">${{inr(DATA.decision.fare)}}</strong></div>
                  <div class="fare-box"><span>Wallet balance</span><strong class="num">${{inr(DATA.decision.balanceAfter)}}</strong></div>
                </div>
              ` : ""}}
            </div>
          </div>
        </div>

        <div class="panel">
          <div class="track-header">
            <h2>Blue Line Corridor (23 Stations)</h2>
            <span class="num" style="font-size:0.86rem; color:var(--muted);">${{previewText}}</span>
          </div>
          <div class="track-scroll">
            <ol class="station-list">${{stationNodes}}</ol>
          </div>
        </div>
      </section>

      <aside class="panel">
        <h2 style="margin:0; font-size:1.06rem; font-weight:800;">Enrolled Commuters (${{DATA.passengers.length}})</h2>
        ${{DATA.passengers.length === 0 ? `
          <p style="font-size:0.86rem; color:var(--muted); margin-top:12px;">No biometric templates enrolled yet. Use Section 1 above to enroll a commuter.</p>
        ` : `
          <ul class="commuter-list">${{commuterRows}}</ul>
        `}}
      </aside>
    </div>
  `;
}}

render();
</script>
</body>
</html>
"""

components.html(HTML_CONSOLE, height=620, scrolling=True)