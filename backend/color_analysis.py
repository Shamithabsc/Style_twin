"""
Rule-based Personal Color Analysis engine using MediaPipe FaceMesh + OpenCV.

Important transparency note:
This module does NOT use a trained machine-learning color classification model.
It extracts facial region colors via MediaPipe landmarks and OpenCV CIE LAB/HSV
analysis, optionally blends them with guided questionnaire inputs, and ranks
all 12 seasonal palettes using a transparent, weighted scoring formula.

Photo-based estimates are sensitive to lighting, white balance, camera filters,
and makeup, so every response includes lighting diagnostics and disclaimers.
"""

from __future__ import annotations

import math
from typing import Any

import cv2
import mediapipe as mp
import numpy as np

from color_palettes import SEASON_PROFILES, get_enriched_season_profiles
from face_landmarks import DetectedFace, detect_single_face
from image_processing import compute_image_quality

# Standard MediaPipe 478-point FaceMesh polygon landmark indices (with refine_landmarks=True)
REGION_POLYGONS = {
    "forehead": [107, 9, 336, 297, 338, 10, 109, 67],
    "left_cheek": [118, 119, 100, 205, 187, 123],
    "right_cheek": [347, 348, 329, 425, 411, 352],
    "chin": [199, 208, 171, 175, 396, 428],
    "outer_lips": [
        61, 185, 40, 39, 37, 0, 267, 269, 270, 409,
        291, 375, 321, 405, 314, 17, 84, 181, 91, 146,
    ],
    "inner_lips": [
        78, 191, 80, 81, 82, 13, 312, 311, 310, 415,
        308, 324, 318, 402, 317, 14, 87, 178, 88, 95,
    ],
    "left_brow": [70, 63, 105, 66, 107, 55, 65, 52, 53, 46],
    "right_brow": [300, 293, 334, 296, 336, 285, 295, 282, 283, 276],
}

# Refined iris landmark indices (available when refine_landmarks=True)
LEFT_IRIS = {"center": 468, "rim": [469, 470, 471, 472]}
RIGHT_IRIS = {"center": 473, "rim": [474, 475, 476, 477]}

# Scoring weights (sum to 1.0)
SCORE_WEIGHTS = {
    "undertone": 0.35,
    "depth": 0.25,
    "chroma": 0.20,
    "contrast": 0.20,
}

# Questionnaire value mappings used to blend transparently with photo readings
VEIN_TO_TEMP = {
    "green": 0.72,
    "blue_purple": -0.72,
    "both": 0.0,
    "olive_greenish": 0.18,
    "unsure": None,
}

JEWELRY_TO_TEMP = {
    "gold": 0.78,
    "silver": -0.78,
    "both": 0.0,
    "rose_gold": 0.28,
    "unsure": None,
}

SUN_TO_TEMP = {
    "tan_easily": 0.42,
    "burn_then_tan": -0.05,
    "burn_easily": -0.58,
    "unsure": None,
}

HAIR_TO_DEPTH = {
    "platinum_light_blonde": 0.12,
    "medium_blonde_light_brown": 0.32,
    "medium_brown": 0.56,
    "dark_brown": 0.78,
    "black": 0.94,
    "auburn_red": 0.55,
    "grey_silver": 0.38,
    "unsure": None,
}

HAIR_TO_TEMP_HINT = {
    "platinum_light_blonde": -0.18,
    "medium_blonde_light_brown": 0.08,
    "medium_brown": 0.0,
    "dark_brown": 0.0,
    "black": -0.18,
    "auburn_red": 0.65,
    "grey_silver": -0.55,
    "unsure": None,
}

EYE_TO_DEPTH = {
    "light_blue_grey_green": 0.20,
    "hazel_amber_light_brown": 0.48,
    "medium_brown": 0.65,
    "dark_brown_black": 0.88,
    "unsure": None,
}

CLOTHING_PREF_TO_TEMP = {
    "warm_earth": 0.72,
    "cool_berry_blue": -0.72,
    "neutral_both": 0.0,
    "unsure": None,
}

CLARITY_PREF_TO_CHROMA = {
    "soft_muted": 0.18,
    "bright_clear": 0.84,
    "balanced": 0.50,
    "unsure": None,
}

DEPTH_PREF_TO_DEPTH = {
    "light_pastel": 0.20,
    "medium_rich": 0.54,
    "deep_dark": 0.84,
    "unsure": None,
}


def _rgb_to_hex(rgb: tuple[float, float, float]) -> str:
    r = int(np.clip(round(rgb[0]), 0, 255))
    g = int(np.clip(round(rgb[1]), 0, 255))
    b = int(np.clip(round(rgb[2]), 0, 255))
    return f"#{r:02X}{g:02X}{b:02X}"


def _rgb_to_cie_lab(rgb: tuple[float, float, float]) -> tuple[float, float, float]:
    """Convert a single sRGB 0..255 triplet to standard CIE LAB (L* 0..100, a*, b* -128..127)."""
    pixel = np.array([[[int(np.clip(round(rgb[0]), 0, 255)),
                        int(np.clip(round(rgb[1]), 0, 255)),
                        int(np.clip(round(rgb[2]), 0, 255))]]], dtype=np.uint8)
    lab = cv2.cvtColor(pixel, cv2.COLOR_RGB2LAB)[0, 0].astype(np.float64)
    l_star = lab[0] * (100.0 / 255.0)
    a_star = lab[1] - 128.0
    b_star = lab[2] - 128.0
    return (float(l_star), float(a_star), float(b_star))


def _landmarks_to_polygon(landmarks, indices: list[int], width: int, height: int) -> np.ndarray:
    pts = []
    for idx in indices:
        lm = landmarks[idx]
        x = int(np.clip(round(lm.x * width), 0, width - 1))
        y = int(np.clip(round(lm.y * height), 0, height - 1))
        pts.append([x, y])
    return np.array(pts, dtype=np.int32)


def _normalized_polygon(landmarks, indices: list[int]) -> list[list[float]]:
    return [
        [round(float(np.clip(landmarks[idx].x, 0.0, 1.0)), 4),
         round(float(np.clip(landmarks[idx].y, 0.0, 1.0)), 4)]
        for idx in indices
    ]


def _robust_region_stats(
    rgb_image: np.ndarray,
    mask: np.ndarray,
    low_pct: float = 15.0,
    high_pct: float = 85.0,
    trim_by_brightness: bool = True,
) -> dict[str, Any] | None:
    """Compute outlier-trimmed median RGB, standard CIE LAB, chroma, and pixel count."""
    pixels = rgb_image[mask > 0]
    if pixels.size == 0 or len(pixels) < 12:
        return None

    pixels = pixels.astype(np.float64)
    if trim_by_brightness:
        lum = 0.2126 * pixels[:, 0] + 0.7152 * pixels[:, 1] + 0.0722 * pixels[:, 2]
        lo = np.percentile(lum, low_pct)
        hi = np.percentile(lum, high_pct)
        kept = pixels[(lum >= lo) & (lum <= hi)]
        if len(kept) >= 8:
            pixels = kept

    med_rgb = tuple(float(v) for v in np.median(pixels, axis=0))
    l_star, a_star, b_star = _rgb_to_cie_lab(med_rgb)
    chroma = math.sqrt(a_star * a_star + b_star * b_star)

    # HSV saturation (0..100%)
    hsv_pixel = cv2.cvtColor(
        np.array([[[int(round(med_rgb[0])), int(round(med_rgb[1])), int(round(med_rgb[2]))]]], dtype=np.uint8),
        cv2.COLOR_RGB2HSV,
    )[0, 0]
    saturation = float(hsv_pixel[1]) / 255.0 * 100.0

    return {
        "rgb": [round(med_rgb[0]), round(med_rgb[1]), round(med_rgb[2])],
        "hex": _rgb_to_hex(med_rgb),
        "lab": {
            "L": round(l_star, 1),
            "a": round(a_star, 1),
            "b": round(b_star, 1),
        },
        "chroma": round(chroma, 1),
        "saturation_pct": round(saturation, 1),
        "sample_pixels": int(len(pixels)),
    }


def _sample_iris_stats(rgb_image: np.ndarray, landmarks, iris_spec: dict[str, Any], width: int, height: int):
    """Sample iris pixels in a ring around center (avoiding dark pupil and bright catchlight)."""
    cx = landmarks[iris_spec["center"]].x * width
    cy = landmarks[iris_spec["center"]].y * height
    radii = []
    for idx in iris_spec["rim"]:
        dx = landmarks[idx].x * width - cx
        dy = landmarks[idx].y * height - cy
        radii.append(math.hypot(dx, dy))
    radius = float(np.mean(radii))
    if radius < 3.0:
        return None

    mask = np.zeros((height, width), dtype=np.uint8)
    outer_r = max(2, int(round(radius * 0.85)))
    inner_r = max(1, int(round(radius * 0.34)))
    cv2.circle(mask, (int(round(cx)), int(round(cy))), outer_r, 255, -1)
    cv2.circle(mask, (int(round(cx)), int(round(cy))), inner_r, 0, -1)

    return _robust_region_stats(rgb_image, mask, low_pct=15.0, high_pct=78.0), {
        "cx": round(cx / width, 4),
        "cy": round(cy / height, 4),
        "r": round(radius / max(width, height), 4),
    }


def _sample_hairline_approx(rgb_image: np.ndarray, landmarks, width: int, height: int):
    """Sample a small band slightly above the forehead landmarks as an approximate hair cue."""
    forehead_top = landmarks[10]
    chin_bottom = landmarks[152]
    face_h = abs(chin_bottom.y - forehead_top.y)
    face_w = abs(landmarks[454].x - landmarks[234].x)

    if face_h <= 0 or face_w <= 0:
        return None, None

    cx = (landmarks[109].x + landmarks[10].x + landmarks[338].x) / 3.0
    top_y = max(0.02, forehead_top.y - face_h * 0.22)
    bot_y = max(0.03, forehead_top.y - face_h * 0.06)
    half_w = face_w * 0.22

    if bot_y - top_y < 0.02:
        return None, None

    poly_norm = [
        [max(0.01, cx - half_w), top_y],
        [min(0.99, cx + half_w), top_y],
        [min(0.99, cx + half_w), bot_y],
        [max(0.01, cx - half_w), bot_y],
    ]
    pts = np.array([[int(p[0] * width), int(p[1] * height)] for p in poly_norm], dtype=np.int32)
    mask = np.zeros((height, width), dtype=np.uint8)
    cv2.fillPoly(mask, [pts], 255)
    stats = _robust_region_stats(rgb_image, mask, low_pct=15.0, high_pct=80.0)
    return stats, [[round(p[0], 4), round(p[1], 4)] for p in poly_norm]


def _check_photo_quality(
    rgb_image: np.ndarray,
    landmarks,
    skin_stats: dict[str, Any],
    questionnaire: dict[str, Any],
) -> dict[str, Any]:
    """Produce transparent lighting, exposure, cast, and self-reported warnings."""
    height, width = rgb_image.shape[:2]
    warnings: list[str] = []
    tips: list[str] = []

    if min(width, height) < 360:
        warnings.append("Low image resolution detected; fine eye and lip tones may be less reliable.")

    skin_l = skin_stats["lab"]["L"]
    if skin_l > 86:
        warnings.append("Skin highlights appear very bright or overexposed, which can wash out undertone warmth and depth.")
        tips.append("Move slightly away from direct sunlight or turn down screen brightness.")
    elif skin_l < 22:
        warnings.append("Image lighting appears dim or underexposed, which can shift skin depth deeper than it is.")
        tips.append("Face a window with soft, indirect daylight for clearer readings.")

    # Background / overall white balance sanity check (simple gray-world deviation check)
    avg_rgb = np.mean(rgb_image.reshape(-1, 3), axis=0)
    mean_lum = float(np.mean(avg_rgb))
    cast_status = "Balanced"
    if mean_lum > 10:
        r_ratio = avg_rgb[0] / mean_lum
        b_ratio = avg_rgb[2] / mean_lum
        if r_ratio - b_ratio > 0.28:
            cast_status = "Warm lighting cast detected"
            warnings.append("The overall photo has a strong warm/yellow cast (common indoors or under tungsten bulbs).")
            tips.append("Retake near neutral daylight to reduce yellow lamp influence.")
        elif b_ratio - r_ratio > 0.24:
            cast_status = "Cool lighting cast detected"
            warnings.append("The overall photo has a noticeable cool/blue cast (common in heavy shade or cool LEDs).")

    # Simple head yaw check
    nose_x = landmarks[1].x
    left_edge = landmarks[234].x
    right_edge = landmarks[454].x
    span = abs(right_edge - left_edge)
    if span > 0:
        yaw_ratio = abs((nose_x - left_edge) / span - 0.5)
        if yaw_ratio > 0.16:
            warnings.append("Face looks slightly angled; uneven cheek shadows can affect undertone sampling.")

    # Self-reported questionnaire conditions
    lighting_note = questionnaire.get("photo_lighting")
    if lighting_note == "warm_indoor":
        warnings.append("Self-reported warm indoor lighting may push photo undertone warmer than natural skin.")
    elif lighting_note == "cool_fluorescent":
        warnings.append("Self-reported cool/fluorescent lighting may push photo undertone cooler.")
    elif lighting_note == "filter_or_makeup":
        warnings.append("Self-reported filters or makeup can significantly alter sampled skin and lip colors.")

    if questionnaire.get("wearing_makeup") == "yes":
        warnings.append("Makeup was reported on the face—lip, cheek, and foundation tones may skew the raw photo reading.")

    confidence_label = "Moderate"
    if len(warnings) >= 3:
        confidence_label = "Low (retake suggested)"
    elif len(warnings) == 0:
        confidence_label = "Good (still an estimate)"

    return {
        "resolution": f"{width}×{height}",
        "skin_brightness_L": round(skin_l, 1),
        "white_balance_status": cast_status,
        "confidence_level": confidence_label,
        "warnings": warnings,
        "tips": tips,
    }


def _compute_ita_angle(l_star: float, b_star: float) -> float:
    """Individual Typology Angle (ITA°) commonly used as a lightness/depth heuristic."""
    denom = b_star if abs(b_star) > 0.5 else 0.5
    return math.degrees(math.atan2(l_star - 50.0, denom))


def _clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))


def _blend_signals(photo_val: float, photo_weight: float, hints: list[tuple[str, float, float]]) -> tuple[float, list[str]]:
    """Blend a raw photo value with weighted questionnaire hints transparently."""
    total_w = photo_weight
    weighted_sum = photo_val * photo_weight
    used_notes = []
    for label, value, weight in hints:
        weighted_sum += value * weight
        total_w += weight
        used_notes.append(label)
    return weighted_sum / total_w, used_notes


def _classify_undertone(temp_score: float, olive_score: float, low_quality: bool = False) -> str:
    if low_quality and abs(temp_score) < 0.25 and olive_score < 0.55:
        return "Uncertain"
    if olive_score >= 0.58 and -0.32 <= temp_score <= 0.42:
        return "Olive/Neutral"
    if temp_score >= 0.22:
        return "Warm"
    if temp_score <= -0.22:
        return "Cool"
    return "Neutral"


def _classify_depth(depth_score: float) -> str:
    if depth_score < 0.22:
        return "Fair"
    if depth_score < 0.40:
        return "Light"
    if depth_score < 0.62:
        return "Medium"
    if depth_score < 0.78:
        return "Tan"
    return "Deep"


def _classify_chroma(chroma_score: float) -> str:
    if chroma_score >= 0.64:
        return "Bright"
    if chroma_score <= 0.38:
        return "Muted"
    return "Medium"


def _classify_contrast(contrast_score: float) -> str:
    if contrast_score < 0.36:
        return "Low"
    if contrast_score < 0.68:
        return "Medium"
    return "High"


def _score_season(
    user_temp: float,
    user_depth: float,
    user_chroma: float,
    user_contrast: float,
    olive_score: float,
    season: dict[str, Any],
) -> dict[str, Any]:
    """Compute a transparent 0–100 score breakdown for one of the 12 subseasons."""
    t = season["targets"]

    # Temperature similarity (range difference 0..2)
    temp_diff = abs(user_temp - t["temp"])
    temp_sim = _clamp(1.0 - temp_diff / 1.45, 0.0, 1.0)
    # Gentle olive affinity nudge when user exhibits olive/neutral cues
    if olive_score >= 0.55:
        olive_bonus = (t.get("olive_affinity", 0.3) - 0.5) * 0.24 * olive_score
        temp_sim = _clamp(temp_sim + olive_bonus, 0.0, 1.0)

    depth_sim = _clamp(1.0 - abs(user_depth - t["depth"]) / 0.85, 0.0, 1.0)
    chroma_sim = _clamp(1.0 - abs(user_chroma - t["chroma"]) / 0.85, 0.0, 1.0)
    contrast_sim = _clamp(1.0 - abs(user_contrast - t["contrast"]) / 0.88, 0.0, 1.0)

    u_pts = round(temp_sim * SCORE_WEIGHTS["undertone"] * 100.0, 1)
    d_pts = round(depth_sim * SCORE_WEIGHTS["depth"] * 100.0, 1)
    ch_pts = round(chroma_sim * SCORE_WEIGHTS["chroma"] * 100.0, 1)
    co_pts = round(contrast_sim * SCORE_WEIGHTS["contrast"] * 100.0, 1)
    total = round(u_pts + d_pts + ch_pts + co_pts, 1)

    reasons = []
    if temp_sim >= 0.78:
        reasons.append("Strong undertone harmony")
    elif temp_sim < 0.45:
        reasons.append("Undertone sits farther away")

    if depth_sim >= 0.78:
        reasons.append("Depth matches well")
    if chroma_sim >= 0.78:
        reasons.append("Chroma/clarity aligns")
    if contrast_sim >= 0.78:
        reasons.append("Contrast level aligns")
    if olive_score >= 0.58 and t.get("olive_affinity", 0) >= 0.75:
        reasons.append("Olive-friendly palette")

    return {
        "id": season["id"],
        "name": season["name"],
        "family": season["family"],
        "total_score": total,
        "breakdown": {
            "undertone_score": u_pts,
            "undertone_max": round(SCORE_WEIGHTS["undertone"] * 100, 0),
            "depth_score": d_pts,
            "depth_max": round(SCORE_WEIGHTS["depth"] * 100, 0),
            "chroma_score": ch_pts,
            "chroma_max": round(SCORE_WEIGHTS["chroma"] * 100, 0),
            "contrast_score": co_pts,
            "contrast_max": round(SCORE_WEIGHTS["contrast"] * 100, 0),
        },
        "match_notes": reasons,
    }


def analyze_personal_color(
    image: np.ndarray,
    questionnaire: dict[str, Any] | None = None,
    detected_face: DetectedFace | None = None,
) -> dict[str, Any]:
    """
    Analyze a BGR OpenCV image using MediaPipe FaceMesh landmarks and optional
    guided questionnaire hints to estimate the user's 12-season color profile.
    If `detected_face` is already provided (e.g. from /analyze-studio), reuses
    it so landmark detection runs only once.
    """
    q = questionnaire or {}
    rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    height, width = rgb_image.shape[:2]

    face = detected_face if detected_face is not None else detect_single_face(rgb_image)
    landmarks = face.landmarks_raw
    sampled_regions: dict[str, dict[str, Any]] = {}
    overlay_regions: list[dict[str, Any]] = []

    # 1. Sample skin regions (forehead, left cheek, right cheek, chin)
    skin_keys = [
        ("forehead", "Forehead"),
        ("left_cheek", "Left Cheek"),
        ("right_cheek", "Right Cheek"),
        ("chin", "Chin"),
    ]
    skin_rgb_samples = []
    skin_lab_samples = []
    for key, label in skin_keys:
        poly = _landmarks_to_polygon(landmarks, REGION_POLYGONS[key], width, height)
        mask = np.zeros((height, width), dtype=np.uint8)
        cv2.fillPoly(mask, [poly], 255)
        stats = _robust_region_stats(rgb_image, mask)
        if stats:
            sampled_regions[key] = {"label": label, "category": "skin", **stats}
            skin_rgb_samples.append(stats["rgb"])
            skin_lab_samples.append([stats["lab"]["L"], stats["lab"]["a"], stats["lab"]["b"]])
            overlay_regions.append({
                "id": key,
                "label": label,
                "hex": stats["hex"],
                "type": "polygon",
                "points": _normalized_polygon(landmarks, REGION_POLYGONS[key]),
            })

    if not skin_rgb_samples:
        raise ValueError("Could not sample facial skin regions clearly from this photo.")

    mean_skin_rgb = tuple(float(v) for v in np.median(np.array(skin_rgb_samples), axis=0))
    skin_l, skin_a, skin_b = _rgb_to_cie_lab(mean_skin_rgb)
    skin_chroma = math.sqrt(skin_a * skin_a + skin_b * skin_b)
    ita_angle = _compute_ita_angle(skin_l, skin_b)

    skin_summary = {
        "label": "Combined Skin",
        "category": "skin",
        "rgb": [round(mean_skin_rgb[0]), round(mean_skin_rgb[1]), round(mean_skin_rgb[2])],
        "hex": _rgb_to_hex(mean_skin_rgb),
        "lab": {"L": round(skin_l, 1), "a": round(skin_a, 1), "b": round(skin_b, 1)},
        "chroma": round(skin_chroma, 1),
        "ita_angle": round(ita_angle, 1),
    }

    # 2. Sample lips (outer contour minus inner mouth opening)
    lip_mask = np.zeros((height, width), dtype=np.uint8)
    outer_poly = _landmarks_to_polygon(landmarks, REGION_POLYGONS["outer_lips"], width, height)
    inner_poly = _landmarks_to_polygon(landmarks, REGION_POLYGONS["inner_lips"], width, height)
    cv2.fillPoly(lip_mask, [outer_poly], 255)
    cv2.fillPoly(lip_mask, [inner_poly], 0)
    lip_stats = _robust_region_stats(rgb_image, lip_mask, low_pct=15.0, high_pct=85.0)
    if lip_stats:
        sampled_regions["lips"] = {"label": "Natural Lips", "category": "lip", **lip_stats}
        overlay_regions.append({
            "id": "lips",
            "label": "Lips",
            "hex": lip_stats["hex"],
            "type": "polygon",
            "points": _normalized_polygon(landmarks, REGION_POLYGONS["outer_lips"]),
        })

    # 3. Sample eyebrows
    brow_mask = np.zeros((height, width), dtype=np.uint8)
    for b_key in ("left_brow", "right_brow"):
        b_poly = _landmarks_to_polygon(landmarks, REGION_POLYGONS[b_key], width, height)
        cv2.fillPoly(brow_mask, [b_poly], 255)
    brow_stats = _robust_region_stats(rgb_image, brow_mask, low_pct=5.0, high_pct=55.0)
    if brow_stats:
        sampled_regions["brows"] = {"label": "Eyebrows", "category": "hair", **brow_stats}
        overlay_regions.append({
            "id": "left_brow",
            "label": "Brow",
            "hex": brow_stats["hex"],
            "type": "polygon",
            "points": _normalized_polygon(landmarks, REGION_POLYGONS["left_brow"]),
        })
        overlay_regions.append({
            "id": "right_brow",
            "label": "Brow",
            "hex": brow_stats["hex"],
            "type": "polygon",
            "points": _normalized_polygon(landmarks, REGION_POLYGONS["right_brow"]),
        })

    # 4. Sample irises (using refine_landmarks=True points 468-477)
    iris_samples = []
    for i_key, spec in (("left_iris", LEFT_IRIS), ("right_iris", RIGHT_IRIS)):
        res = _sample_iris_stats(rgb_image, landmarks, spec, width, height)
        if res is not None:
            i_stats, circle = res
            if i_stats:
                iris_samples.append(i_stats)
                overlay_regions.append({
                    "id": i_key,
                    "label": "Iris",
                    "hex": i_stats["hex"],
                    "type": "circle",
                    **circle,
                })
    iris_stats = None
    if iris_samples:
        avg_iris_rgb = tuple(
            float(v) for v in np.mean(np.array([s["rgb"] for s in iris_samples]), axis=0)
        )
        il, ia, ib = _rgb_to_cie_lab(avg_iris_rgb)
        iris_stats = {
            "label": "Eye Iris (Est.)",
            "category": "eye",
            "rgb": [round(avg_iris_rgb[0]), round(avg_iris_rgb[1]), round(avg_iris_rgb[2])],
            "hex": _rgb_to_hex(avg_iris_rgb),
            "lab": {"L": round(il, 1), "a": round(ia, 1), "b": round(ib, 1)},
            "chroma": round(math.sqrt(ia * ia + ib * ib), 1),
            "sample_pixels": sum(s["sample_pixels"] for s in iris_samples),
        }
        sampled_regions["iris"] = iris_stats

    # 5. Approximate hairline / hair sample above forehead
    hair_stats, hair_poly_norm = _sample_hairline_approx(rgb_image, landmarks, width, height)
    if hair_stats and hair_poly_norm:
        sampled_regions["hairline"] = {
            "label": "Hairline (Approx.)",
            "category": "hair",
            **hair_stats,
        }
        overlay_regions.append({
            "id": "hairline",
            "label": "Hairline (approx.)",
            "hex": hair_stats["hex"],
            "type": "polygon",
            "points": hair_poly_norm,
        })

    # --- Feature extraction (transparent heuristics) ---
    # A. Photo Temperature / Undertone (-1 cool .. +1 warm)
    # In CIE LAB on human skin, higher b* relative to a* indicates yellower/warmer cast.
    # Neutral balanced skin typically sits around a* ~ 8-15, b* ~ 11-18 depending on depth.
    b_minus_a = skin_b - (skin_a * 0.92)
    # Normalize around neutral baseline; deep skin naturally has lower raw b* magnitude
    depth_scale = _clamp(skin_l / 65.0, 0.55, 1.15)
    photo_temp = _clamp((b_minus_a - 3.8) / (10.5 * depth_scale), -1.0, 1.0)

    # Lip undertone supporting cue (warm lips have higher b* relative to a*)
    if lip_stats:
        lip_b = lip_stats["lab"]["b"]
        lip_a = max(lip_stats["lab"]["a"], 1.0)
        lip_temp_hint = _clamp((lip_b / lip_a - 0.52) / 0.55, -0.75, 0.75)
        photo_temp = _clamp(photo_temp * 0.80 + lip_temp_hint * 0.20, -1.0, 1.0)

    # Olive detection heuristic: noticeable yellow (b*) with comparatively subdued redness (a*)
    olive_photo = 0.0
    if skin_a > 0.5 and skin_b > 9.0:
        ab_ratio = skin_b / max(skin_a, 1.0)
        if ab_ratio >= 1.65 and skin_a <= 14.5:
            olive_photo = _clamp((ab_ratio - 1.50) / 0.85, 0.0, 1.0)
        elif ab_ratio >= 1.45 and skin_l <= 68:
            olive_photo = _clamp((ab_ratio - 1.40) / 1.0, 0.0, 0.75)
    olive_hints = []
    if q.get("vein_color") == "olive_greenish":
        olive_hints.append(("Vein questionnaire (greenish-olive)", 0.90, 0.45))
    elif q.get("vein_color") == "both":
        olive_hints.append(("Vein questionnaire (blue & green mix)", 0.45, 0.20))
    if q.get("undertone_guess") == "olive":
        olive_hints.append(("Self-reported olive hint", 0.92, 0.55))
    olive_score, olive_notes = _blend_signals(olive_photo, 0.65, olive_hints)

    # Blend photo temperature with guided questionnaire
    temp_hints: list[tuple[str, float, float]] = []
    if (v := VEIN_TO_TEMP.get(q.get("vein_color"))) is not None:
        temp_hints.append(("Vein color cue", v, 0.26))
    if (v := JEWELRY_TO_TEMP.get(q.get("jewelry_pref"))) is not None:
        temp_hints.append(("Jewelry preference", v, 0.30))
    if (v := SUN_TO_TEMP.get(q.get("sun_reaction"))) is not None:
        temp_hints.append(("Sun reaction", v, 0.16))
    if (v := CLOTHING_PREF_TO_TEMP.get(q.get("best_clothing_temp"))) is not None:
        temp_hints.append(("Flattering clothing tones", v, 0.32))
    if (v := HAIR_TO_TEMP_HINT.get(q.get("natural_hair"))) is not None:
        temp_hints.append(("Natural hair tone", v, 0.14))

    # Lower photo weight slightly if self-reported artificial lighting/makeup/filter
    photo_temp_weight = 0.55
    if q.get("photo_lighting") in ("warm_indoor", "cool_fluorescent", "filter_or_makeup"):
        photo_temp_weight = 0.32
    if q.get("wearing_makeup") == "yes":
        photo_temp_weight = min(photo_temp_weight, 0.34)

    final_temp, temp_q_notes = _blend_signals(photo_temp, photo_temp_weight, temp_hints)

    # B. Depth (0 light .. 1 deep)
    skin_depth_photo = _clamp((76.0 - skin_l) / 48.0, 0.0, 1.0)
    hair_l = brow_stats["lab"]["L"] if brow_stats else skin_l - 22.0
    if hair_stats and abs(hair_stats["lab"]["L"] - skin_l) > 8.0:
        hair_l = min(hair_l, (hair_l * 0.55 + hair_stats["lab"]["L"] * 0.45))
    eye_l = iris_stats["lab"]["L"] if iris_stats else hair_l + 6.0

    hair_depth_photo = _clamp((68.0 - hair_l) / 56.0, 0.0, 1.0)
    eye_depth_photo = _clamp((66.0 - eye_l) / 52.0, 0.0, 1.0)

    # Combine skin (45%) + hair/brow (35%) + eye (20%)
    photo_depth = _clamp(
        skin_depth_photo * 0.45 + hair_depth_photo * 0.35 + eye_depth_photo * 0.20,
        0.0,
        1.0,
    )
    depth_hints: list[tuple[str, float, float]] = []
    if (v := HAIR_TO_DEPTH.get(q.get("natural_hair"))) is not None:
        depth_hints.append(("Natural hair depth", v, 0.32))
    if (v := EYE_TO_DEPTH.get(q.get("eye_color"))) is not None:
        depth_hints.append(("Eye depth", v, 0.22))
    if (v := DEPTH_PREF_TO_DEPTH.get(q.get("preferred_depth"))) is not None:
        depth_hints.append(("Flattering depth preference", v, 0.24))

    final_depth, depth_q_notes = _blend_signals(photo_depth, 0.58, depth_hints)

    # C. Contrast (0 low .. 1 high)
    # Luminance gap between lightest key feature (skin) and darkest (hair/brow/eye)
    darkest_l = min(hair_l, eye_l)
    l_gap_hair = max(0.0, skin_l - darkest_l)
    lip_gap = abs(skin_l - lip_stats["lab"]["L"]) if lip_stats else 14.0
    photo_contrast = _clamp((l_gap_hair * 0.78 + lip_gap * 0.55) / 58.0, 0.0, 1.0)

    contrast_hints: list[tuple[str, float, float]] = []
    if (hq := HAIR_TO_DEPTH.get(q.get("natural_hair"))) is not None:
        # Estimate contrast from skin depth vs reported natural hair depth
        q_contrast = _clamp(abs(skin_depth_photo - hq) * 1.15 + 0.12, 0.05, 0.96)
        contrast_hints.append(("Reported hair-to-skin contrast", q_contrast, 0.32))
    if q.get("preferred_depth") == "deep_dark" and skin_depth_photo < 0.45:
        contrast_hints.append(("Enjoys deep-dark contrast", 0.78, 0.18))

    final_contrast, contrast_q_notes = _blend_signals(photo_contrast, 0.62, contrast_hints)

    # D. Chroma / Clarity (0 soft/muted .. 1 bright/clear)
    # Blend skin chroma, lip saturation, iris clarity, and overall facial contrast
    lip_chroma = lip_stats["chroma"] if lip_stats else 20.0
    iris_chroma = iris_stats["chroma"] if iris_stats else 10.0
    photo_chroma = _clamp(
        ((skin_chroma - 11.0) / 22.0) * 0.25
        + ((lip_chroma - 12.0) / 28.0) * 0.30
        + ((iris_chroma - 4.0) / 20.0) * 0.15
        + photo_contrast * 0.30,
        0.0,
        1.0,
    )
    chroma_hints: list[tuple[str, float, float]] = []
    if (v := CLARITY_PREF_TO_CHROMA.get(q.get("clarity_pref"))) is not None:
        chroma_hints.append(("Muted vs. bright clothing preference", v, 0.45))

    final_chroma, chroma_q_notes = _blend_signals(photo_chroma, 0.52, chroma_hints)

    # --- Photo quality diagnostics (shared pipeline) ---
    photo_quality = compute_image_quality(
        rgb_image=rgb_image,
        skin_brightness_l=skin_l,
        yaw_ratio=face.yaw_ratio,
        roll_deg=face.roll_deg,
    )
    if q.get("photo_lighting") == "warm_indoor":
        photo_quality["warnings"].append("Self-reported warm indoor lighting may push photo undertone warmer.")
    elif q.get("photo_lighting") == "cool_fluorescent":
        photo_quality["warnings"].append("Self-reported cool/fluorescent lighting may push photo undertone cooler.")
    elif q.get("photo_lighting") == "filter_or_makeup":
        photo_quality["warnings"].append("Self-reported filters or makeup can significantly skew sampled skin colors.")
    if q.get("wearing_makeup") == "yes":
        photo_quality["warnings"].append("Makeup reported on the face — lip, cheek, and foundation tones may skew readings.")

    # --- Label estimates (re-check uncertainty if image quality is low) ---
    low_q = not photo_quality.get("suitable_for_color", True)
    undertone_label = _classify_undertone(final_temp, olive_score, low_quality=low_q)
    depth_label = _classify_depth(final_depth)
    chroma_label = _classify_chroma(final_chroma)
    contrast_label = _classify_contrast(final_contrast)
    # --- Score all 12 seasons (enriched with Season_Palette_Reference Excel sheet) ---
    active_profiles = get_enriched_season_profiles()
    ranked_scores = [
        _score_season(
            user_temp=final_temp,
            user_depth=final_depth,
            user_chroma=final_chroma,
            user_contrast=final_contrast,
            olive_score=olive_score,
            season=season,
        )
        for season in active_profiles
    ]
    ranked_scores.sort(key=lambda item: item["total_score"], reverse=True)

    top_entry = ranked_scores[0]
    alt_entries = ranked_scores[1:3]

    top_season = next(s for s in active_profiles if s["id"] == top_entry["id"])
    alternatives = []
    for alt in alt_entries:
        alt_season = next(s for s in active_profiles if s["id"] == alt["id"])
        gap = round(top_entry["total_score"] - alt["total_score"], 1)
        alternatives.append({
            "id": alt_season["id"],
            "name": alt_season["name"],
            "family": alt_season["family"],
            "tagline": alt_season["tagline"],
            "score": alt["total_score"],
            "score_gap": gap,
            "breakdown": alt["breakdown"],
            "match_notes": alt["match_notes"],
            "sample_swatches": alt_season["palette"][:5],
            "reference_swatches": alt_season.get("reference_swatches", [])[:6],
            "why_close": (
                f"Only {gap} pts behind {top_season['name']}—worth draping "
                f"side-by-side in natural daylight."
            ),
        })

    # --- Photo quality diagnostics ---
    photo_quality = _check_photo_quality(rgb_image, landmarks, skin_summary, q)

    # --- Human-readable explanations ---
    explanations = {
        "undertone": (
            f"Estimated as {undertone_label} (temperature axis {final_temp:+.2f}, "
            f"skin LAB b*={skin_b:.1f}, a*={skin_a:.1f}, olive signal {round(olive_score * 100)}%). "
            + (
                f"Refined with: {', '.join(temp_q_notes)}."
                if temp_q_notes
                else "Derived from photo region colors only; completing the questionnaire can improve balance."
            )
        ),
        "depth": (
            f"Estimated as {depth_label} (depth score {round(final_depth * 100)}/100; "
            f"skin L*={skin_l:.1f}, ITA°={ita_angle:.1f}, hair/brow L*={hair_l:.1f}). "
            + (
                f"Refined with: {', '.join(depth_q_notes)}."
                if depth_q_notes
                else "Estimated from combined skin, brow/hairline, and iris brightness."
            )
        ),
        "chroma": (
            f"Estimated as {chroma_label} (clarity score {round(final_chroma * 100)}/100; "
            f"skin chroma C*={skin_chroma:.1f}). "
            + (
                f"Refined with: {', '.join(chroma_q_notes)}."
                if chroma_q_notes
                else "Estimated from region saturation and overall facial clarity."
            )
        ),
        "contrast": (
            f"Estimated as {contrast_label} (contrast score {round(final_contrast * 100)}/100; "
            f"luminance gap {round(l_gap_hair, 1)} L* units). "
            + (
                f"Refined with: {', '.join(contrast_q_notes)}."
                if contrast_q_notes
                else "Measured between your sampled skin brightness and darker brow/hair/iris regions."
            )
        ),
        "season": (
            f"{top_season['name']} ranked #1 with {top_entry['total_score']}/100 "
            f"using weighted matching (Undertone 35%, Depth 25%, Chroma 20%, Contrast 20%). "
            f"{top_season['why_it_works']}"
        ),
    }

    questionnaire_influence = {
        "used_answers": bool(temp_q_notes or depth_q_notes or chroma_q_notes or contrast_q_notes or olive_notes),
        "photo_temp_weight_pct": round(photo_temp_weight * 100),
        "undertone_inputs": temp_q_notes,
        "olive_inputs": olive_notes,
        "depth_inputs": depth_q_notes,
        "chroma_inputs": chroma_q_notes,
        "contrast_inputs": contrast_q_notes,
    }

    return {
        "message": "Personal color analysis completed",
        "method": "Rule-based heuristic scoring (MediaPipe FaceMesh + OpenCV CIE LAB + optional questionnaire)",
        "disclaimer": (
            "Photo-based color analysis is an approximate, rule-based estimate—"
            "not a trained AI model or professional in-person draping. Results "
            "can be affected by indoor lighting, camera white balance, beauty filters, "
            "and makeup. Always test colors near your face in natural daylight."
        ),
        "extracted_features": {
            "undertone": undertone_label,
            "seasonal_family": top_season["family"],
            "subseason": top_season["name"],
            "depth": depth_label,
            "chroma": chroma_label,
            "contrast": contrast_label,
            "metrics": {
                "temperature_axis": round(final_temp, 2),
                "photo_raw_temperature": round(photo_temp, 2),
                "olive_signal_pct": round(olive_score * 100),
                "depth_score_100": round(final_depth * 100),
                "chroma_score_100": round(final_chroma * 100),
                "contrast_score_100": round(final_contrast * 100),
                "skin_ita_angle": round(ita_angle, 1),
            },
        },
        "top_season": {
            **top_season,
            "score": top_entry["total_score"],
            "breakdown": top_entry["breakdown"],
            "match_notes": top_entry["match_notes"],
        },
        "palette_status": top_season.get("palette_status", "Illustrative palette"),
        "palette_source": top_season.get("palette_source", ""),
        "is_illustrative": True,
        "alternatives": alternatives,
        "all_scores": ranked_scores,
        "scoring_weights": {
            "undertone": 35,
            "depth": 25,
            "chroma": 20,
            "contrast": 20,
        },
        "sampled_regions": {
            "combined_skin": skin_summary,
            "regions": list(sampled_regions.values()),
        },
        "overlay_regions": overlay_regions,
        "explanations": explanations,
        "questionnaire_influence": questionnaire_influence,
        "photo_quality": photo_quality,
    }


def analyze_color_from_attributes(
    *,
    undertone: str | None = None,
    skin_depth: str | None = None,
    contrast_level: str | None = None,
    chroma: str | None = None,
    hair_color: str | None = None,
    eye_color: str | None = None,
    vein_color: str | None = None,
    jewelry_pref: str | None = None,
    best_clothing_temp: str | None = None,
) -> dict[str, Any]:
    """
    Transparent rule-based 12-season estimator from user-provided attributes
    (no photo required). Uses the exact same scoring formula and Excel
    Season_Palette_Reference sheet as analyze_personal_color.
    """
    temp_vals: list[tuple[str, float, float]] = []
    olive_score = 0.0

    u_low = (undertone or "").strip().lower()
    if "olive" in u_low:
        olive_score = 0.85
        temp_vals.append(("Undertone input (olive/neutral)", 0.05, 0.7))
    elif "warm-neutral" in u_low or "neutral-warm" in u_low:
        temp_vals.append(("Undertone input (warm-neutral)", 0.42, 0.9))
    elif "cool-neutral" in u_low or "neutral-cool" in u_low:
        temp_vals.append(("Undertone input (cool-neutral)", -0.42, 0.9))
    elif "warm" in u_low:
        temp_vals.append(("Undertone input (warm)", 0.82, 1.0))
    elif "cool" in u_low:
        temp_vals.append(("Undertone input (cool)", -0.82, 1.0))
    elif "neutral" in u_low:
        temp_vals.append(("Undertone input (neutral)", 0.0, 0.9))

    if (v := VEIN_TO_TEMP.get((vein_color or "").lower())) is not None:
        temp_vals.append(("Vein color", v, 0.45))
    if (v := JEWELRY_TO_TEMP.get((jewelry_pref or "").lower())) is not None:
        temp_vals.append(("Jewelry preference", v, 0.55))
    if (v := CLOTHING_PREF_TO_TEMP.get((best_clothing_temp or "").lower())) is not None:
        temp_vals.append(("Clothing color feedback", v, 0.55))
    if (v := HAIR_TO_TEMP_HINT.get((hair_color or "").lower())) is not None:
        temp_vals.append(("Natural hair tone", v, 0.20))

    depth_vals: list[tuple[str, float]] = []
    d_low = (skin_depth or "").strip().lower()
    depth_map = {"fair": 0.14, "light": 0.26, "medium": 0.50, "tan": 0.66, "deep": 0.88}
    for k, dv in depth_map.items():
        if k in d_low:
            depth_vals.append(("Skin depth", dv))
            break
    if (hv := HAIR_TO_DEPTH.get((hair_color or "").lower())) is not None:
        depth_vals.append(("Natural hair depth", hv))
    if (ev := EYE_TO_DEPTH.get((eye_color or "").lower())) is not None:
        depth_vals.append(("Eye depth", ev))

    c_low = (contrast_level or "").strip().lower()
    contrast_map = {"low": 0.24, "medium": 0.52, "high": 0.84}
    final_contrast = next((v for k, v in contrast_map.items() if k in c_low), 0.50)

    ch_low = (chroma or "").strip().lower()
    if "bright" in ch_low or "clear" in ch_low or "high" in ch_low:
        final_chroma = 0.84
    elif "soft" in ch_low or "muted" in ch_low or "low" in ch_low:
        final_chroma = 0.20
    else:
        final_chroma = 0.50

    if not temp_vals and not depth_vals and not c_low and not ch_low:
        raise ValueError(
            "Provide at least one attribute (undertone, skin depth, contrast, "
            "chroma, hair color, eye color, or jewelry preference) to run color analysis."
        )

    final_temp = (
        sum(val * w for _, val, w in temp_vals) / sum(w for _, _, w in temp_vals)
        if temp_vals
        else 0.0
    )
    final_depth = (
        sum(val for _, val in depth_vals) / len(depth_vals)
        if depth_vals
        else 0.50
    )

    undertone_label = _classify_undertone(final_temp, olive_score)
    depth_label = _classify_depth(final_depth)
    chroma_label = _classify_chroma(final_chroma)
    contrast_label = _classify_contrast(final_contrast)

    # --- Score all 12 seasons (enriched with Season_Palette_Reference Excel sheet) ---
    active_profiles = get_enriched_season_profiles()
    ranked_scores = [
        _score_season(
            user_temp=final_temp,
            user_depth=final_depth,
            user_chroma=final_chroma,
            user_contrast=final_contrast,
            olive_score=olive_score,
            season=season,
        )
        for season in active_profiles
    ]
    ranked_scores.sort(key=lambda item: item["total_score"], reverse=True)

    top_entry = ranked_scores[0]
    top_season = next(s for s in active_profiles if s["id"] == top_entry["id"])

    alternatives = []
    for alt in ranked_scores[1:3]:
        alt_season = next(s for s in active_profiles if s["id"] == alt["id"])
        gap = round(top_entry["total_score"] - alt["total_score"], 1)
        alternatives.append({
            "id": alt_season["id"],
            "name": alt_season["name"],
            "family": alt_season["family"],
            "tagline": alt_season["tagline"],
            "score": alt["total_score"],
            "score_gap": gap,
            "breakdown": alt["breakdown"],
            "match_notes": alt["match_notes"],
            "sample_swatches": alt_season["palette"][:5],
            "reference_swatches": alt_season.get("reference_swatches", [])[:6],
            "why_close": f"Only {gap} pts behind {top_season['name']} based on your provided cues.",
        })

    return {
        "message": "Attribute-based personal color analysis completed",
        "method": "Rule-based heuristic scoring (user attributes + Season_Palette_Reference sheet)",
        "disclaimer": (
            "This is an illustrative, rule-based estimate from self-reported "
            "attributes—not a trained AI model or professional in-person draping."
        ),
        "extracted_features": {
            "undertone": undertone_label,
            "seasonal_family": top_season["family"],
            "subseason": top_season["name"],
            "depth": depth_label,
            "chroma": chroma_label,
            "contrast": contrast_label,
            "metrics": {
                "temperature_axis": round(final_temp, 2),
                "olive_signal_pct": round(olive_score * 100),
                "depth_score_100": round(final_depth * 100),
                "chroma_score_100": round(final_chroma * 100),
                "contrast_score_100": round(final_contrast * 100),
            },
        },
        "top_season": {
            **top_season,
            "score": top_entry["total_score"],
            "breakdown": top_entry["breakdown"],
            "match_notes": top_entry["match_notes"],
        },
        "palette_status": top_season.get("palette_status", "Illustrative palette"),
        "palette_source": top_season.get("palette_source", ""),
        "is_illustrative": True,
        "alternatives": alternatives,
        "all_scores": ranked_scores,
        "scoring_weights": {"undertone": 35, "depth": 25, "chroma": 20, "contrast": 20},
        "explanations": {
            "undertone": f"Estimated as {undertone_label} from: {', '.join(lbl for lbl, _, _ in temp_vals) or 'neutral default'}.",
            "depth": f"Estimated as {depth_label} from: {', '.join(lbl for lbl, _ in depth_vals) or 'medium default'}.",
            "chroma": f"Estimated as {chroma_label} from provided clarity preference.",
            "contrast": f"Estimated as {contrast_label} from provided contrast preference.",
            "season": f"{top_season['name']} ranked #1 ({top_entry['total_score']}/100) using transparent weighted scoring.",
        },
    }
