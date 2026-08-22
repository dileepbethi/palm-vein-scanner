import streamlit as st
import cv2
import numpy as np
import time

st.set_page_config(page_title="Hyderabad Metro Palm Gateway", page_icon="🚇", layout="wide")

st.title("🚇 Hyderabad Metro - Palm Biometric Gateway")
st.caption("Distance-Based Automatic Fare Collection (AFC) System Prototype")

# Hyderabad Metro Stations & Fare Matrix Logic
STATIONS = ["Nagole", "Uppal", "Ameerpet", "Hitec City", "Raidurg"]

# Dynamic Fare Calculator based on station distance
def calculate_metro_fare(entry_st, exit_st):
    if entry_st == exit_st:
        return 10.0  # Minimum penalty / same station exit
    
    idx1 = STATIONS.index(entry_st)
    idx2 = STATIONS.index(exit_st)
    distance_units = abs(idx1 - idx2)
    
    # Fare Structure: Base ₹15 + ₹12 per station hop
    fare = 15.0 + (distance_units * 12.0)
    return min(fare, 65.0)  # Max cap at ₹65

def process_palm(img):
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    denoised = cv2.bilateralFilter(gray, d=9, sigmaColor=75, sigmaSpace=75)
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(denoised)
    return cv2.adaptiveThreshold(enhanced, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 17, 3)

def calculate_similarity(img1, img2):
    img1_resized = cv2.resize(img1, (200, 200))
    img2_resized = cv2.resize(img2, (200, 200))
    diff = cv2.absdiff(img1_resized, img2_resized)
    return round(max(0, 100 - (np.count_nonzero(diff) / (200 * 200) * 100)), 2)

if "db" not in st.session_state:
    st.session_state["db"] = {}

# Sidebar Registration
sidebar = st.sidebar
sidebar.header("👤 Passenger Registration")
reg_name = sidebar.text_input("Passenger ID", value="User 1")
reg_file = sidebar.file_uploader("Upload Palm Image", type=["jpg", "png", "jpeg"], key="reg")

if sidebar.button("Register Passenger") and reg_name and reg_file:
    file_bytes = np.asarray(bytearray(reg_file.read()), dtype=np.uint8)
    img = cv2.cvtColor(cv2.imdecode(file_bytes, 1), cv2.COLOR_BGR2RGB)
    st.session_state["db"][reg_name] = {
        "vein": process_palm(img),
        "balance": 200.0,
        "status": "OUT",
        "entry_station": None
    }
    sidebar.success(f"Registered {reg_name}! Initial Wallet: ₹200")

# Turnstile Controls
gate_type = st.radio("Turnstile Gate Mode:", ("🟢 ENTRY GATE", "🔴 EXIT GATE"), horizontal=True)
current_station = st.selectbox("Current Metro Gate Location:", STATIONS)

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📷 Palm Scanner")
    uploaded = st.file_uploader("Scan Palm at Turnstile", type=["jpg", "png", "jpeg"], key="scan")
    scan_image = None
    if uploaded:
        file_bytes = np.asarray(bytearray(uploaded.read()), dtype=np.uint8)
        scan_image = cv2.cvtColor(cv2.imdecode(file_bytes, 1), cv2.COLOR_BGR2RGB)

with col2:
    st.subheader("⚡ Gateway Decision Engine")
    if scan_image is not None:
        st.image(scan_image, caption="Scanned Palm", width=200)
        
        if st.button("🚀 Process Gate Access", type="primary"):
            start_time = time.time()
            live_vein = process_palm(scan_image)
            best_match, highest_score = None, 0.0
            
            for name, user_data in st.session_state["db"].items():
                score = calculate_similarity(live_vein, user_data["vein"])
                if score > highest_score:
                    highest_score, best_match = score, name
            
            latency = round((time.time() - start_time) * 1000, 2)
            st.caption(f"Latency: {latency} ms | Biometric Match: {highest_score}%")
            
            if highest_score >= 60.0 and best_match:
                user = st.session_state["db"][best_match]
                
                # ENTRY GATE LOGIC
                if "ENTRY" in gate_type:
                    if user["status"] == "IN":
                        st.warning(f"⚠️ {best_match} is ALREADY checked-in at {user['entry_station']}.")
                    else:
                        user["status"] = "IN"
                        user["entry_station"] = current_station
                        st.success(f"🟢 **GATE OPENED - WELCOME TO METRO**")
                        st.info(f"Passenger: **{best_match}** | Entry Station: **{current_station}**")
                
                # EXIT GATE LOGIC
                else:
                    if user["status"] == "OUT":
                        st.error(f"❌ Invalid Exit! {best_match} has no active ENTRY check-in.")
                    else:
                        entry_st = user["entry_station"]
                        fare = calculate_metro_fare(entry_st, current_station)
                        
                        if user["balance"] >= fare:
                            user["balance"] -= fare
                            user["status"] = "OUT"
                            user["entry_station"] = None
                            
                            st.success(f"🟢 **GATE OPENED - THANK YOU FOR TRAVELLING**")
                            st.balloons()
                            st.metric(label="Trip Route", value=f"{entry_st} ➡️ {current_station}")
                            st.metric(label="Calculated Distance Fare", value=f"₹{fare}")
                            st.metric(label="Remaining Wallet Balance", value=f"₹{user['balance']}")
                        else:
                            st.error(f"🔴 **INSUFFICIENT BALANCE** (Required: ₹{fare}, Wallet: ₹{user['balance']})")
            else:
                st.error("🔴 **ACCESS DENIED** - Palm Not Recognized")

st.divider()
st.subheader("📋 Registered Passenger Wallet & Status")
if st.session_state["db"]:
    cols = st.columns(len(st.session_state["db"]))
    for idx, (name, data) in enumerate(st.session_state["db"].items()):
        with cols[idx]:
            st.write(f"**{name}**")
            st.write(f"Balance: **₹{data['balance']}**")
            st.write(f"Status: **{data['status']}**" + (f" ({data['entry_station']})" if data['entry_station'] else ""))