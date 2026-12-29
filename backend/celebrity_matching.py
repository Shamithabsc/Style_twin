"""
Celebrity reference matching engine.

Supports:
1. Legacy body-proportion matcher: match_celebrities(...) (kept for /match-celebrities)
2. Expanded multi-attribute matcher: match_celebrity_profiles(...) backed by
   celebrity_measurements_expanded_demo.xlsx via dataset_loader.py.

Data integrity rule:
- Original body measurement rows retain their provenance metadata
  (measurement_source, measurement_confidence).
- Added face shape, seasonal color, undertone, depth, contrast, chroma, hair,
  eye, and aesthetic attributes are SYNTHETIC DEMO PLACEHOLDERS and are
  explicitly flagged on every returned match.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from body_shape import predict_body_shape
from dataset_loader import (
    load_expanded_dataset,
    normalize_body_shape,
    normalize_face_shape,
    normalize_hair_color,
    normalize_hair_texture,
    normalize_level,
    normalize_season_family,
    normalize_season_subtype,
    normalize_skin_depth,
    normalize_undertone,
)

# Legacy CSV retained only for backwards compatibility with /match-celebrities
DATA_FILE = (
    Path(__file__).parent
    / "data"
    / "celebrity_measurements_processed.csv"
)

# Tolerances for converting proportion ratio differences into 0..1 similarity
RATIO_TOLERANCES = {
    "waist_to_hip_ratio": 0.12,
    "bust_to_hip_ratio": 0.12,
    "waist_to_bust_ratio": 0.12,
    "leg_to_height_ratio": 0.08,
    "torso_to_height_ratio": 0.08,
}

# Default configurable weights for the expanded multi-attribute matcher
DEFAULT_MATCH_WEIGHTS: dict[str, float] = {
    "body_shape": 18.0,
    "body_proportions": 24.0,
    "face_shape": 12.0,
    "season_family": 12.0,
    "undertone": 12.0,
    "skin_depth": 8.0,
    "contrast_chroma": 8.0,
    "hair": 6.0,
}

# Soft similarity tables for categorical attributes (symmetric)
BODY_SHAPE_SIM = {
    ("hourglass", "hourglass_soft"): 0.78,
    ("hourglass_soft", "apple"): 0.65,
    ("hourglass", "pear"): 0.45,
    ("hourglass", "inverted_triangle"): 0.45,
    ("rectangle", "hourglass_soft"): 0.35,
}

FACE_SHAPE_SIM = {
    ("oval", "heart"): 0.62,
    ("oval", "diamond"): 0.62,
    ("oval", "oblong"): 0.58,
    ("oval", "round"): 0.52,
    ("heart", "diamond"): 0.68,
    ("round", "square"): 0.52,
    ("square", "oblong"): 0.48,
}

SEASON_FAMILY_SIM = {
    ("spring", "autumn"): 0.52,   # both warm
    ("summer", "winter"): 0.52,   # both cool
    ("spring", "summer"): 0.32,   # light-adjacent
    ("autumn", "winter"): 0.32,   # deep-adjacent
    ("spring", "winter"): 0.25,   # bright-adjacent
    ("summer", "autumn"): 0.25,   # soft-adjacent
}

UNDERTONE_SIM = {
    ("warm", "warm_neutral"): 0.75,
    ("cool", "cool_neutral"): 0.75,
    ("warm_neutral", "cool_neutral"): 0.50,
    ("neutral", "warm_neutral"): 0.78,
    ("neutral", "cool_neutral"): 0.78,
    ("neutral", "warm"): 0.45,
    ("neutral", "cool"): 0.45,
    ("olive_neutral", "warm_neutral"): 0.75,
    ("olive_neutral", "cool_neutral"): 0.72,
    ("olive_neutral", "neutral"): 0.80,
    ("olive_neutral", "warm"): 0.42,
    ("olive_neutral", "cool"): 0.35,
}

SKIN_DEPTH_ORDER = {
    "fair": 0,
    "light": 1,
    "medium": 2,
    "tan": 3,
    "deep": 4,
}

LEVEL_ORDER = {
    "low": 0,
    "medium": 1,
    "high": 2,
}

HAIR_COLOR_ORDER = {
    "blonde": 0,
    "light_brown": 1,
    "medium_brown": 2,
    "dark_brown": 3,
    "black": 4,
}


def _pair_sim(a: str | None, b: str | None, table: dict[tuple[str, str], float]) -> float:
    if not a or not b:
        return 0.0
    if a == b:
        return 1.0
    return table.get((a, b), table.get((b, a), 0.0))


def _ordered_sim(a: str | None, b: str | None, order_map: dict[str, int], max_dist: float) -> float | None:
    if a not in order_map or b not in order_map:
        return None
    diff = abs(order_map[a] - order_map[b])
    return max(0.0, 1.0 - diff / max_dist)


def _compute_user_ratios(
    bust_cm: float | None = None,
    waist_cm: float | None = None,
    hips_cm: float | None = None,
    height_cm: float | None = None,
    inseam_cm: float | None = None,
    torso_length_cm: float | None = None,
) -> dict[str, float]:
    features: dict[str, float] = {}
    if waist_cm and hips_cm and waist_cm > 0 and hips_cm > 0:
        features["waist_to_hip_ratio"] = waist_cm / hips_cm
    if bust_cm and hips_cm and bust_cm > 0 and hips_cm > 0:
        features["bust_to_hip_ratio"] = bust_cm / hips_cm
    if waist_cm and bust_cm and waist_cm > 0 and bust_cm > 0:
        features["waist_to_bust_ratio"] = waist_cm / bust_cm
    if inseam_cm and height_cm and inseam_cm > 0 and height_cm > 0:
        features["leg_to_height_ratio"] = inseam_cm / height_cm
    if torso_length_cm and height_cm and torso_length_cm > 0 and height_cm > 0:
        features["torso_to_height_ratio"] = torso_length_cm / height_cm
    return features


def _sanitize_weights(custom_weights: dict[str, float] | None) -> dict[str, float]:
    weights = dict(DEFAULT_MATCH_WEIGHTS)
    if not custom_weights:
        return weights
    for key, val in custom_weights.items():
        if key in weights and isinstance(val, (int, float)) and val >= 0:
            weights[key] = float(val)
    return weights


def match_celebrity_profiles(
    *,
    bust_cm: float | None = None,
    waist_cm: float | None = None,
    hips_cm: float | None = None,
    height_cm: float | None = None,
    inseam_cm: float | None = None,
    torso_length_cm: float | None = None,
    body_shape: str | None = None,
    face_shape: str | None = None,
    seasonal_color_type: str | None = None,
    season_family: str | None = None,
    skin_undertone: str | None = None,
    skin_depth: str | None = None,
    contrast_level: str | None = None,
    chroma: str | None = None,
    hair_color: str | None = None,
    hair_texture: str | None = None,
    top_n: int = 6,
    custom_weights: dict[str, float] | None = None,
) -> dict[str, Any]:
    """
    Score and rank celebrity reference profiles from the expanded Excel dataset
    using configurable weights over ONLY the features actually provided by the
    user and present in each celebrity profile.
    """
    dataset = load_expanded_dataset()
    profiles = dataset["celebrity_profiles"]
    weights = _sanitize_weights(custom_weights)

    # Derive predicted body shape automatically when measurements are given
    predicted_shape_info = None
    effective_body_shape = body_shape
    if bust_cm and waist_cm and hips_cm:
        predicted_shape_info = predict_body_shape(
            bust_cm=bust_cm,
            waist_cm=waist_cm,
            hips_cm=hips_cm,
        )
        if not effective_body_shape:
            effective_body_shape = predicted_shape_info.get("body_shape")

    user_ratios = _compute_user_ratios(
        bust_cm=bust_cm,
        waist_cm=waist_cm,
        hips_cm=hips_cm,
        height_cm=height_cm,
        inseam_cm=inseam_cm,
        torso_length_cm=torso_length_cm,
    )

    norm_user = {
        "body_shape": normalize_body_shape(effective_body_shape),
        "face_shape": normalize_face_shape(face_shape),
        "season_subtype": normalize_season_subtype(seasonal_color_type),
        "season_family": normalize_season_family(
            season_family or seasonal_color_type
        ),
        "undertone": normalize_undertone(skin_undertone),
        "skin_depth": normalize_skin_depth(skin_depth),
        "contrast": normalize_level(contrast_level),
        "chroma": normalize_level(chroma),
        "hair_color": normalize_hair_color(hair_color),
        "hair_texture": normalize_hair_texture(hair_texture),
    }

    has_any_input = bool(user_ratios) or any(v is not None for v in norm_user.values())
    if not has_any_input:
        return {
            "predicted_body_shape": None,
            "body_shape_explanation": None,
            "weights_used": weights,
            "matches": [],
            "dataset_name": dataset["dataset_name"],
            "total_profiles_checked": len(profiles),
            "demo_disclaimer": dataset["demo_notice"],
            "note": (
                "No comparable user measurements or style attributes were provided. "
                "Enter measurements, run face analysis, or complete personal color analysis "
                "to generate reference matches."
            ),
        }

    total_possible_weight = sum(weights.values())
    results: list[dict[str, Any]] = []

    for profile in profiles:
        c_norm = profile["normalized"]
        c_ratios = profile["ratios"]

        weighted_sum = 0.0
        used_weight = 0.0
        compared_count = 0
        matching_attributes: list[str] = []
        partial_attributes: list[str] = []
        attribute_scores: dict[str, dict[str, Any]] = {}

        # 1. Body shape
        if weights["body_shape"] > 0 and norm_user["body_shape"] and c_norm["body_shape"]:
            sim = _pair_sim(norm_user["body_shape"], c_norm["body_shape"], BODY_SHAPE_SIM)
            weighted_sum += sim * weights["body_shape"]
            used_weight += weights["body_shape"]
            compared_count += 1
            attribute_scores["body_shape"] = {
                "score": round(sim * 100, 1),
                "weight": weights["body_shape"],
                "value": profile["body_shape_label"],
            }
            if sim >= 0.99:
                matching_attributes.append(f"Body shape ({profile['body_shape_label']})")
            elif sim >= 0.6:
                partial_attributes.append(f"Similar silhouette ({profile['body_shape_label']})")

        # 2. Body proportions (measurements)
        ratio_sims = []
        ratio_names = []
        for feat, tolerance in RATIO_TOLERANCES.items():
            if feat in user_ratios and c_ratios.get(feat) is not None:
                diff = abs(user_ratios[feat] - c_ratios[feat])
                ratio_sims.append(max(0.0, 1.0 - diff / tolerance))
                ratio_names.append(feat.replace("_", " "))
        if weights["body_proportions"] > 0 and ratio_sims:
            sim = sum(ratio_sims) / len(ratio_sims)
            weighted_sum += sim * weights["body_proportions"]
            used_weight += weights["body_proportions"]
            compared_count += 1
            attribute_scores["body_proportions"] = {
                "score": round(sim * 100, 1),
                "weight": weights["body_proportions"],
                "compared_ratios": len(ratio_sims),
            }
            if sim >= 0.72:
                matching_attributes.append(
                    f"Body proportions ({len(ratio_sims)} ratios aligned)"
                )
            elif sim >= 0.50:
                partial_attributes.append("Comparable waist/hip proportions")

        # 3. Face shape (demo attribute)
        if weights["face_shape"] > 0 and norm_user["face_shape"] and c_norm["face_shape"]:
            sim = _pair_sim(norm_user["face_shape"], c_norm["face_shape"], FACE_SHAPE_SIM)
            weighted_sum += sim * weights["face_shape"]
            used_weight += weights["face_shape"]
            compared_count += 1
            attribute_scores["face_shape"] = {
                "score": round(sim * 100, 1),
                "weight": weights["face_shape"],
                "value": profile["face_shape_demo"],
                "is_demo": True,
            }
            if sim >= 0.99:
                matching_attributes.append(f"Face shape: {profile['face_shape_demo']} (demo)")
            elif sim >= 0.55:
                partial_attributes.append(f"Related face geometry: {profile['face_shape_demo']} (demo)")

        # 4. Seasonal color family / subtype (demo attribute)
        if weights["season_family"] > 0 and norm_user["season_family"] and c_norm["season_family"]:
            if norm_user["season_subtype"] and norm_user["season_subtype"] == c_norm["season_subtype"]:
                sim = 1.0
                matching_attributes.append(f"Subseason: {profile['seasonal_color_type_demo']} (demo)")
            elif norm_user["season_family"] == c_norm["season_family"]:
                sim = 0.85
                matching_attributes.append(f"Season family: {profile['season_family_demo']} (demo)")
            else:
                sim = _pair_sim(
                    norm_user["season_family"],
                    c_norm["season_family"],
                    SEASON_FAMILY_SIM,
                )
                if sim >= 0.5:
                    partial_attributes.append(
                        f"Sister season family: {profile['season_family_demo']} (demo)"
                    )
            weighted_sum += sim * weights["season_family"]
            used_weight += weights["season_family"]
            compared_count += 1
            attribute_scores["season_family"] = {
                "score": round(sim * 100, 1),
                "weight": weights["season_family"],
                "value": profile["seasonal_color_type_demo"],
                "is_demo": True,
            }

        # 5. Skin undertone (demo attribute)
        if weights["undertone"] > 0 and norm_user["undertone"] and c_norm["undertone"]:
            sim = _pair_sim(norm_user["undertone"], c_norm["undertone"], UNDERTONE_SIM)
            weighted_sum += sim * weights["undertone"]
            used_weight += weights["undertone"]
            compared_count += 1
            attribute_scores["undertone"] = {
                "score": round(sim * 100, 1),
                "weight": weights["undertone"],
                "value": profile["skin_undertone_demo"],
                "is_demo": True,
            }
            if sim >= 0.75:
                matching_attributes.append(f"Undertone: {profile['skin_undertone_demo']} (demo)")

        # 6. Skin depth (demo attribute)
        if weights["skin_depth"] > 0 and norm_user["skin_depth"] and c_norm["skin_depth"]:
            sim = _ordered_sim(
                norm_user["skin_depth"],
                c_norm["skin_depth"],
                SKIN_DEPTH_ORDER,
                max_dist=4.0,
            )
            if sim is not None:
                weighted_sum += sim * weights["skin_depth"]
                used_weight += weights["skin_depth"]
                compared_count += 1
                attribute_scores["skin_depth"] = {
                    "score": round(sim * 100, 1),
                    "weight": weights["skin_depth"],
                    "value": profile["skin_depth_demo"],
                    "is_demo": True,
                }
                if sim >= 0.75:
                    matching_attributes.append(f"Skin depth: {profile['skin_depth_demo']} (demo)")

        # 7. Contrast & Chroma (demo attributes)
        cc_sims = []
        cc_labels = []
        if norm_user["contrast"] and c_norm["contrast"]:
            c_sim = _ordered_sim(norm_user["contrast"], c_norm["contrast"], LEVEL_ORDER, max_dist=2.0)
            if c_sim is not None:
                cc_sims.append(c_sim)
                if c_sim >= 0.99:
                    cc_labels.append(f"{profile['contrast_level_demo']} contrast")
        if norm_user["chroma"] and c_norm["chroma"]:
            ch_sim = _ordered_sim(norm_user["chroma"], c_norm["chroma"], LEVEL_ORDER, max_dist=2.0)
            if ch_sim is not None:
                cc_sims.append(ch_sim)
                if ch_sim >= 0.99:
                    cc_labels.append(f"{profile['chroma_demo']} chroma")
        if weights["contrast_chroma"] > 0 and cc_sims:
            sim = sum(cc_sims) / len(cc_sims)
            weighted_sum += sim * weights["contrast_chroma"]
            used_weight += weights["contrast_chroma"]
            compared_count += 1
            attribute_scores["contrast_chroma"] = {
                "score": round(sim * 100, 1),
                "weight": weights["contrast_chroma"],
                "value": f"{profile['contrast_level_demo']} / {profile['chroma_demo']}",
                "is_demo": True,
            }
            for label in cc_labels:
                matching_attributes.append(f"{label} (demo)")

        # 8. Hair characteristics (demo attributes)
        hair_sims = []
        if norm_user["hair_color"] and c_norm["hair_color"]:
            if norm_user["hair_color"] == c_norm["hair_color"]:
                hair_sims.append(1.0)
                matching_attributes.append(f"Hair color: {profile['hair_color_demo']} (demo)")
            else:
                hs = _ordered_sim(
                    norm_user["hair_color"],
                    c_norm["hair_color"],
                    HAIR_COLOR_ORDER,
                    max_dist=4.0,
                )
                if hs is not None:
                    hair_sims.append(hs)
        if norm_user["hair_texture"] and c_norm["hair_texture"]:
            if norm_user["hair_texture"] == c_norm["hair_texture"]:
                hair_sims.append(1.0)
                matching_attributes.append(f"Hair texture: {profile['hair_texture_demo']} (demo)")
            else:
                hair_sims.append(0.15)
        if weights["hair"] > 0 and hair_sims:
            sim = sum(hair_sims) / len(hair_sims)
            weighted_sum += sim * weights["hair"]
            used_weight += weights["hair"]
            compared_count += 1
            attribute_scores["hair"] = {
                "score": round(sim * 100, 1),
                "weight": weights["hair"],
                "value": f"{profile['hair_color_demo']} · {profile['hair_texture_demo']}",
                "is_demo": True,
            }

        if used_weight <= 0 or compared_count < 1:
            continue

        score = round(100.0 * weighted_sum / used_weight, 1)
        coverage_pct = (
            round(100.0 * used_weight / total_possible_weight, 1)
            if total_possible_weight > 0
            else 0.0
        )

        # Build human-readable explanation without claiming identity/lookalike
        if matching_attributes:
            explanation = (
                f"Recommended as a reference profile based on shared traits: "
                f"{', '.join(matching_attributes[:4])}."
            )
            if partial_attributes:
                explanation += f" Also shares {', '.join(partial_attributes[:2])}."
        elif partial_attributes:
            explanation = (
                f"Shares partial overlap on {', '.join(partial_attributes[:3])} "
                "across the currently available comparison inputs."
            )
        else:
            explanation = (
                "Included as the closest available reference profile under the "
                "current comparison weights; try adding measurements or color analysis "
                "for stronger differentiation."
            )

        results.append({
            "id": profile["id"],
            "name": profile["name"],
            "image_url": profile["image_url"],
            "similarity_score": score,
            "coverage_pct": coverage_pct,
            "compared_features": compared_count,
            "matching_attributes": matching_attributes,
            "partial_attributes": partial_attributes,
            "attribute_scores": attribute_scores,
            "explanation": explanation,
            # Preserved measurement metadata
            "height_cm": profile["height_cm"],
            "body_shape_label": profile["body_shape_label"],
            "measurement_source": profile["measurement_source"],
            "measurement_confidence": profile["measurement_confidence"],
            # Demo styling metadata (clearly labeled!)
            "face_shape_demo": profile["face_shape_demo"],
            "skin_undertone_demo": profile["skin_undertone_demo"],
            "skin_depth_demo": profile["skin_depth_demo"],
            "seasonal_color_type_demo": profile["seasonal_color_type_demo"],
            "season_family_demo": profile["season_family_demo"],
            "contrast_level_demo": profile["contrast_level_demo"],
            "chroma_demo": profile["chroma_demo"],
            "hair_color_demo": profile["hair_color_demo"],
            "hair_texture_demo": profile["hair_texture_demo"],
            "eye_color_demo": profile["eye_color_demo"],
            "jewelry_metal_demo": profile["jewelry_metal_demo"],
            "aesthetic_tags_demo": profile["aesthetic_tags_demo"],
            "palette_hexes_demo": profile["palette_hexes_demo"],
            "data_status": profile["data_status"],
            "demo_data_status": profile["demo_data_status"],
            "data_review_needed": profile["data_review_needed"],
            "is_synthetic_attributes": True,
        })

    results.sort(key=lambda item: item["similarity_score"], reverse=True)

    return {
        "predicted_body_shape": (
            predicted_shape_info["body_shape"]
            if predicted_shape_info
            else effective_body_shape
        ),
        "body_shape_explanation": (
            predicted_shape_info["message"] if predicted_shape_info else None
        ),
        "weights_used": weights,
        "compared_user_inputs": [
            key
            for key, val in {
                "body_proportions": bool(user_ratios),
                **norm_user,
            }.items()
            if val
        ],
        "matches": results[: max(1, min(top_n, 20))],
        "total_profiles_checked": len(profiles),
        "dataset_name": dataset["dataset_name"],
        "demo_disclaimer": dataset["demo_notice"],
        "note": (
            "Similarity scores are weighted prototype reference scores (0–100) "
            "computed only over available attributes—missing inputs are excluded "
            "rather than treated as matches. They do NOT indicate identical appearance "
            "or verified celebrity traits."
        ),
    }


# ---------------------------------------------------------------------------
# Legacy CSV-based matcher retained intact for /match-celebrities
# ---------------------------------------------------------------------------

def load_celebrity_data():
    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Celebrity dataset not found: {DATA_FILE}"
        )

    df = pd.read_csv(DATA_FILE)

    required = {
        "name",
        "height_cm",
        "bust_cm",
        "waist_cm",
        "hips_cm",
        "inseam_cm",
        "torso_length_cm",
    }

    missing = required - set(df.columns)

    if missing:
        raise ValueError(
            "Missing columns in celebrity dataset: "
            + ", ".join(sorted(missing))
        )

    for column in required - {"name"}:
        df[column] = pd.to_numeric(
            df[column], errors="coerce"
        )

    return df


def calculate_features(record):
    features = {}

    bust = record.get("bust_cm")
    waist = record.get("waist_cm")
    hips = record.get("hips_cm")
    height = record.get("height_cm")
    inseam = record.get("inseam_cm")
    torso = record.get("torso_length_cm")

    if pd.notna(waist) and pd.notna(hips) and waist > 0 and hips > 0:
        features["waist_to_hip_ratio"] = waist / hips

    if pd.notna(bust) and pd.notna(hips) and bust > 0 and hips > 0:
        features["bust_to_hip_ratio"] = bust / hips

    if pd.notna(waist) and pd.notna(bust) and waist > 0 and bust > 0:
        features["waist_to_bust_ratio"] = waist / bust

    if pd.notna(inseam) and pd.notna(height) and inseam > 0 and height > 0:
        features["leg_to_height_ratio"] = inseam / height

    if pd.notna(torso) and pd.notna(height) and torso > 0 and height > 0:
        features["torso_to_height_ratio"] = torso / height

    return features


def match_celebrities(
    bust_cm,
    waist_cm,
    hips_cm,
    height_cm=None,
    inseam_cm=None,
    torso_length_cm=None,
    top_n=5,
):
    prediction = predict_body_shape(
        bust_cm=bust_cm,
        waist_cm=waist_cm,
        hips_cm=hips_cm,
    )

    user_record = {
        "bust_cm": bust_cm,
        "waist_cm": waist_cm,
        "hips_cm": hips_cm,
        "height_cm": height_cm,
        "inseam_cm": inseam_cm,
        "torso_length_cm": torso_length_cm,
    }

    user_features = calculate_features(user_record)
    df = load_celebrity_data()

    results = []

    for _, row in df.iterrows():
        celebrity = row.to_dict()
        celebrity_features = calculate_features(celebrity)

        comparisons = []

        for feature, tolerance in RATIO_TOLERANCES.items():
            if feature not in user_features:
                continue

            if feature not in celebrity_features:
                continue

            difference = abs(
                user_features[feature]
                - celebrity_features[feature]
            )

            similarity = max(
                0.0,
                1.0 - difference / tolerance,
            )

            comparisons.append(similarity)

        if len(comparisons) < 2:
            continue

        score = round(
            100 * sum(comparisons) / len(comparisons), 1
        )

        results.append({
            "name": str(celebrity["name"]),
            "body_shape_label": (
                str(celebrity.get("body_shape_label"))
                if pd.notna(celebrity.get("body_shape_label"))
                else None
            ),
            "similarity_score": score,
            "compared_features": len(comparisons),
            "height_cm": (
                float(celebrity["height_cm"])
                if pd.notna(celebrity.get("height_cm"))
                else None
            ),
            "measurement_source": (
                str(celebrity.get("measurement_source"))
                if pd.notna(celebrity.get("measurement_source"))
                else None
            ),
        })

    results.sort(
        key=lambda item: item["similarity_score"],
        reverse=True,
    )

    return {
        "predicted_body_shape": prediction["body_shape"],
        "body_shape_explanation": prediction["message"],
        "matches": results[:top_n],
        "note": (
            "Scores compare available body-proportion ratios. "
            "They are prototype similarity scores, not validated "
            "probabilities or proof of visual resemblance."
        ),
    }
