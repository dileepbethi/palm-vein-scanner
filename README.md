# Hyderabad Metro Palm Vein AFC Prototype

Zero-budget proof-of-concept for a contactless palm-vein Automatic Fare Collection (AFC) turnstile modeled on the Hyderabad Metro Blue Line (23 stations: Nagole to Raidurg).

## Key Engineering Highlights
- **Fail-Closed Per-Commuter Verification:** Biometric templates (ORB descriptors extracted from CLAHE-enhanced palm ROIs) are bound to each enrolled commuter ID (HYD-1001, etc.) in server-side session state. Unverified or missing frames are strictly rejected.
- **Rotation & Lighting Resilient Matching:** Uses Lowe's ratio test (0.75) paired with cv2.estimateAffinePartial2D(..., cv2.RANSAC) geometric inlier verification.
- **Official Blue Line Distance Tariff:** Rs. 10 base + Rs. 4 per stop (capped at Rs. 60), with minimum entry balance enforcement (Rs. 10) and same-station exit blocking.

## Important Prototype Caveat
Production palm-vein turnstiles use dedicated 850nm Near-Infrared (NIR) optical sensors to image subcutaneous deoxygenated hemoglobin. This software prototype simulates the pipeline on standard visible-light RGB frames using green-channel contrast enhancement and is intended for demonstration and architectural evaluation only.

## Local Execution
1. python -m venv .venv
2. .venv\Scripts\activate
3. pip install -r requirements.txt
4. streamlit run app.py