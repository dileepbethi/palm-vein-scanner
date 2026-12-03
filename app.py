import time
import cv2
import numpy as np
import streamlit as st

st.set_page_config(page_title="Hyderabad Metro AFC - Palm Vein Gate", layout="wide")

STATIONS = ["Nagole", "Uppal", "Ameerpet", "Hitec City", "Raidurg"]
BASE_FARE = 15.0
PER_HOP_FARE = 12.0
MAX_FARE = 65.0
MATCH_THRESHOLD = 35.0


def compute_fare(entry_station: str, exit_station: str) -> float:
    if entry_station == exit_station:
        return 10.0
    hops = abs(STATIONS.index(entry_station) - STATIONS.index(exit_station))
    return min(BASE_FARE + (hops * PER_HOP_FARE), MAX_FARE)


def extract_vein_map(rgb_img: np.ndarray) -> np.ndarray:
    # Green channel gives stronger contrast for subcutaneous blood vessels under standard sensors
    green = rgb_img[:, :, 1]
    resized = cv2.resize(green, (300, 300))
    filtered = cv2.bilateralFilter(resized, d=9, sigmaColor=75, sigmaSpace=75)
    clahe = cv2.createCLAHE(clipLimit=3.5, tileGridSize=(8, 8))
    enhanced = clahe.apply(filtered)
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


if "commuters" not in st.session_state:
    st.session_state["commuters"] = {}

st.title("Hyderabad Metro - Palm Vein AFC Terminal")
st.caption("Contactless Biometric Fare Collection Prototype | Corridor: Nagole - Raidurg")

# Sidebar: Commuter Enrollment
with st.sidebar:
    st.header("Commuter Enrollment")
    commuter_id = st.text_input("Commuter ID", value="HYD-1001")
    enroll_source = st.radio("Capture Source", ["Image Upload", "Camera"], horizontal=True)

    enroll_img = None
    if enroll_source == "Image Upload":
        up_file = st.file_uploader("Palm Scan Image", type=["jpg", "jpeg", "png"], key="enroll_up")
        if up_file:
            enroll_img = decode_image(up_file)
    else:
        cam_file = st.camera_input("Capture Palm", key="enroll_cam")
        if cam_file:
            enroll_img = decode_image(cam_file)

    if st.button("Enroll Commuter", use_container_width=True):
        if not commuter_id.strip():
            st.error("Enter a valid Commuter ID.")
        elif enroll_img is None:
            st.error("Provide a palm scan before enrolling.")
        else:
            vein_template = extract_vein_map(enroll_img)
            st.session_state["commuters"][commuter_id.strip()] = {
                "template": vein_template,
                "balance": 200.0,
                "in_transit": False,
                "origin": None,
            }
            st.success(f"Enrolled {commuter_id.strip()} | Balance: Rs. 200.00")
            st.image(vein_template, caption="Registered Vein Template", width=160)

# Main Terminal Controls
ctrl_col1, ctrl_col2 = st.columns(2)
with ctrl_col1:
    gate_direction = st.radio("Gate Direction", ["ENTRY", "EXIT"], horizontal=True)
with ctrl_col2:
    station = st.selectbox("Terminal Station", STATIONS)

st.divider()

scan_col, result_col = st.columns(2)

with scan_col:
    st.subheader("Optical Sensor Input")
    scan_source = st.radio("Input Mode", ["Image Upload", "Camera"], horizontal=True, key="scan_src")
    scan_img = None

    if scan_source == "Image Upload":
        scan_file = st.file_uploader("Upload Palm Frame", type=["jpg", "jpeg", "png"], key="scan_up")
        if scan_file:
            scan_img = decode_image(scan_file)
    else:
        scan_cam = st.camera_input("Scan Palm at Gate", key="scan_cam")
        if scan_cam:
            scan_img = decode_image(scan_cam)

with result_col:
    st.subheader("Authentication & Fare Engine")
    if scan_img is not None:
        live_template = extract_vein_map(scan_img)
        img_c1, img_c2 = st.columns(2)
        img_c1.image(scan_img, caption="Captured Frame", use_container_width=True)
        img_c2.image(live_template, caption="Extracted Vein Map", use_container_width=True)

        if st.button("Verify & Open Gate", type="primary", use_container_width=True):
            t0 = time.perf_counter()
            matched_id = None
            best_score = 0.0

            for cid, record in st.session_state["commuters"].items():
                score = match_templates(live_template, record["template"])
                if score > best_score:
                    best_score = score
                    matched_id = cid

            elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
            st.caption(f"Processing Time: {elapsed_ms} ms | Match Confidence: {best_score}%")

            if best_score >= MATCH_THRESHOLD and matched_id:
                user = st.session_state["commuters"][matched_id]

                if gate_direction == "ENTRY":
                    if user["in_transit"]:
                        st.warning(f"Access Blocked: {matched_id} already checked in at {user['origin']}.")
                    else:
                        user["in_transit"] = True
                        user["origin"] = station
                        st.success(f"GATE OPEN | Commuter: {matched_id} | Entry: {station}")
                else:
                    if not user["in_transit"]:
                        st.error(f"Access Denied: No active entry record found for {matched_id}.")
                    else:
                        origin_station = user["origin"]
                        fare = compute_fare(origin_station, station)

                        if user["balance"] >= fare:
                            user["balance"] = round(user["balance"] - fare, 2)
                            user["in_transit"] = False
                            user["origin"] = None
                            st.success(f"GATE OPEN | {origin_station} -> {station}")

                            m1, m2, m3 = st.columns(3)
                            m1.metric("Route", f"{origin_station} - {station}")
                            m2.metric("Fare Deducted", f"Rs. {fare:.2f}")
                            m3.metric("Wallet Balance", f"Rs. {user['balance']:.2f}")
                        else:
                            st.error(
                                f"Insufficient Balance | Fare: Rs. {fare:.2f} | Available: Rs. {user['balance']:.2f}"
                            )
            else:
                st.error("Access Denied: Biometric template mismatch.")

st.divider()
st.subheader("Active Commuter Ledger")
if st.session_state["commuters"]:
    ledger_rows = []
    for cid, data in st.session_state["commuters"].items():
        ledger_rows.append({
            "Commuter ID": cid,
            "Wallet Balance (INR)": f"{data['balance']:.2f}",
            "Transit State": "IN TRANSIT" if data["in_transit"] else "EXITED",
            "Origin Station": data["origin"] or "-",
        })
    st.table(ledger_rows)
else:
    st.caption("No commuters enrolled in current session.")
