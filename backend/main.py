"""
FastAPI backend for Your Style Twin · Veyra.

Modular architecture:
- image_processing.py  : validation, in-memory decoding, quality checks
- face_landmarks.py    : 478-point MediaPipe detection & roll correction
- face_geometry.py     : face shape, symmetry, canthal tilt, 5 proportions
- color_analysis.py    : photo-based CIE LAB + optional questionnaire scoring
- color_palettes.py    : 12-season palettes enriched by Excel reference sheet
- dataset_loader.py    : validated Excel workbook loader & normalizer
- celebrity_matching.py: configurable multi-attribute demo reference matcher
- recommendations.py   : explanatory hair, makeup, and clothing engine
- schemas.py           : Pydantic request schemas
"""

from __future__ import annotations

import json
from typing import Any

import cv2
from fastapi import FastAPI, File, Form, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from body_shape import predict_body_shape
from celebrity_matching import (
    DEFAULT_MATCH_WEIGHTS,
    match_celebrities,
    match_celebrity_profiles,
)
from color_analysis import analyze_color_from_attributes, analyze_personal_color
from color_palettes import get_enriched_season_profiles
from dataset_loader import get_celebrity_profiles, load_expanded_dataset
from face_geometry import analyze_full_geometry
from face_landmarks import detect_single_face
from image_processing import compute_image_quality, decode_validated_image
from recommendations import build_styling_recommendations
from schemas import (
    BodyShapeRequest,
    CelebrityMatchRequest,
    ColorAnalysisRequest,
    ExpandedCelebrityMatchRequest,
)

app = FastAPI(title="Your Style Twin · Veyra API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://style-twin-delta.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

PRIVACY_NOTICE = (
    "Your uploaded photos are processed strictly in memory to compute "
    "facial landmarks, geometry, and color estimates. They are NOT saved "
    "to disk or sent to any external service."
)


def _parse_optional_json(raw: str | None, field_name: str) -> dict[str, Any]:
    if not raw:
        return {}
    try:
        parsed = json.loads(raw)
        if not isinstance(parsed, dict):
            raise ValueError(f"{field_name} must be a JSON object.")
        return parsed
    except (json.JSONDecodeError, ValueError) as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid {field_name} payload: {exc}",
        ) from exc


async def _read_and_decode_upload(photo: UploadFile):
    image_bytes = await photo.read()
    try:
        return decode_validated_image(image_bytes, photo.content_type)
    except OverflowError as exc:
        raise HTTPException(status_code=413, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/")
def home():
    return {
        "message": "Your Style Twin · Veyra API is running!",
        "version": "2.0.0",
        "privacy": PRIVACY_NOTICE,
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


# ---------------------------------------------------------------------------
# Unified Studio Endpoint (single-pass MediaPipe inference!)
# ---------------------------------------------------------------------------

@app.post("/analyze-studio")
async def analyze_studio(
    photo: UploadFile = File(...),
    questionnaire: str | None = Form(default=None),
    measurements: str | None = Form(default=None),
    preferences: str | None = Form(default=None),
):
    q_data = _parse_optional_json(questionnaire, "questionnaire")
    m_data = _parse_optional_json(measurements, "measurements")
    p_data = _parse_optional_json(preferences, "preferences")

    image = await _read_and_decode_upload(photo)
    rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

    try:
        face = detect_single_face(rgb_image)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500, detail=f"Face detection failed: {exc}"
        ) from exc

    try:
        geometry = analyze_full_geometry(face)
        color_result = analyze_personal_color(
            image=image,
            questionnaire=q_data,
            detected_face=face,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500, detail=f"Studio analysis failed: {exc}"
        ) from exc

    # Optional body shape calculation
    body_result = None
    bust = m_data.get("bust_cm")
    waist = m_data.get("waist_cm")
    hips = m_data.get("hips_cm")
    if bust and waist and hips:
        try:
            body_result = predict_body_shape(
                bust_cm=float(bust),
                waist_cm=float(waist),
                hips_cm=float(hips),
                shoulder_width_cm=(
                    float(m_data["shoulder_width_cm"])
                    if m_data.get("shoulder_width_cm")
                    else None
                ),
            )
        except (TypeError, ValueError):
            body_result = None

    # Celebrity reference matches from expanded Excel demo dataset
    c_features = color_result.get("extracted_features", {})
    face_shape_name = geometry.get("face_shape", {}).get("primary_shape")
    match_kwargs: dict[str, Any] = {
        "face_shape": face_shape_name,
        "seasonal_color_type": c_features.get("subseason"),
        "season_family": c_features.get("seasonal_family"),
        "skin_undertone": c_features.get("undertone"),
        "skin_depth": c_features.get("depth"),
        "contrast_level": c_features.get("contrast"),
        "chroma": c_features.get("chroma"),
        "hair_color": q_data.get("natural_hair") if q_data.get("natural_hair") != "unsure" else None,
        "hair_texture": p_data.get("hair_texture") or None,
        "top_n": 6,
    }
    if bust and waist and hips:
        try:
            match_kwargs["bust_cm"] = float(bust)
            match_kwargs["waist_cm"] = float(waist)
            match_kwargs["hips_cm"] = float(hips)
            if m_data.get("height_cm"):
                match_kwargs["height_cm"] = float(m_data["height_cm"])
            if m_data.get("inseam_cm"):
                match_kwargs["inseam_cm"] = float(m_data["inseam_cm"])
            if m_data.get("torso_length_cm"):
                match_kwargs["torso_length_cm"] = float(m_data["torso_length_cm"])
        except (TypeError, ValueError):
            pass

    celebrity_matches = None
    try:
        celebrity_matches = match_celebrity_profiles(**match_kwargs)
    except (FileNotFoundError, ValueError):
        celebrity_matches = {
            "matches": [],
            "note": "Expanded celebrity demo dataset is currently unavailable.",
        }

    # Explanatory styling recommendations
    recommendations = build_styling_recommendations(
        geometry=geometry,
        color_profile=color_result,
        body_shape=(body_result or {}).get("body_shape"),
        preferences=p_data,
    )

    return {
        "message": "Studio analysis completed",
        "privacy_notice": PRIVACY_NOTICE,
        "quality": color_result.get("photo_quality") or compute_image_quality(
            rgb_image, yaw_ratio=face.yaw_ratio, roll_deg=face.roll_deg
        ),
        "geometry": geometry,
        "color_analysis": color_result,
        "body_profile": body_result,
        "celebrity_matches": celebrity_matches,
        "recommendations": recommendations,
        "disclaimer": (
            "All geometry, color, and styling outputs are photo-based rule-based "
            "estimates — NOT medically validated measurements or attractiveness ratings. "
            "Lighting, camera lens, filters, and makeup affect results."
        ),
    }


# ---------------------------------------------------------------------------
# Dedicated Geometry & Legacy Face Routes
# ---------------------------------------------------------------------------

@app.post("/analyze-geometry")
async def analyze_geometry_endpoint(photo: UploadFile = File(...)):
    image = await _read_and_decode_upload(photo)
    rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    try:
        face = detect_single_face(rgb_image)
        geometry = analyze_full_geometry(face)
        quality = compute_image_quality(
            rgb_image, yaw_ratio=face.yaw_ratio, roll_deg=face.roll_deg
        )
        return {
            "message": "Facial geometry analysis completed",
            "privacy_notice": PRIVACY_NOTICE,
            "quality": quality,
            **geometry,
        }
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500, detail=f"Geometry analysis failed: {exc}"
        ) from exc


@app.post("/analyze-face")
async def analyze_face(photo: UploadFile = File(...)):
    """Preserved endpoint upgraded to reuse validated single-face roll-corrected geometry."""
    image = await _read_and_decode_upload(photo)
    rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    try:
        face = detect_single_face(rgb_image)
        geometry = analyze_full_geometry(face)
        fs = geometry["face_shape"]
        mp_px = fs["measured_pixels"]
        return {
            "message": "Face analysis completed",
            "estimated_face_shape": fs["primary_shape"],
            "runner_up_face_shape": fs["runner_up_shape"],
            "proportions_pixels": {
                "face_width": mp_px["cheekbone_width"],
                "face_height": mp_px["face_length"],
                "forehead_width": mp_px["forehead_width"],
                "jaw_width": mp_px["jaw_width"],
            },
            "face_height_to_width_ratio": fs["normalized_ratios"]["length_to_cheek"],
            "geometry": geometry,
            "note": fs["note"],
        }
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500, detail=f"Face analysis failed: {exc}"
        ) from exc


# ---------------------------------------------------------------------------
# Body Shape & Celebrity Matching
# ---------------------------------------------------------------------------

@app.post("/predict-body-shape")
def predict_body_shape_endpoint(request: BodyShapeRequest):
    return predict_body_shape(
        bust_cm=request.bust_cm,
        waist_cm=request.waist_cm,
        hips_cm=request.hips_cm,
        shoulder_width_cm=request.shoulder_width_cm,
    )


@app.post("/match-celebrities")
def match_celebrities_endpoint(request: CelebrityMatchRequest):
    try:
        return match_celebrities(
            bust_cm=request.bust_cm,
            waist_cm=request.waist_cm,
            hips_cm=request.hips_cm,
            height_cm=request.height_cm,
            inseam_cm=request.inseam_cm,
            torso_length_cm=request.torso_length_cm,
        )
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.get("/celebrity-profiles")
def list_celebrity_profiles(
    season_family: str | None = Query(default=None),
    body_shape: str | None = Query(default=None),
    undertone: str | None = Query(default=None),
    face_shape: str | None = Query(default=None),
    search: str | None = Query(default=None),
    limit: int | None = Query(default=None, ge=1, le=200),
):
    try:
        dataset = load_expanded_dataset()
        profiles = get_celebrity_profiles(
            season_family=season_family,
            body_shape=body_shape,
            undertone=undertone,
            face_shape=face_shape,
            search=search,
            limit=limit,
        )
        return {
            "count": len(profiles),
            "total_available": len(dataset["celebrity_profiles"]),
            "original_row_count": dataset["original_row_count"],
            "dataset_name": dataset["dataset_name"],
            "default_match_weights": DEFAULT_MATCH_WEIGHTS,
            "data_guide": dataset["data_guide"],
            "demo_disclaimer": dataset["demo_notice"],
            "profiles": profiles,
        }
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/celebrity-matches")
def expanded_celebrity_matches_endpoint(request: ExpandedCelebrityMatchRequest):
    try:
        return match_celebrity_profiles(
            bust_cm=request.bust_cm,
            waist_cm=request.waist_cm,
            hips_cm=request.hips_cm,
            height_cm=request.height_cm,
            inseam_cm=request.inseam_cm,
            torso_length_cm=request.torso_length_cm,
            body_shape=request.body_shape,
            face_shape=request.face_shape,
            seasonal_color_type=request.seasonal_color_type,
            season_family=request.season_family,
            skin_undertone=request.skin_undertone,
            skin_depth=request.skin_depth,
            contrast_level=request.contrast_level,
            chroma=request.chroma,
            hair_color=request.hair_color,
            hair_texture=request.hair_texture,
            top_n=request.top_n,
            custom_weights=request.weights,
        )
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


# ---------------------------------------------------------------------------
# Color Palettes & Personal Color Analysis
# ---------------------------------------------------------------------------

@app.get("/color-palettes")
def list_color_palettes():
    palettes = get_enriched_season_profiles()
    return {
        "count": len(palettes),
        "palettes": palettes,
        "note": (
            "Curated 12-season reference palettes enriched with the Excel "
            "Season_Palette_Reference sheet (illustrative palettes)."
        ),
    }


@app.get("/season-palettes")
def get_season_palettes(
    family: str | None = Query(default=None),
    subtype: str | None = Query(default=None),
):
    try:
        palettes = get_enriched_season_profiles()
        if family:
            fam_low = family.strip().lower()
            palettes = [p for p in palettes if p["family"].lower() == fam_low]
        if subtype:
            sub_low = subtype.strip().lower().replace("_", " ")
            palettes = [
                p for p in palettes
                if p["name"].lower() == sub_low or p["id"].replace("_", " ") == sub_low
            ]
        return {
            "count": len(palettes),
            "source": "Season_Palette_Reference (celebrity_measurements_expanded_demo.xlsx)",
            "status": "Illustrative palette",
            "is_illustrative": True,
            "palettes": palettes,
        }
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/color-analysis")
def color_analysis_from_attributes_endpoint(request: ColorAnalysisRequest):
    try:
        return analyze_color_from_attributes(
            undertone=request.undertone,
            skin_depth=request.skin_depth,
            contrast_level=request.contrast_level,
            chroma=request.chroma,
            hair_color=request.hair_color,
            eye_color=request.eye_color,
            vein_color=request.vein_color,
            jewelry_pref=request.jewelry_pref,
            best_clothing_temp=request.best_clothing_temp,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Color analysis failed: {exc}") from exc


@app.post("/analyze-color")
async def analyze_color(
    photo: UploadFile = File(...),
    questionnaire: str | None = Form(default=None),
):
    parsed_questionnaire = _parse_optional_json(questionnaire, "questionnaire")
    image = await _read_and_decode_upload(photo)
    try:
        result = analyze_personal_color(
            image=image,
            questionnaire=parsed_questionnaire,
        )
        result["privacy_notice"] = PRIVACY_NOTICE
        return result
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Personal color analysis failed: {exc}",
        ) from exc


# ---------------------------------------------------------------------------
# Dedicated Styling Recommendations Endpoint
# ---------------------------------------------------------------------------

@app.post("/recommendations")
def recommendations_endpoint(payload: dict[str, Any]):
    return build_styling_recommendations(
        geometry=payload.get("geometry"),
        color_profile=payload.get("color_profile"),
        body_shape=payload.get("body_shape"),
        preferences=payload.get("preferences"),
    )
