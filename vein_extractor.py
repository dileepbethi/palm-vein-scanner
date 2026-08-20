import cv2
import numpy as np

def extract_palm_veins(image_path):
    # 1. Load image in grayscale
    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        print("Error: Could not load image!")
        return None

    # 2. Denoise the image while maintaining crisp edges
    denoised = cv2.bilateralFilter(img, d=9, sigmaColor=75, sigmaSpace=75)

    # 3. Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)
    # This highlights sub-dermal vein shadows against skin tone
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(denoised)

    # 4. Adaptive Thresholding to extract binary vein mask
    veins = cv2.adaptiveThreshold(
        enhanced, 
        255, 
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
        cv2.THRESH_BINARY_INV, 
        17, 
        3
    )

    return veins

if __name__ == "__main__":
    # Test with any image of a hand/palm saved in your folder
    result = extract_palm_veins("sample_palm.jpg")
    
    if result is not None:
        cv2.imwrite("extracted_vein_output.png", result)
        print("✅ Vein extraction successful! Saved as 'extracted_vein_output.png'")