"""
Reusable Facial Geometry Calculation Engine (roll-corrected 478 landmarks).

Implements transparent, mathematically documented calculations inspired by
editorial facial geometry methodology:
A. Face Shape Detector (6 templates: Oval, Round, Square, Heart, Diamond, Oblong)
B. Facial Symmetry Analysis (midline mirroring across 6 facial regions)
C. Canthal Tilt Analysis (atan2 inner-to-outer eye corner angle, roll-corrected)
D. Facial Proportion Calculator (5 LooksLab-inspired ratios vs 1.618 educational ref)
E. Optional Experimental Geometric Balance Summary (non-validated, styling-focused)

Important integrity note:
- Uses normalized ratios, NOT raw pixel scores.
- Percentages are template similarity shares or geometric measurements, NOT
  validated probabilities of beauty or attractiveness.
- Hairline-based golden-ratio facial length is intentionally NOT fabricated
  because MediaPipe's top forehead landmark (10) is not a guaranteed hairline.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from face_landmarks import DetectedFace, norm_point

PHI = 1.618

# ---------------------------------------------------------------------------
# A. Face shape reference templates (normalized ratios)
# ---------------------------------------------------------------------------
FACE_SHAPE_TEMPLATES: dict[str, dict[str, Any]] = {
    "Oval": {
        "ratios": {"length_to_cheek": 1.38, "forehead_to_cheek": 0.86, "jaw_to_cheek": 0.78, "forehead_to_jaw": 1.10},
        "description": "Balanced length slightly greater than cheekbone width, with gently tapered jaw.",
        "styling_focus": "Versatile frame — most partings, layers, and necklines work effortlessly.",
    },
    "Round": {
        "ratios": {"length_to_cheek": 1.12, "forehead_to_cheek": 0.87, "jaw_to_cheek": 0.84, "forehead_to_jaw": 1.04},
        "description": "Similar length and cheekbone width with soft, curved forehead and jaw lines.",
        "styling_focus": "Soft elongation through layers, side parts, or V/open necklines.",
    },
    "Square": {
        "ratios": {"length_to_cheek": 1.18, "forehead_to_cheek": 0.93, "jaw_to_cheek": 0.92, "forehead_to_jaw": 1.01},
        "description": "Balanced length and width with a stronger, nearly equal forehead and jaw width.",
        "styling_focus": "Soft waves, face-framing wisps, and curved scoop or wrap necklines.",
    },
    "Heart": {
        "ratios": {"length_to_cheek": 1.32, "forehead_to_cheek": 0.96, "jaw_to_cheek": 0.67, "forehead_to_jaw": 1.43},
        "description": "Wider forehead and cheekbones tapering noticeably toward a narrower chin.",
        "styling_focus": "Volume near the chin/jawline (waves, lobs, side-swept bangs) creates balance.",
    },
    "Diamond": {
        "ratios": {"length_to_cheek": 1.36, "forehead_to_cheek": 0.74, "jaw_to_cheek": 0.70, "forehead_to_jaw": 1.06},
        "description": "Cheekbones are the widest point, with both forehead and jawline tapering gracefully.",
        "styling_focus": "Open forehead styles, soft volume around temples, and delicate earrings.",
    },
    "Oblong": {
        "ratios": {"length_to_cheek": 1.58, "forehead_to_cheek": 0.89, "jaw_to_cheek": 0.84, "forehead_to_jaw": 1.06},
        "description": "Noticeably greater vertical length relative to width across forehead, cheeks, and jaw.",
        "styling_focus": "Horizontal framing (curtain bangs, waves, boat or crew necklines) adds width.",
    },
}

# Paired landmark indices for symmetry (viewer-left, viewer-right)
SYMMETRY_REGIONS: list[dict[str, Any]] = [
    {
        "id": "eyebrows",
        "label": "Eyebrows",
        "pairs": [(70, 300), (105, 334), (107, 336)],
    },
    {
        "id": "eyes",
        "label": "Eyes",
        "pairs": [(33, 263), (133, 362), (159, 386), (145, 374)],
    },
    {
        "id": "nose",
        "label": "Nose",
        "pairs": [(129, 358), (98, 327)],
    },
    {
        "id": "mouth",
        "label": "Mouth",
        "pairs": [(61, 291), (40, 270), (91, 321)],
    },
    {
        "id": "cheeks",
        "label": "Cheeks",
        "pairs": [(234, 454), (123, 352), (205, 425)],
    },
    {
        "id": "jaw_chin",
        "label": "Jaw & Chin",
        "pairs": [(172, 397), (148, 377), (136, 365)],
    },
]

# Central anchor points for facial midline estimation
MIDLINE_ANCHORS = [10, 9, 168, 6, 1, 2, 164, 0, 17, 199, 152]

CANTHAL_UNCERTAINTY_DEG = 2.0


def _dist(pts: np.ndarray, a: int, b: int) -> float:
    return float(np.linalg.norm(pts[a] - pts[b]))


def _pct_diff(actual: float, ref: float) -> float:
    if ref == 0:
        return 0.0
    return round(((actual - ref) / ref) * 100.0, 1)


def _ratio_confidence(face: DetectedFace) -> str:
    if face.yaw_ratio > 0.20:
        return "Low (strong head turn)"
    if face.yaw_ratio > 0.12 or abs(face.roll_deg) > 12.0:
        return "Moderate"
    return "Good (estimate)"


# ---------------------------------------------------------------------------
# A. Face Shape Detector
# ---------------------------------------------------------------------------

def analyze_face_shape(face: DetectedFace) -> dict[str, Any]:
    pts = face.points_leveled
    # Landmark measurements on roll-corrected face
    face_length = _dist(pts, 10, 152)         # Upper forehead (approx) to chin tip
    cheek_width = _dist(pts, 234, 454)        # Zygomatic cheekbone width
    forehead_width = _dist(pts, 103, 332)     # Forehead span
    jaw_width = _dist(pts, 172, 397)          # Bigonial jaw width

    if face_length <= 1e-3 or cheek_width <= 1e-3:
        raise ValueError("Could not measure face width and length reliably.")

    ratios = {
        "length_to_cheek": round(face_length / cheek_width, 3),
        "forehead_to_cheek": round(forehead_width / cheek_width, 3),
        "jaw_to_cheek": round(jaw_width / cheek_width, 3),
        "forehead_to_jaw": round(forehead_width / max(jaw_width, 1e-3), 3),
    }

    # Softmax-like inverse-distance similarity shares across 6 templates
    weights = {
        "length_to_cheek": 1.35,
        "forehead_to_cheek": 1.0,
        "jaw_to_cheek": 1.25,
        "forehead_to_jaw": 0.9,
    }
    raw_scores: dict[str, float] = {}
    for shape, tmpl in FACE_SHAPE_TEMPLATES.items():
        tr = tmpl["ratios"]
        sq_dist = sum(weights[k] * ((ratios[k] - tr[k]) ** 2) for k in weights)
        raw_scores[shape] = math.exp(-sq_dist / 0.055)

    total_exp = sum(raw_scores.values()) or 1.0
    distribution = sorted(
        [
            {
                "shape": shape,
                "similarity_share_pct": round(100.0 * val / total_exp, 1),
                "description": FACE_SHAPE_TEMPLATES[shape]["description"],
                "styling_focus": FACE_SHAPE_TEMPLATES[shape]["styling_focus"],
            }
            for shape, val in raw_scores.items()
        ],
        key=lambda item: item["similarity_share_pct"],
        reverse=True,
    )

    top = distribution[0]
    runner_up = distribution[1]
    gap = round(top["similarity_share_pct"] - runner_up["similarity_share_pct"], 1)
    confidence = _ratio_confidence(face)
    if gap < 7.0 and confidence.startswith("Good"):
        confidence = "Moderate (close runner-up)"

    return {
        "primary_shape": top["shape"],
        "runner_up_shape": runner_up["shape"],
        "primary_share_pct": top["similarity_share_pct"],
        "runner_up_share_pct": runner_up["similarity_share_pct"],
        "similarity_distribution": distribution,
        "confidence": confidence,
        "normalized_ratios": ratios,
        "measured_pixels": {
            "face_length": round(face_length, 1),
            "cheekbone_width": round(cheek_width, 1),
            "forehead_width": round(forehead_width, 1),
            "jaw_width": round(jaw_width, 1),
        },
        "explanation": (
            f"Normalized proportions sit closest to the {top['shape']} template "
            f"({top['similarity_share_pct']}% similarity share), with {runner_up['shape']} "
            f"as the closest runner-up ({runner_up['similarity_share_pct']}%). "
            f"{top['styling_focus']}"
        ),
        "note": (
            "Percentages are template similarity shares summing to 100%, NOT "
            "probabilities that a stylist will classify your face the same way. "
            "MediaPipe landmark 10 approximates upper forehead rather than exact hairline."
        ),
        "overlay": {
            "length_line": [norm_point(face, 10), norm_point(face, 152)],
            "forehead_line": [norm_point(face, 103), norm_point(face, 332)],
            "cheek_line": [norm_point(face, 234), norm_point(face, 454)],
            "jaw_line": [norm_point(face, 172), norm_point(face, 397)],
        },
        "calculation": {
            "metric": "Face Shape Template Ratios",
            "inputs": "Landmarks #10–#152 (length), #234–#454 (cheeks), #103–#332 (forehead), #172–#397 (jaw)",
            "formula": "Normalized ratios = each span ÷ Cheekbone Width; compared via inverse-distance similarity shares",
            "steps": [
                f"Length / Cheekbone = {face_length:.1f} / {cheek_width:.1f} = {ratios['length_to_cheek']}",
                f"Forehead / Cheekbone = {forehead_width:.1f} / {cheek_width:.1f} = {ratios['forehead_to_cheek']}",
                f"Jaw / Cheekbone = {jaw_width:.1f} / {cheek_width:.1f} = {ratios['jaw_to_cheek']}",
                f"Forehead / Jaw = {forehead_width:.1f} / {jaw_width:.1f} = {ratios['forehead_to_jaw']}",
            ],
            "reference": f"Closest template ({top['shape']}): L/C {FACE_SHAPE_TEMPLATES[top['shape']]['ratios']['length_to_cheek']}, F/C {FACE_SHAPE_TEMPLATES[top['shape']]['ratios']['forehead_to_cheek']}, J/C {FACE_SHAPE_TEMPLATES[top['shape']]['ratios']['jaw_to_cheek']}",
            "limitations": "Camera focal length (wide selfies), head pitch, and hair covering forehead/jaw shift measured ratios.",
        },
    }


# ---------------------------------------------------------------------------
# B. Facial Symmetry Analysis
# ---------------------------------------------------------------------------

def analyze_symmetry(face: DetectedFace) -> dict[str, Any]:
    pts = face.points_leveled
    # Estimate vertical midline X from median of central anchors
    mid_xs = [float(pts[idx][0]) for idx in MIDLINE_ANCHORS]
    midline_x = float(np.median(mid_xs))

    cheek_width = max(_dist(pts, 234, 454), 1.0)
    face_length = max(_dist(pts, 10, 152), 1.0)

    region_results: list[dict[str, Any]] = []
    overlay_pairs: list[dict[str, Any]] = []

    all_errors: list[float] = []
    for region in SYMMETRY_REGIONS:
        pair_errors = []
        pair_lr_diffs = []
        for left_idx, right_idx in region["pairs"]:
            lp = pts[left_idx]
            rp = pts[right_idx]
            # Mirror left point across midline
            mirrored_x = 2.0 * midline_x - lp[0]
            dx_err = abs(mirrored_x - rp[0]) / cheek_width
            dy_err = abs(lp[1] - rp[1]) / face_length
            combined = math.hypot(dx_err, dy_err)
            pair_errors.append(combined)
            pair_lr_diffs.append({
                "left_dist_norm": round(abs(lp[0] - midline_x) / cheek_width, 3),
                "right_dist_norm": round(abs(rp[0] - midline_x) / cheek_width, 3),
                "vertical_diff_pct": round(dy_err * 100.0, 2),
                "horizontal_diff_pct": round(dx_err * 100.0, 2),
            })
            overlay_pairs.append({
                "region": region["id"],
                "left": norm_point(face, left_idx),
                "right": norm_point(face, right_idx),
            })

        mean_err = float(np.mean(pair_errors))
        all_errors.append(mean_err)
        # Convert normalized mismatch error to 0..100 geometric symmetry index
        score = round(max(0.0, min(100.0, (1.0 - mean_err / 0.14) * 100.0)), 1)
        avg_h_diff = round(float(np.mean([d["horizontal_diff_pct"] for d in pair_lr_diffs])), 2)
        avg_v_diff = round(float(np.mean([d["vertical_diff_pct"] for d in pair_lr_diffs])), 2)

        region_results.append({
            "id": region["id"],
            "label": region["label"],
            "symmetry_score": score,
            "horizontal_mismatch_pct": avg_h_diff,
            "vertical_mismatch_pct": avg_v_diff,
            "pairs_compared": len(region["pairs"]),
            "note": (
                "Closely aligned across the midline."
                if score >= 88
                else "Gentle natural left-right variation (completely normal)."
                if score >= 74
                else "More noticeable variation — check lighting and head yaw first."
            ),
        })

    overall_score = round(float(np.mean([r["symmetry_score"] for r in region_results])), 1)
    confidence = _ratio_confidence(face)

    # Convert midline to normalized coords for overlay rendering
    top_y = float(min(pts[10][1], pts[152][1]))
    bot_y = float(max(pts[10][1], pts[152][1]))
    mid_norm_x = round(float(np.clip(midline_x / max(face.width, 1), 0.0, 1.0)), 4)

    return {
        "overall_score": overall_score,
        "confidence": confidence,
        "regions": region_results,
        "midline_x_norm": mid_norm_x,
        "overlay": {
            "midline": [
                [mid_norm_x, round(max(0.0, top_y / max(face.height, 1) - 0.04), 4)],
                [mid_norm_x, round(min(1.0, bot_y / max(face.height, 1) + 0.04), 4)],
            ],
            "pairs": overlay_pairs,
        },
        "explanation": (
            f"Overall roll-corrected bilateral symmetry estimate is {overall_score}/100 "
            f"across 6 facial regions. Natural human faces are subtly asymmetric — "
            f"expression, camera angle, and side lighting routinely shift readings."
        ),
        "calculation": {
            "metric": "Bilateral Facial Symmetry Index",
            "inputs": "17 paired landmarks across eyebrows, eyes, nose, mouth, cheeks, and jaw/chin",
            "formula": "Mirror left landmark across midline: x_mirror = 2·x_mid − x_left; error = √((Δx / W_face)² + (Δy / H_face)²)",
            "steps": [
                f"Head roll corrected by {face.roll_deg:+.2f}° around eye center",
                f"Midline x estimated from median of {len(MIDLINE_ANCHORS)} central landmarks (x = {midline_x:.1f} px)",
                f"Overall symmetry = mean across 6 region indices = {overall_score}/100",
            ],
            "reference": "100 = exact geometric mirror (virtually never seen in natural faces)",
            "limitations": "Slight smiles, head turn (yaw), lens distortion, and uneven shadows strongly lower apparent symmetry.",
        },
    }


# ---------------------------------------------------------------------------
# C. Canthal Tilt Analysis (roll-corrected atan2)
# ---------------------------------------------------------------------------

def _classify_canthal(angle_deg: float) -> str:
    if angle_deg > CANTHAL_UNCERTAINTY_DEG:
        return "Positive (upward)"
    if angle_deg < -CANTHAL_UNCERTAINTY_DEG:
        return "Negative (downward)"
    return "Neutral (within ±2°)"


def analyze_canthal_tilt(face: DetectedFace) -> dict[str, Any]:
    pts = face.points_leveled

    # Viewer-left eye (subject's right eye): inner = 133, outer = 33
    # Viewer-right eye (subject's left eye): inner = 362, outer = 263
    l_in, l_out = pts[133], pts[33]
    r_in, r_out = pts[362], pts[263]

    # Note image Y increases downward; positive tilt = outer corner HIGHER than inner (smaller Y).
    # Use horizontal magnitude |dx| so both eyes share the exact same sign convention!
    l_dx = abs(float(l_out[0] - l_in[0]))
    l_dy = float(l_in[1] - l_out[1])  # positive when outer corner is higher
    left_angle = math.degrees(math.atan2(l_dy, max(l_dx, 1e-3)))

    r_dx = abs(float(r_out[0] - r_in[0]))
    r_dy = float(r_in[1] - r_out[1])  # positive when outer corner is higher
    right_angle = math.degrees(math.atan2(r_dy, max(r_dx, 1e-3)))

    avg_angle = (left_angle + right_angle) / 2.0
    classification = _classify_canthal(avg_angle)
    confidence = _ratio_confidence(face)

    return {
        "left_eye_deg": round(left_angle, 2),
        "right_eye_deg": round(right_angle, 2),
        "average_deg": round(avg_angle, 2),
        "left_classification": _classify_canthal(left_angle),
        "right_classification": _classify_canthal(right_angle),
        "classification": classification,
        "uncertainty_band_deg": CANTHAL_UNCERTAINTY_DEG,
        "roll_correction_applied_deg": face.roll_deg,
        "confidence": confidence,
        "overlay": {
            "left_line": [norm_point(face, 133), norm_point(face, 33)],
            "right_line": [norm_point(face, 362), norm_point(face, 263)],
        },
        "explanation": (
            f"After correcting {face.roll_deg:+.2f}° of head roll, the average angle from "
            f"inner to outer eye corner is {avg_angle:+.2f}° ({classification}). "
            f"Values within ±{CANTHAL_UNCERTAINTY_DEG:.1f}° are grouped as Neutral because "
            f"tiny landmark shifts or camera pitch can easily move an angle by 1–2°."
        ),
        "calculation": {
            "metric": "Canthal Tilt (Roll-Corrected)",
            "inputs": "Viewer-left eye (#133 inner, #33 outer); Viewer-right eye (#362 inner, #263 outer)",
            "formula": "angle = atan2(inner_y − outer_y, |outer_x − inner_x|) × (180 / π)   [outer higher = +°]",
            "steps": [
                f"Head roll corrected by {face.roll_deg:+.2f}° using the iris/eye-center line",
                f"Left eye (viewer left): atan2({l_dy:+.2f}, {l_dx:.2f}) = {left_angle:+.2f}°",
                f"Right eye (viewer right): atan2({r_dy:+.2f}, {r_dx:.2f}) = {right_angle:+.2f}°",
                f"Average tilt: ({left_angle:+.2f} + {right_angle:+.2f}) / 2 = {avg_angle:+.2f}°",
            ],
            "reference": f"Neutral uncertainty band: −{CANTHAL_UNCERTAINTY_DEG:.1f}° to +{CANTHAL_UNCERTAINTY_DEG:.1f}°",
            "limitations": "Camera pitch (shooting from above/below), smiling/squinting, and hooded outer corners affect corner placement.",
        },
    }


# ---------------------------------------------------------------------------
# D. Facial Proportion Calculator (5 LooksLab-inspired ratios vs 1.618)
# ---------------------------------------------------------------------------

def _build_ratio_item(
    key: str,
    name: str,
    num_label: str,
    num_val: float,
    den_label: str,
    den_val: float,
    formula: str,
    landmarks_used: str,
    interpretation: str,
    reference: float = PHI,
) -> dict[str, Any]:
    actual = num_val / max(den_val, 1e-3)
    diff_pct = _pct_diff(actual, reference)
    return {
        "id": key,
        "name": name,
        "actual_ratio": round(actual, 3),
        "reference_ratio": reference,
        "difference_pct": diff_pct,
        "abs_difference_pct": round(abs(diff_pct), 1),
        "formula": formula,
        "landmarks_used": landmarks_used,
        "interpretation": interpretation,
        "calculation": {
            "metric": name,
            "inputs": f"{num_label}: {num_val:.1f} px | {den_label}: {den_val:.1f} px ({landmarks_used})",
            "formula": formula,
            "steps": [
                f"{num_label} = {num_val:.1f} px (roll-corrected)",
                f"{den_label} = {den_val:.1f} px (roll-corrected)",
                f"{num_val:.1f} / {den_val:.1f} = {actual:.3f}",
                f"Difference vs. {reference} educational ref: {diff_pct:+.1f}%",
            ],
            "reference": f"{reference} (classical golden-ratio reference, educational only)",
            "limitations": "Not a validated measure of attractiveness. Facial proportions vary naturally across individuals and ethnicities, and camera lens distortion changes vertical/horizontal ratios.",
        },
    }


def analyze_facial_proportions(face: DetectedFace) -> dict[str, Any]:
    pts = face.points_leveled

    # Vertical reference Y coordinates (roll-corrected)
    y_eyes = float((pts[133][1] + pts[362][1]) / 2.0)
    y_nose = float(pts[2][1])       # subnasale (base of nose)
    y_mouth = float((pts[13][1] + pts[14][1]) / 2.0)
    y_chin = float(pts[152][1])     # menton (bottom of chin)

    # Vertical segments
    a = max(y_nose - y_eyes, 1.0)    # eyes-to-nose vertical gap
    b = max(y_mouth - y_nose, 1.0)   # nose-to-mouth vertical gap
    c = max(y_chin - y_mouth, 1.0)   # mouth-to-chin vertical gap

    # Horizontal widths
    eye_span = max(_dist(pts, 33, 263), 1.0)   # outer eye corner to outer eye corner
    nose_width = max(_dist(pts, 129, 358), 1.0)
    mouth_width = max(_dist(pts, 61, 291), 1.0)

    ratios = [
        _build_ratio_item(
            "eyes_mouth_to_mouth_chin",
            "Eyes–Mouth / Mouth–Chin",
            "Eyes–Mouth (a + b)",
            a + b,
            "Mouth–Chin (c)",
            c,
            "(a + b) / c",
            "Eyes (#133/#362), Nose base (#2), Mouth center (#13/#14), Chin (#152)",
            "Compares the central facial span (eyes to lips) with lower-face chin height.",
        ),
        _build_ratio_item(
            "eyes_nose_to_nose_mouth",
            "Eyes–Nose / Nose–Mouth",
            "Eyes–Nose (a)",
            a,
            "Nose–Mouth (b)",
            b,
            "a / b",
            "Eyes (#133/#362), Nose base (#2), Mouth center (#13/#14)",
            "Compares mid-face nose vertical span against upper-lip philtrum height.",
        ),
        _build_ratio_item(
            "mouth_chin_to_nose_mouth",
            "Mouth–Chin / Nose–Mouth",
            "Mouth–Chin (c)",
            c,
            "Nose–Mouth (b)",
            b,
            "c / b",
            "Nose base (#2), Mouth center (#13/#14), Chin (#152)",
            "Compares chin vertical height relative to upper-lip/philtrum height.",
        ),
        _build_ratio_item(
            "mouth_to_nose_width",
            "Mouth Width / Nose Width",
            "Mouth Width",
            mouth_width,
            "Nose Width",
            nose_width,
            "Mouth Width / Nose Width",
            "Mouth corners (#61–#291), Nose wings (#129–#358)",
            "Describes the horizontal width of the mouth relative to the base of the nose.",
        ),
        _build_ratio_item(
            "eye_span_to_mouth_width",
            "Eye Span / Mouth Width",
            "Eye Span",
            eye_span,
            "Mouth Width",
            mouth_width,
            "Eye Span / Mouth Width",
            "Outer eye corners (#33–#263), Mouth corners (#61–#291)",
            "Describes outer eye-to-eye framing width relative to mouth width.",
        ),
    ]

    return {
        "reference_phi": PHI,
        "segments_pixels": {
            "a_eyes_to_nose": round(a, 1),
            "b_nose_to_mouth": round(b, 1),
            "c_mouth_to_chin": round(c, 1),
            "eye_span": round(eye_span, 1),
            "nose_width": round(nose_width, 1),
            "mouth_width": round(mouth_width, 1),
        },
        "ratios": ratios,
        "confidence": _ratio_confidence(face),
        "hairline_note": (
            "Hairline-based facial length golden ratio is intentionally omitted "
            "because a true hairline is not reliably detected by standard landmark meshes."
        ),
        "disclaimer": (
            "Comparison against 1.618 is provided purely as an educational geometry "
            "reference inspired by classical proportion studies — NOT as a validated "
            "measure of attractiveness."
        ),
        "overlay": {
            "eye_span_line": [norm_point(face, 33), norm_point(face, 263)],
            "nose_width_line": [norm_point(face, 129), norm_point(face, 358)],
            "mouth_width_line": [norm_point(face, 61), norm_point(face, 291)],
            "vertical_ticks": [
                norm_point(face, 168),
                norm_point(face, 2),
                norm_point(face, 13),
                norm_point(face, 152),
            ],
        },
    }


# ---------------------------------------------------------------------------
# E. Optional Experimental Geometric Balance Summary (responsible, non-ranking)
# ---------------------------------------------------------------------------

def build_experimental_balance_summary(
    symmetry: dict[str, Any],
    proportions: dict[str, Any],
    canthal: dict[str, Any],
) -> dict[str, Any]:
    """
    Optional, experimental summary of geometric consistency across symmetry
    and proportion measurements. Strictly avoids attractiveness rankings,
    forum tiers, insulting labels, or stereotypes.
    """
    avg_phi_dev = float(
        np.mean([min(r["abs_difference_pct"], 100.0) for r in proportions["ratios"]])
    )
    ratio_consistency = round(max(0.0, 100.0 - avg_phi_dev * 1.1), 1)
    sym_score = float(symmetry["overall_score"])
    tilt_abs = abs(float(canthal["average_deg"]))
    tilt_balance = round(max(0.0, 100.0 - abs(float(canthal["left_eye_deg"]) - float(canthal["right_eye_deg"])) * 8.0), 1)

    composite = round(sym_score * 0.45 + ratio_consistency * 0.35 + tilt_balance * 0.20, 1)

    return {
        "is_experimental": True,
        "label": "Experimental Geometric Balance Index",
        "score_100": composite,
        "components": {
            "bilateral_symmetry": sym_score,
            "proportion_phi_proximity": ratio_consistency,
            "left_right_tilt_balance": tilt_balance,
        },
        "formula": "0.45 × Symmetry + 0.35 × Proportion Consistency + 0.20 × Left/Right Tilt Balance",
        "interpretation": (
            "Reflects geometric alignment in this specific photo only. Diverse "
            "facial structures are equally stylish and expressive — this experimental "
            "index does NOT rate attractiveness or beauty."
        ),
        "limitations": (
            "Inspired only by transparent geometry transparency concepts (not forum PSL "
            "tiers). Sensitive to camera distance, lens distortion, lighting, and expression. "
            "Not scientifically validated."
        ),
    }


def analyze_full_geometry(face: DetectedFace) -> dict[str, Any]:
    """Run all modular facial geometry calculations on one roll-corrected face."""
    face_shape = analyze_face_shape(face)
    symmetry = analyze_symmetry(face)
    canthal_tilt = analyze_canthal_tilt(face)
    proportions = analyze_facial_proportions(face)
    experimental_balance = build_experimental_balance_summary(
        symmetry, proportions, canthal_tilt
    )

    return {
        "landmarks_detected": len(face.landmarks_raw),
        "roll_correction_deg": face.roll_deg,
        "yaw_ratio": face.yaw_ratio,
        "interocular_px": face.interocular_px,
        "face_shape": face_shape,
        "symmetry": symmetry,
        "canthal_tilt": canthal_tilt,
        "proportions": proportions,
        "experimental_balance": experimental_balance,
    }
