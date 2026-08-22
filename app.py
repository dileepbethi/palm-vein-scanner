import streamlit as st
import cv2
import numpy as np
import time

st.set_page_config(page_title="Metro Palm Ticketing Gateway", page_icon="🚇", layout="wide")

st.title("🚇 Metro Palm-Vein Biometric Ticketing System")
st.caption("Entry / Exit Distance-Based Fare System Prototype")

def process_palm(img):
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    denoised = cv2.bilateralFilter(gray, d=9, sigmaColor=75, sigmaSpace=75)
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(denoised)
    vein_pattern = cv2.adaptiveThreshold(
        enhanced, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 17, 3
    )
    return vein_pattern

def calculate_similarity(img1, img2):
    img1_resized = cv2.resize(img1, (200, 200))
    img2_resized = cv2.resize(img2, (200, 200))
    diff = cv2.absdiff(img1_resized, img2_resized)
    non_zero = np.count_nonzero(diff)
    similarity = max(0, 100 - (non_zero / (200 * 200) * 100))
    return round(similarity, 2)

# Session State Storage
if "db" not in st.session_state:
    st.session_state["db"] = {}

sidebar = st.sidebar
sidebar.header("👤 Passenger Registration")
reg_name = sidebar.text_input("Passenger ID", value="User 1")
reg_file = sidebar.file_uploader("Upload Palm Image", type=["jpg", "png", "jpeg"], key="reg")

if sidebar.button("Register Passenger") and reg_name and reg_file:
    file_bytes = np.asarray(bytearray(reg_file.read()), dtype=np.uint8)
    img = cv2.imdecode(file_bytes, 1)
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    
    st.session_state["db"][reg_name] = {
        "vein": process_palm(img),
        "balance": 200.0,
        "status": "OUT",
        "entry_station": None
    }
    sidebar.success(f"Registered {reg_name}! Balance: ₹200")

# Gate Type Selection
gate_type = st.radio("Select Turnstile Mode:", ("🟢 ENTRY GATE", "🔴 EXIT GATE"), horizontal=True)
station_name = st.selectbox("Select Station Location:", ["Ameerpet", "Miyapur", "MGBS", "Hitec City", "LB Nagar"])

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📷 Turnstile Scanner")
    uploaded = st.file_uploader("Scan Palm Image at Gate", type=["jpg", "png", "jpeg"], key="scan")
    scan_image = None
    if uploaded:
        file_bytes = np.asarray(bytearray(uploaded.read()), dtype=np.uint8)
        scan_image = cv2.cvtColor(cv2.imdecode(file_bytes, 1), cv2.COLOR_BGR2RGB)

with col2:
    st.subheader("⚡ Turnstile Decision Engine")
    if scan_image is not None:
        st.image(scan_image, caption="Scanned Palm", width=220)
        
        if st.button("🚀 Process Scan", type="primary"):
            start_time = time.time()
            live_vein = process_palm(scan_image)
            
            best_match = None
            highest_score = 0.0
            
            for name, user_data in st.session_state["db"].items():
                score = calculate_similarity(live_vein, user_data["vein"])
                if score > highest_score:
                    highest_score = score
                    best_match = name
            
            latency = round((time.time() - start_time) * 1000, 2)
            st.write(f"⏱️ **Latency:** `{latency} ms` | **Match:** `{highest_score}%`")
            
            if highest_score >= 60.0 and best_match:
                user = st.session_state["db"][best_match]
                
                # ENTRY LOGIC
                if "ENTRY" in gate_type:
                    if user["status"] == "IN":
                        st.warning(f"⚠️ {best_match} is ALREADY checked in at {user['entry_station']}. Exit first.")
                    else:
                        user["status"] = "IN"
                        user["entry_station"] = station_name
                        st.success(f"🟢 **GATE OPENED - WELCOME!**")
                        st.info(f"Passenger: **{best_match}** | Entry: **{station_name}**")
                        st.caption("Fare will be deducted at the EXIT gate.")
                
                # EXIT LOGIC
                else:
                    if user["status"] == "OUT":
                        st.error(f"❌ Invalid Exit! {best_match} has no active ENTRY record.")
                    else:
                        fare = 35.0  # Metro trip fare
                        if user["balance"] >= fare:
                            user["balance"] -= fare
                            user["status"] = "OUT"
                            prev_station = user["entry_station"]
                            user["entry_station"] = None
                            
                            st.success(f"🟢 **GATE OPENED - HAVE A SAFE JOURNEY!**")
                            st.balloons()
                            st.metric(label="Passenger ID", value=best_match)
                            st.metric(label="Trip Route", value=f"{prev_station} ➡️ {station_name}")
                            st.metric(label="Fare Deducted", value=f"₹{fare}")
                            st.metric(label="Remaining Balance", value=f"₹{user['balance']}")
                        else:
                            st.error(f"🔴 **INSUFFICIENT BALANCE** (Current: ₹{user['balance']}, Required: ₹{fare})")
            else:
                st.error("🔴 **ACCESS DENIED** - Unregistered Palm Pattern")

st.divider()
st.subheader("📋 Registered Metro Biometric Database")
if st.session_state["db"]:
    cols = st.columns(len(st.session_state["db"]))
    for idx, (name, data) in enumerate(st.session_state["db"].items()):
        with cols[idx]:
            st.write(f"**{name}**")
            st.write(f"Balance: **₹{data['balance']}**")
            st.write(f"Status: **{data['status']}**" + (f" ({data['entry_station']})" if data['entry_station'] else ""))
            st.image(data["vein"], caption=f"Template", width=130)