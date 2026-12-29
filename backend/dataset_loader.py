"""
Excel workbook loader and label normalizer for the expanded demo dataset:
backend/data/celebrity_measurements_expanded_demo.xlsx

Data integrity note:
- Preserves all original celebrity measurement rows and provenance fields
  (measurement_source, measurement_confidence).
- Preserves demo provenance fields (demo_data_status, data_review_needed).
- Synthetic *_demo columns are placeholders for demo/testing ONLY and are
  never presented as verified celebrity facts.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import pandas as pd

DATASET_FILE = (
    Path(__file__).parent
    / "data"
    / "celebrity_measurements_expanded_demo.xlsx"
)

SHEET_CELEBRITIES = "Celebrity_Profiles_Demo"
SHEET_ORIGINAL = "Original_Measurements"
SHEET_PALETTES = "Season_Palette_Reference"
SHEET_README = "Readme_Data_Guide"

REQUIRED_CELEBRITY_COLUMNS = {
    "name",
    "height_cm",
    "weight_kg",
    "bust_cm",
    "waist_cm",
    "hips_cm",
    "shoulder_width_cm",
    "torso_length_cm",
    "inseam_cm",
    "body_shape_label",
    "measurement_source",
    "measurement_confidence",
    "face_shape_demo",
    "skin_undertone_demo",
    "skin_depth_demo",
    "seasonal_color_type_demo",
    "season_family_demo",
    "contrast_level_demo",
    "chroma_demo",
    "hair_texture_demo",
    "hair_color_demo",
    "eye_color_demo",
    "jewelry_metal_demo",
    "demo_data_status",
    "data_review_needed",
}

REQUIRED_PALETTE_COLUMNS = {
    "season_subtype",
    "season_family",
    "swatch_number",
    "color_hex",
    "color_role",
    "status",
}

NUMERIC_COLUMNS = [
    "height_cm",
    "weight_kg",
    "bust_cm",
    "waist_cm",
    "hips_cm",
    "shoulder_width_cm",
    "torso_length_cm",
    "inseam_cm",
    "face_length_width_ratio_demo",
]

_CACHE: dict[str, Any] = {
    "mtime": None,
    "data": None,
}


def _clean_str(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, float) and math.isnan(value):
        return None
    text = str(value).strip()
    return text if text and text.lower() != "nan" else None


def _clean_float(value: Any) -> float | None:
    if value is None:
        return None
    try:
        num = float(value)
    except (TypeError, ValueError):
        return None
    if math.isnan(num) or math.isinf(num):
        return None
    return num


def _clean_int(value: Any) -> int | None:
    num = _clean_float(value)
    return int(round(num)) if num is not None else None


def _safe_ratio(numerator: float | None, denominator: float | None) -> float | None:
    if numerator is None or denominator is None or numerator <= 0 or denominator <= 0:
        return None
    return round(numerator / denominator, 4)


def _split_pipe_list(value: Any) -> list[str]:
    text = _clean_str(value)
    if not text:
        return []
    return [item.strip() for item in text.split("|") if item.strip()]


# ---------------------------------------------------------------------------
# Categorical label normalizers (shared across dataset + matching + API)
# ---------------------------------------------------------------------------

def normalize_body_shape(value: Any) -> str | None:
    text = _clean_str(value)
    if not text:
        return None
    low = text.lower()
    if "soft hourglass" in low:
        return "hourglass_soft"
    if "hourglass" in low:
        return "hourglass"
    if "inverted" in low or "carrot" in low or "(v shape)" in low:
        return "inverted_triangle"
    if "pear" in low or "triangle" in low or "(a shape)" in low:
        return "pear"
    if "rectangle" in low or "column" in low or "straight" in low or "h shape" in low:
        return "rectangle"
    if "apple" in low or "oval" in low or "(o shape)" in low:
        return "apple"
    if "mixed" in low or "uncertain" in low or "skip" in low:
        return None
    return low


def normalize_face_shape(value: Any) -> str | None:
    text = _clean_str(value)
    if not text:
        return None
    low = text.lower()
    if "oval" in low or "balanced" in low:
        return "oval"
    if "round" in low or "broad" in low:
        return "round"
    if "heart" in low:
        return "heart"
    if "diamond" in low:
        return "diamond"
    if "oblong" in low or "long" in low:
        return "oblong"
    if "square" in low:
        return "square"
    if "tapered" in low:
        return "heart"
    return low


def normalize_undertone(value: Any) -> str | None:
    text = _clean_str(value)
    if not text:
        return None
    low = text.lower()
    if "olive" in low:
        return "olive_neutral"
    if "warm-neutral" in low or "neutral-warm" in low:
        return "warm_neutral"
    if "cool-neutral" in low or "neutral-cool" in low:
        return "cool_neutral"
    if "warm" in low:
        return "warm"
    if "cool" in low:
        return "cool"
    if "neutral" in low:
        return "neutral"
    return low


def normalize_skin_depth(value: Any) -> str | None:
    text = _clean_str(value)
    if not text:
        return None
    low = text.lower()
    if "fair" in low:
        return "fair"
    if "light" in low:
        return "light"
    if "tan" in low:
        return "tan"
    if "deep" in low or "dark" in low or "rich" in low:
        return "deep"
    if "medium" in low:
        return "medium"
    return low


def normalize_season_family(value: Any) -> str | None:
    text = _clean_str(value)
    if not text:
        return None
    low = text.lower()
    for family in ("spring", "summer", "autumn", "winter"):
        if family in low:
            return family
    return low


def normalize_season_subtype(value: Any) -> str | None:
    text = _clean_str(value)
    if not text:
        return None
    return " ".join(text.lower().replace("_", " ").split())


def normalize_level(value: Any) -> str | None:
    text = _clean_str(value)
    if not text:
        return None
    low = text.lower()
    if "low" in low or "soft" in low or "muted" in low:
        return "low"
    if "high" in low or "bright" in low or "clear" in low:
        return "high"
    if "medium" in low or "balanced" in low:
        return "medium"
    return low


def normalize_hair_color(value: Any) -> str | None:
    text = _clean_str(value)
    if not text:
        return None
    low = text.lower()
    if "platinum" in low or "blonde" in low:
        return "blonde"
    if "light brown" in low or "medium_blonde_light_brown" in low:
        return "light_brown"
    if "medium brown" in low or "medium_brown" in low:
        return "medium_brown"
    if "dark brown" in low or "dark_brown" in low or "espresso" in low:
        return "dark_brown"
    if "black" in low:
        return "black"
    if "auburn" in low or "red" in low or "copper" in low:
        return "auburn"
    if "grey" in low or "gray" in low or "silver" in low:
        return "grey_silver"
    if "fashion" in low:
        return "fashion_color"
    return low


def normalize_hair_texture(value: Any) -> str | None:
    text = _clean_str(value)
    if not text:
        return None
    low = text.lower()
    for tex in ("coily", "curly", "wavy", "straight"):
        if tex in low:
            return tex
    return low


def _slugify_id(text: str) -> str:
    return (
        text.strip()
        .lower()
        .replace("'", "")
        .replace(" ", "_")
        .replace("-", "_")
    )


def _load_workbook_internal(dataset_path: Path) -> dict[str, Any]:
    if not dataset_path.exists():
        raise FileNotFoundError(
            f"Expanded celebrity dataset not found at: {dataset_path}. "
            "Place celebrity_measurements_expanded_demo.xlsx inside backend/data/."
        )

    try:
        excel = pd.ExcelFile(dataset_path, engine="openpyxl")
    except Exception as exc:
        raise ValueError(
            f"Could not open Excel dataset '{dataset_path.name}': {exc}"
        ) from exc

    missing_sheets = [
        sheet
        for sheet in (SHEET_CELEBRITIES, SHEET_ORIGINAL, SHEET_PALETTES)
        if sheet not in excel.sheet_names
    ]
    if missing_sheets:
        raise ValueError(
            "Workbook is missing required sheet(s): " + ", ".join(missing_sheets)
        )

    # 1. Celebrity_Profiles_Demo
    df_profiles = pd.read_excel(excel, sheet_name=SHEET_CELEBRITIES)
    missing_profile_cols = sorted(REQUIRED_CELEBRITY_COLUMNS - set(df_profiles.columns))
    if missing_profile_cols:
        raise ValueError(
            f"Sheet '{SHEET_CELEBRITIES}' is missing required column(s): "
            + ", ".join(missing_profile_cols)
        )

    for col in NUMERIC_COLUMNS:
        if col in df_profiles.columns:
            df_profiles[col] = pd.to_numeric(df_profiles[col], errors="coerce")

    profiles: list[dict[str, Any]] = []
    for idx, row in df_profiles.iterrows():
        name = _clean_str(row.get("name"))
        if not name:
            continue

        height_cm = _clean_float(row.get("height_cm"))
        weight_kg = _clean_float(row.get("weight_kg"))
        bust_cm = _clean_float(row.get("bust_cm"))
        waist_cm = _clean_float(row.get("waist_cm"))
        hips_cm = _clean_float(row.get("hips_cm"))
        shoulder_width_cm = _clean_float(row.get("shoulder_width_cm"))
        torso_length_cm = _clean_float(row.get("torso_length_cm"))
        inseam_cm = _clean_float(row.get("inseam_cm"))

        ratios = {
            "waist_to_hip_ratio": _safe_ratio(waist_cm, hips_cm),
            "bust_to_hip_ratio": _safe_ratio(bust_cm, hips_cm),
            "waist_to_bust_ratio": _safe_ratio(waist_cm, bust_cm),
            "leg_to_height_ratio": _safe_ratio(inseam_cm, height_cm),
            "torso_to_height_ratio": _safe_ratio(torso_length_cm, height_cm),
        }

        body_shape_label = _clean_str(row.get("body_shape_label"))
        face_shape_demo = _clean_str(row.get("face_shape_demo"))
        skin_undertone_demo = _clean_str(row.get("skin_undertone_demo"))
        skin_depth_demo = _clean_str(row.get("skin_depth_demo"))
        seasonal_color_type_demo = _clean_str(row.get("seasonal_color_type_demo"))
        season_family_demo = _clean_str(row.get("season_family_demo"))
        contrast_level_demo = _clean_str(row.get("contrast_level_demo"))
        chroma_demo = _clean_str(row.get("chroma_demo"))
        hair_texture_demo = _clean_str(row.get("hair_texture_demo"))
        hair_color_demo = _clean_str(row.get("hair_color_demo"))
        eye_color_demo = _clean_str(row.get("eye_color_demo"))
        jewelry_metal_demo = _clean_str(row.get("jewelry_metal_demo"))
        demo_status = _clean_str(row.get("demo_data_status")) or (
            "SYNTHETIC PLACEHOLDER — not verified for this celebrity"
        )
        review_needed = _clean_str(row.get("data_review_needed")) or "Yes"

        profiles.append({
            "id": f"{idx + 1}_{_slugify_id(name)}",
            "name": name,
            "image_url": _clean_str(row.get("image_url")),
            # Preserved original measurement fields
            "height_cm": height_cm,
            "weight_kg": weight_kg,
            "bust_cm": bust_cm,
            "waist_cm": waist_cm,
            "hips_cm": hips_cm,
            "shoulder_width_cm": shoulder_width_cm,
            "torso_length_cm": torso_length_cm,
            "inseam_cm": inseam_cm,
            "body_shape_label": body_shape_label,
            "measurement_source": _clean_str(row.get("measurement_source")),
            "measurement_confidence": _clean_str(row.get("measurement_confidence")),
            "ratios": ratios,
            # Demo/synthetic attributes (explicitly flagged!)
            "face_shape_demo": face_shape_demo,
            "face_length_width_ratio_demo": _clean_float(row.get("face_length_width_ratio_demo")),
            "skin_undertone_demo": skin_undertone_demo,
            "skin_depth_demo": skin_depth_demo,
            "seasonal_color_type_demo": seasonal_color_type_demo,
            "season_family_demo": season_family_demo,
            "contrast_level_demo": contrast_level_demo,
            "chroma_demo": chroma_demo,
            "hair_texture_demo": hair_texture_demo,
            "hair_color_demo": hair_color_demo,
            "eye_color_demo": eye_color_demo,
            "jewelry_metal_demo": jewelry_metal_demo,
            "aesthetic_tags_demo": _split_pipe_list(row.get("aesthetic_tags_demo")),
            "palette_hexes_demo": _split_pipe_list(row.get("palette_hexes_demo")),
            # Provenance / data integrity flags
            "data_status": demo_status,
            "demo_data_status": demo_status,
            "data_review_needed": review_needed,
            "is_synthetic_attributes": True,
            # Internal normalized fields for matching engine
            "normalized": {
                "body_shape": normalize_body_shape(body_shape_label),
                "face_shape": normalize_face_shape(face_shape_demo),
                "undertone": normalize_undertone(skin_undertone_demo),
                "skin_depth": normalize_skin_depth(skin_depth_demo),
                "season_subtype": normalize_season_subtype(seasonal_color_type_demo),
                "season_family": normalize_season_family(season_family_demo),
                "contrast": normalize_level(contrast_level_demo),
                "chroma": normalize_level(chroma_demo),
                "hair_texture": normalize_hair_texture(hair_texture_demo),
                "hair_color": normalize_hair_color(hair_color_demo),
            },
        })

    # 2. Original_Measurements count verification (preserve visibility)
    df_original = pd.read_excel(excel, sheet_name=SHEET_ORIGINAL)
    original_row_count = int(len(df_original))

    # 3. Season_Palette_Reference
    df_palettes = pd.read_excel(excel, sheet_name=SHEET_PALETTES)
    missing_palette_cols = sorted(REQUIRED_PALETTE_COLUMNS - set(df_palettes.columns))
    if missing_palette_cols:
        raise ValueError(
            f"Sheet '{SHEET_PALETTES}' is missing required column(s): "
            + ", ".join(missing_palette_cols)
        )

    season_palettes_ref: dict[str, dict[str, Any]] = {}
    for _, row in df_palettes.iterrows():
        subtype = _clean_str(row.get("season_subtype"))
        family = _clean_str(row.get("season_family"))
        color_hex = _clean_str(row.get("color_hex"))
        if not subtype or not color_hex:
            continue
        key = normalize_season_subtype(subtype)
        if not key:
            continue
        if key not in season_palettes_ref:
            season_palettes_ref[key] = {
                "season_subtype": subtype,
                "season_family": family or "",
                "status": _clean_str(row.get("status")) or "Illustrative palette",
                "swatches": [],
            }
        season_palettes_ref[key]["swatches"].append({
            "swatch_number": _clean_int(row.get("swatch_number")),
            "color_hex": color_hex.upper() if color_hex.startswith("#") else f"#{color_hex.upper()}",
            "color_role": _clean_str(row.get("color_role")) or "Accent",
            "status": _clean_str(row.get("status")) or "Illustrative palette",
        })

    # Sort each subtype's swatches by swatch_number
    for entry in season_palettes_ref.values():
        entry["swatches"].sort(key=lambda item: item["swatch_number"] or 999)

    # 4. Readme_Data_Guide (optional)
    data_guide: list[dict[str, str]] = []
    if SHEET_README in excel.sheet_names:
        df_readme = pd.read_excel(excel, sheet_name=SHEET_README)
        for _, row in df_readme.iterrows():
            sec = _clean_str(row.get("section"))
            notes = _clean_str(row.get("notes"))
            if sec and notes:
                data_guide.append({"section": sec, "notes": notes})

    return {
        "dataset_path": str(dataset_path),
        "dataset_name": dataset_path.name,
        "celebrity_profiles": profiles,
        "original_row_count": original_row_count,
        "season_palette_reference": season_palettes_ref,
        "data_guide": data_guide,
        "demo_notice": (
            "Original body measurement rows and measurement_source/measurement_confidence "
            "values are preserved from the source CSV. Added appearance, face shape, color "
            "season, hair, eye, and aesthetic (*_demo) attributes are SYNTHETIC PLACEHOLDERS "
            "for demo and prototype testing only—not verified celebrity facts."
        ),
    }


def load_expanded_dataset(force_reload: bool = False) -> dict[str, Any]:
    """Load and cache the expanded Excel workbook, auto-reloading when modified."""
    if not DATASET_FILE.exists():
        raise FileNotFoundError(
            f"Expanded celebrity dataset not found: {DATASET_FILE}. "
            "Ensure celebrity_measurements_expanded_demo.xlsx exists in backend/data/."
        )

    current_mtime = DATASET_FILE.stat().st_mtime
    if (
        force_reload
        or _CACHE["data"] is None
        or _CACHE["mtime"] != current_mtime
    ):
        data = _load_workbook_internal(DATASET_FILE)
        _CACHE["data"] = data
        _CACHE["mtime"] = current_mtime

    return _CACHE["data"]


def get_celebrity_profiles(
    season_family: str | None = None,
    body_shape: str | None = None,
    undertone: str | None = None,
    face_shape: str | None = None,
    search: str | None = None,
    limit: int | None = None,
) -> list[dict[str, Any]]:
    """Return filtered celebrity profiles with internal normalized fields stripped."""
    data = load_expanded_dataset()
    items = data["celebrity_profiles"]

    norm_family = normalize_season_family(season_family) if season_family else None
    norm_body = normalize_body_shape(body_shape) if body_shape else None
    norm_undertone = normalize_undertone(undertone) if undertone else None
    norm_face = normalize_face_shape(face_shape) if face_shape else None
    search_q = search.strip().lower() if search and search.strip() else None

    results = []
    for profile in items:
        norm = profile["normalized"]
        if norm_family and norm["season_family"] != norm_family:
            continue
        if norm_body and norm["body_shape"] != norm_body:
            continue
        if norm_undertone and norm["undertone"] != norm_undertone:
            continue
        if norm_face and norm["face_shape"] != norm_face:
            continue
        if search_q and search_q not in profile["name"].lower():
            continue

        results.append({k: v for k, v in profile.items() if k != "normalized"})

    if limit is not None and limit > 0:
        results = results[:limit]

    return results


def get_season_palette_reference_map() -> dict[str, dict[str, Any]]:
    """Return the Excel Season_Palette_Reference map keyed by normalized subtype name."""
    return load_expanded_dataset()["season_palette_reference"]
