"""
Image validation, decoding, and quality diagnostics for Your Style Twin.

Privacy guarantee:
All uploaded images are decoded and analyzed strictly in memory. No uploaded
face or body image is saved to disk or sent to any external service.
"""

from __future__ import annotations

from typing import Any

import cv2
import numpy as np

ALLOWED_CONTENT_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp",
}

MAX_IMAGE_BYTES = 10 * 1024 * 1024  # 10 MB


def decode_validated_image(
    image_bytes: bytes,
    content_type: str | None = None,
) -> np.ndarray:
    """Validate mime type, byte size, and decode an image strictly in memory."""
    if content_type and content_type.lower() not in ALLOWED_CONTENT_TYPES:
        raise ValueError("Unsupported file type. Upload a JPG, PNG, or WEBP image.")

    if not image_bytes:
        raise ValueError("Uploaded image file is empty.")

    if len(image_bytes) > MAX_IMAGE_BYTES:
        raise OverflowError("Image must be smaller than 10 MB.")

    arr = np.frombuffer(image_bytes, np.uint8)
    image = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if image is None or image.size == 0:
        raise ValueError(
            "Could not decode this image file. It may be corrupted or unsupported."
        )
    return image


def compute_image_quality(
    rgb_image: np.ndarray,
    skin_brightness_l: float | None = None,
    yaw_ratio: float | None = None,
    roll_deg: float | None = None,
) -> dict[str, Any]:
    """
    Evaluate image resolution, exposure, sharpness, white-balance cast, and
    head pose. Returns clear warnings and whether the photo is suitable for
    reliable color/geometry estimation.
    """
    height, width = rgb_image.shape[:2]
    issues: list[str] = []
    tips: list[str] = []

    min_dim = min(width, height)
    if min_dim < 260:
        issues.append("Very low resolution — facial landmarks and color tones may be unreliable.")
        tips.append("Upload a photo at least 500px on its shortest side.")
    elif min_dim < 420:
        issues.append("Moderate/low resolution — fine eye and lip sampling may be softer.")

    # Sharpness via Laplacian variance
    gray = cv2.cvtColor(rgb_image, cv2.COLOR_RGB2GRAY)
    blur_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    sharpness_label = "Sharp"
    if blur_var < 28.0:
        sharpness_label = "Blurry"
        issues.append("Photo appears blurry or heavily compressed.")
        tips.append("Hold the camera steady and avoid zooming in digitally.")
    elif blur_var < 75.0:
        sharpness_label = "Fair"

    # Global exposure
    mean_gray = float(np.mean(gray))
    exposure_label = "Balanced"
    brightness_metric = skin_brightness_l if skin_brightness_l is not None else (mean_gray / 255.0 * 100.0)
    if brightness_metric > 86.0 or mean_gray > 228.0:
        exposure_label = "Overexposed"
        issues.append("Lighting appears overexposed or washed out.")
        tips.append("Step back from direct sunlight or bright ring lights.")
    elif brightness_metric < 20.0 or mean_gray < 38.0:
        exposure_label = "Underexposed"
        issues.append("Lighting appears very dim or shadowed.")
        tips.append("Face a window with soft, indirect daylight.")

    # Simple white-balance cast heuristic (gray-world deviation)
    avg_rgb = np.mean(rgb_image.reshape(-1, 3), axis=0)
    avg_lum = float(np.mean(avg_rgb))
    cast_label = "Balanced"
    if avg_lum > 12.0:
        r_ratio = float(avg_rgb[0]) / avg_lum
        b_ratio = float(avg_rgb[2]) / avg_lum
        if r_ratio - b_ratio > 0.28:
            cast_label = "Warm/yellow cast"
            issues.append("Strong warm or yellow indoor lighting cast detected.")
            tips.append("Try natural window daylight to reduce lamp tint.")
        elif b_ratio - r_ratio > 0.24:
            cast_label = "Cool/blue cast"
            issues.append("Strong cool or blue lighting cast detected.")
            tips.append("Move out of deep shade or harsh cool LED light.")

    # Pose checks
    pose_label = "Front-facing"
    if yaw_ratio is not None:
        if yaw_ratio > 0.22:
            pose_label = "Strong turn"
            issues.append("Head is noticeably turned sideways — symmetry and ratios may be skewed.")
            tips.append("Look directly into the camera lens for front-facing analysis.")
        elif yaw_ratio > 0.14:
            pose_label = "Slight turn"
            issues.append("Head is slightly angled; uneven lighting may affect cheek comparisons.")

    if roll_deg is not None and abs(roll_deg) > 15.0:
        issues.append(f"Head tilt of {roll_deg:+.1f}° detected — automatically corrected before ratio math.")

    suitable_for_color = (
        exposure_label == "Balanced"
        and min_dim >= 260
        and blur_var >= 22.0
    )

    if len(issues) >= 3 or not suitable_for_color:
        confidence = "Low (retake suggested)"
    elif len(issues) >= 1:
        confidence = "Moderate"
    else:
        confidence = "Good (estimate)"

    return {
        "resolution": f"{width}×{height}",
        "sharpness_score": round(blur_var, 1),
        "sharpness_label": sharpness_label,
        "exposure_label": exposure_label,
        "skin_brightness_L": round(brightness_metric, 1),
        "white_balance_status": cast_label,
        "pose_status": pose_label,
        "suitable_for_color": suitable_for_color,
        "confidence_level": confidence,
        "warnings": issues,
        "tips": list(dict.fromkeys(tips)),
    }
