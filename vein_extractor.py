import cv2
import numpy as np


def decode_image_bytes(raw_bytes: bytes) -> np.ndarray | None:
    if not raw_bytes:
        return None
    arr = np.frombuffer(raw_bytes, dtype=np.uint8)
    bgr = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if bgr is None:
        return None
    return cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)


def resize_keep_aspect(gray: np.ndarray, target_width: int = 360) -> np.ndarray:
    h, w = gray.shape[:2]
    if w == 0 or h == 0:
        return gray
    scale = target_width / float(w)
    new_h = max(1, int(round(h * scale)))
    return cv2.resize(gray, (target_width, new_h), interpolation=cv2.INTER_AREA)


def extract_vein_features(rgb_img: np.ndarray) -> tuple[np.ndarray, list, np.ndarray | None]:
    """
    Extracts subcutaneous vascular contrast map and ORB descriptors.
    Note: Uses green-channel contrast enhancement for standard RGB camera simulation.
    """
    green = rgb_img[:, :, 1]
    scaled = resize_keep_aspect(green, target_width=360)

    # Crop central 75% palm ROI to suppress background noise
    h, w = scaled.shape
    y1, y2 = int(h * 0.12), int(h * 0.88)
    x1, x2 = int(w * 0.12), int(w * 0.88)
    roi = scaled[y1:y2, x1:x2]

    denoised = cv2.GaussianBlur(roi, (5, 5), 0)
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(denoised)

    # Visualization vein map (inverted vascular ridges)
    vein_map = cv2.adaptiveThreshold(
        enhanced, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 19, 3
    )

    # Compute ORB keypoints on the continuous CLAHE-enhanced grayscale ROI
    # (far more invariant to rotation & lighting than binary threshold pixels)
    orb = cv2.ORB_create(nfeatures=1000, scaleFactor=1.2, nlevels=8)
    keypoints, descriptors = orb.detectAndCompute(enhanced, None)
    return vein_map, keypoints, descriptors


def match_biometric_descriptors(
    kp1: list,
    des1: np.ndarray | None,
    kp2: list,
    des2: np.ndarray | None,
) -> float:
    if des1 is None or des2 is None or len(kp1) < 8 or len(kp2) < 8:
        return 0.0

    matcher = cv2.BFMatcher(cv2.NORM_HAMMING)
    knn_pairs = matcher.knnMatch(des1, des2, k=2)

    good_matches = []
    for pair in knn_pairs:
        if len(pair) == 2:
            m, n = pair
            if m.distance < 0.75 * n.distance:
                good_matches.append(m)

    if len(good_matches) < 8:
        return 0.0

    src_pts = np.float32([kp1[m.queryIdx].pt for m in good_matches]).reshape(-1, 1, 2)
    dst_pts = np.float32([kp2[m.trainIdx].pt for m in good_matches]).reshape(-1, 1, 2)

    _, inlier_mask = cv2.estimateAffinePartial2D(
        src_pts, dst_pts, method=cv2.RANSAC, ransacReprojThreshold=5.0
    )
    inliers = int(inlier_mask.sum()) if inlier_mask is not None else 0
    if inliers < 6:
        return 0.0

    # Normalized geometric inlier confidence score (0 - 100%)
    ratio = inliers / float(min(len(kp1), len(kp2)))
    score = min(100.0, ratio * 220.0)
    return round(score, 2)