"""Pydantic request schemas shared by the Your Style Twin FastAPI routes."""

from __future__ import annotations

from pydantic import BaseModel, Field


class BodyShapeRequest(BaseModel):
    bust_cm: float = Field(gt=0)
    waist_cm: float = Field(gt=0)
    hips_cm: float = Field(gt=0)
    shoulder_width_cm: float | None = Field(default=None, gt=0)


class CelebrityMatchRequest(BaseModel):
    bust_cm: float = Field(gt=0)
    waist_cm: float = Field(gt=0)
    hips_cm: float = Field(gt=0)
    height_cm: float | None = Field(default=None, gt=0)
    inseam_cm: float | None = Field(default=None, gt=0)
    torso_length_cm: float | None = Field(default=None, gt=0)


class ExpandedCelebrityMatchRequest(BaseModel):
    bust_cm: float | None = Field(default=None, gt=0)
    waist_cm: float | None = Field(default=None, gt=0)
    hips_cm: float | None = Field(default=None, gt=0)
    height_cm: float | None = Field(default=None, gt=0)
    inseam_cm: float | None = Field(default=None, gt=0)
    torso_length_cm: float | None = Field(default=None, gt=0)
    body_shape: str | None = None
    face_shape: str | None = None
    seasonal_color_type: str | None = None
    season_family: str | None = None
    skin_undertone: str | None = None
    skin_depth: str | None = None
    contrast_level: str | None = None
    chroma: str | None = None
    hair_color: str | None = None
    hair_texture: str | None = None
    top_n: int = Field(default=6, ge=1, le=20)
    weights: dict[str, float] | None = None


class ColorAnalysisRequest(BaseModel):
    undertone: str | None = None
    skin_depth: str | None = None
    contrast_level: str | None = None
    chroma: str | None = None
    hair_color: str | None = None
    eye_color: str | None = None
    vein_color: str | None = None
    jewelry_pref: str | None = None
    best_clothing_temp: str | None = None
