import streamlit as st
import cv2
import numpy as np

st.set_page_config(page_title="Palm Vein Scanner", page_icon="🖐️")

st.title("🖐️ Palm AI - Biometric Scanner Prototype")
st.write("Capture your palm or upload an image to extract biometric vein patterns.")

# Image Input Choice
input_type = st.radio("Choose Input Method:", ("Webcam", "Upload Image"))

input_image = None

if input_type == "Webcam":
    camera_file = st.camera_input("Take a photo of your palm")
    if camera_file is not None:
        file_bytes = np.asarray(bytearray(camera_file.read()), dtype=np.uint8)
        input_image = cv2.imdecode(file_bytes, 1)
        input_image = cv2.cvtColor(input_image, cv2.COLOR_BGR2RGB)
else:
    uploaded_file = st.file_uploader("Upload Palm Image", type=["jpg", "png", "jpeg"])
    if uploaded_file is not None:
        file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
        input_image = cv2.imdecode(file_bytes, 1)
        input_image = cv2.cvtColor(input_image, cv2.COLOR_BGR2RGB)

if input_image is not None:
    st.image(input_image, caption="Original Palm Image", use_container_width=True)
    
    if st.button("🔍 Process & Extract Veins", type="primary"):
        gray = cv2.cvtColor(input_image, cv2.COLOR_RGB2GRAY)
        denoised = cv2.bilateralFilter(gray, d=9, sigmaColor=75, sigmaSpace=75)
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(denoised)
        
        vein_pattern = cv2.adaptiveThreshold(
            enhanced, 
            255, 
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY_INV, 
            17, 
            3
        )
        
        st.success("✅ Palm Pattern Extracted Successfully! Biometric Template Ready.")
        st.image(vein_pattern, caption="Extracted Vein Pattern", use_container_width=True)