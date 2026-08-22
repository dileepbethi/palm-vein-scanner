import streamlit as st
import cv2
import numpy as np
import time

st.set_page_config(page_title="Metro Palm Ticketing System", page_icon="🚇", layout="wide")

st.title("🚇 Metro Palm-Vein Biometric Ticketing Gateway")
st.caption("Zero-Contact Instant Metro Gate Access Prototype")

# Helper function to extract feature vector/pattern
def process_palm(img):
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    denoised = cv2.bilateralFilter(gray, d=9, sigmaColor=75, sigmaSpace=75)
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(denoised)
    vein_pattern = cv2.adaptiveThreshold(
        enhanced, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 17, 3
    )
    return vein_pattern

# Helper to calculate similarity score between two images
def calculate_similarity(img1, img2):
    # Resize to same dimensions
    img1_resized = cv2.resize(img1, (200, 200))
    img2_resized = cv2.resize(img2, (200, 200))
    
    # Calculate Mean Squared Error / Match percentage
    diff = cv2.absdiff(img1_resized, img2_resized)
    non_zero = np.count_nonzero(diff)
    total_pixels = 200 * 200
    similarity = max(0, 100 - (non_zero / total_pixels * 100))
    return round(similarity, 2)

# Simulated Database of Registered Users
if "db" not in st.state_dict:
    st.state_dict["db"] = {}

sidebar = st.sidebar
sidebar.header("👤 Passenger Registration")
reg_name = sidebar.text_input("Passenger Name")
reg_file = sidebar.file_uploader("Upload Palm Image for Registration", type=["jpg", "png", "jpeg"], key="reg")

if sidebar.button("Register Passenger") and reg_name and reg_file:
    file_bytes = np.asarray(bytearray(reg_file.read()), dtype=np.uint8)
    img = cv2.imdecode(file_bytes, 1)
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    processed_vein = process_palm(img)
    
    st.state_dict["db"][reg_name] = {
        "vein": processed_vein,
        "balance": 150.0  # Default Metro Card Balance
    }
    sidebar.success(f"Registered {reg_name} successfully! Balance: ₹150")

# Main Gateway Scanning Section
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📷 Metro Turnstile Gate Scanner")
    input_type = st.radio("Scanner Input:", ("Upload Scan Image", "Webcam"), horizontal=True)
    
    scan_image = None
    if input_type == "Webcam":
        cam = st.camera_input("Place Palm Over Scanner")
        if cam:
            file_bytes = np.asarray(bytearray(cam.read()), dtype=np.uint8)
            scan_image = cv2.cvtColor(cv2.imdecode(file_bytes, 1), cv2.COLOR_BGR2RGB)
    else:
        uploaded = st.file_uploader("Scan Palm Image", type=["jpg", "png", "jpeg"], key="scan")
        if uploaded:
            file_bytes = np.asarray(bytearray(uploaded.read()), dtype=np.uint8)
            scan_image = cv2.cvtColor(cv2.imdecode(file_bytes, 1), cv2.COLOR_BGR2RGB)

with col2:
    st.subheader("⚡ Gateway Processing & Matching")
    if scan_image is not None:
        st.image(scan_image, caption="Captured Live Palm Scan", width=250)
        
        if st.button("🚀 Process & Authenticate Entry", type="primary"):
            start_time = time.time()
            live_vein = process_palm(scan_image)
            
            best_match = None
            highest_score = 0.0
            
            # Match against database
            for name, user_data in st.state_dict["db"].items():
                score = calculate_similarity(live_vein, user_data["vein"])
                if score > highest_score:
                    highest_score = score
                    best_match = name
            
            latency = round((time.time() - start_time) * 1000, 2)
            
            st.write(f"⏱️ **Matching Latency:** `{latency} ms`")
            
            # Threshold verification (Match score threshold)
            if highest_score >= 60.0 and best_match:
                user = st.state_dict["db"][best_match]
                fare = 30.0
                if user["balance"] >= fare:
                    user["balance"] -= fare
                    st.success(f"🟢 **ACCESS GRANTED - GATE OPENED**")
                    st.balloons()
                    st.metric(label="Passenger Recognized", value=best_match)
                    st.metric(label="Match Confidence", value=f"{highest_score}%")
                    st.metric(label="Remaining Wallet Balance", value=f"₹{user['balance']}")
                else:
                    st.error("🔴 **INSUFFICIENT BALANCE** - Please Recharge Wallet")
            else:
                st.error("🔴 **ACCESS DENIED** - Unregistered / Unrecognized Palm Pattern")
                if highest_score > 0:
                    st.warning(f"Closest match confidence: {highest_score}% (Threshold: 60%)")
    else:
        st.info("Awaiting Palm Scan at the Turnstile...")

# Display Registered Database
st.divider()
st.subheader("📋 Registered Metro Biometric Database")
if st.state_dict["db"]:
    cols = st.columns(len(st.state_dict["db"]))
    for idx, (name, data) in enumerate(st.state_dict["db"].items()):
        with cols[idx]:
            st.write(f"**{name}** | Balance: ₹{data['balance']}")
            st.image(data["vein"], caption=f"{name}'s Biometric Pattern", width=150)
else:
    st.write("No passengers registered yet. Use the left sidebar to add passengers.")