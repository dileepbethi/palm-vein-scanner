import gradio as gr
import cv2
import numpy as np

def process_palm_scan(input_image):
    if input_image is None:
        return None, "Please capture or upload an image first."
    
    # Gradio passes RGB image array, convert to single channel Grayscale
    gray = cv2.cvtColor(input_image, cv2.COLOR_RGB2GRAY)
    
    # 1. Denoise image
    denoised = cv2.bilateralFilter(gray, d=9, sigmaColor=75, sigmaSpace=75)
    
    # 2. Contrast Enhancement (CLAHE)
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(denoised)
    
    # 3. Adaptive Thresholding to extract pattern
    vein_pattern = cv2.adaptiveThreshold(
        enhanced, 
        255, 
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
        cv2.THRESH_BINARY_INV, 
        17, 
        3
    )
    
    status_msg = "✅ Palm Pattern Extracted Successfully! Biometric Template Ready."
    return vein_pattern, status_msg

# Build the Web Interface using Gradio
with gr.Blocks(title="Palm Vein Biometric Scanner") as demo:
    gr.Markdown("# 🖐️ Palm AI - Biometric Scanner Prototype")
    gr.Markdown("Capture your palm using your webcam or upload an image to extract biometric vein patterns.")
    
    with gr.Row():
        with gr.Column():
            # Web camera / image input
            img_input = gr.Image(sources=["webcam", "upload"], type="numpy", label="Scan Palm")
            scan_btn = gr.Button("🔍 Process & Extract Veins", variant="primary")
            
        with gr.Column():
            # Output display
            img_output = gr.Image(label="Extracted Vein Pattern")
            status_output = gr.Textbox(label="Scanner Status")

    # Connect button click event to Python processing function
    scan_btn.click(fn=process_palm_scan, inputs=img_input, outputs=[img_output, status_output])

# Launch web app locally
if __name__ == "__main__":
    demo.launch(share=True)