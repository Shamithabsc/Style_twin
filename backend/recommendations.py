"""
Personalized Styling Recommendation Engine for Your Style Twin.

Synthesizes actual facial geometry (face shape, proportions, canthal tilt),
photo-based personal color analysis (season, undertone, depth, chroma, contrast,
swatches, metals), optional body shape, and user preferences into clear,
explanatory Hairstyle, Makeup, Clothing, and Styling Summary guidance.
"""

from __future__ import annotations

from typing import Any


FACE_SHAPE_HAIR: dict[str, dict[str, Any]] = {
    "Oval": {
        "styles": ["Soft long layers", "Classic collar-length lob", "Airy curtain bangs"],
        "parting": "Center or gentle off-center parting both sit evenly on balanced proportions.",
        "why": "Balanced length-to-width ratios give you wide freedom across lengths, bangs, and textures.",
    },
    "Round": {
        "styles": ["Long vertical layers", "Side-swept fringe", "Textured lob below the chin"],
        "parting": "A soft side part or crown volume adds vertical elongation.",
        "why": "Vertical lines and angles below the cheekbones lengthen a softly curved silhouette.",
    },
    "Square": {
        "styles": ["Soft face-framing waves", "Wispy layered bangs", "Collarbone shag"],
        "parting": "An off-center parting softens straight horizontal forehead and jaw lines.",
        "why": "Rounded motion and movement near the jawline balance strong, crisp facial angles.",
    },
    "Heart": {
        "styles": ["Chin-grazing waves", "Soft side-swept bangs", "Mid-length layered bob"],
        "parting": "Soft side parting brings focus gently down toward cheekbones and chin.",
        "why": "Light fullness around the lower jaw visually balances a wider forehead and tapered chin.",
    },
    "Diamond": {
        "styles": ["Volume at the temples and chin", "Side-swept bangs", "Shoulder-length layers"],
        "parting": "Side partings soften prominent cheekbones while opening the forehead.",
        "why": "Adding subtle width near forehead and jaw complements high, sculpted cheekbones.",
    },
    "Oblong": {
        "styles": ["Curtain or blunt soft bangs", "Bouncy waves at cheek level", "Mid-length textured bob"],
        "parting": "Off-center part with width through the sides keeps vertical length feeling balanced.",
        "why": "Horizontal movement and forehead framing gently break up longer vertical proportion.",
    },
}

FACE_SHAPE_NECKLINES: dict[str, tuple[list[str], str]] = {
    "Oval": (["Crew", "V-neck", "Square", "Boat neck"], "Balanced proportions harmonize with nearly every neckline."),
    "Round": (["V-neck", "Sweetheart", "Scoop", "Open collar"], "Elongated V or open lines echo vertical balance."),
    "Square": (["Scoop", "Round crew", "Wrap V-neck", "Cowl"], "Soft curved necklines counterbalance structured jaw angles."),
    "Heart": (["Scoop", "Soft crew", "Boat neck", "Off-shoulder"], "Clean, gentle necklines harmonize with wider upper framing."),
    "Diamond": (["V-neck", "Boat neck", "Sweetheart", "Collared shirt"], "Open necklines highlight cheekbones without narrowing shoulders."),
    "Oblong": (["Boat neck", "Crew neck", "Mock neck", "Wide scoop"], "Horizontal necklines add flattering visual width at the collarbone."),
}

FACE_SHAPE_BLUSH: dict[str, tuple[str, str]] = {
    "Oval": ("Soft sweep along the apples blending upward toward the temples.", "Follows your natural balanced cheek plane."),
    "Round": ("Slightly higher angled placement above the cheekbone toward the outer eye.", "Creates gentle upward definition."),
    "Square": ("Diffused circular blend centered slightly inward on the apples.", "Softens structured outer jaw angles."),
    "Heart": ("Soft C-shape under outer temples curving gently onto cheekbones.", "Balances forehead width with a unified glow."),
    "Diamond": ("Low-to-mid horizontal sweep across the apples, skipping high temples.", "Softly centers emphasis away from outer cheek width."),
    "Oblong": ("Horizontal sweep across the apples and lightly over the bridge of the nose.", "Visually widens and unifies the mid-face."),
}


def build_styling_recommendations(
    *,
    geometry: dict[str, Any] | None = None,
    color_profile: dict[str, Any] | None = None,
    body_shape: str | None = None,
    preferences: dict[str, Any] | None = None,
) -> dict[str, Any]:
    prefs = preferences or {}
    face_shape_name = (geometry or {}).get("face_shape", {}).get("primary_shape")
    tilt_class = (geometry or {}).get("canthal_tilt", {}).get("classification") or ""
    proportions = (geometry or {}).get("proportions", {}).get("ratios") or []

    season = (color_profile or {}).get("top_season") or {}
    c_features = (color_profile or {}).get("extracted_features") or {}
    season_name = season.get("name")
    undertone = c_features.get("undertone")

    # 1. Hairstyle recommendations
    hair_info = FACE_SHAPE_HAIR.get(face_shape_name or "", FACE_SHAPE_HAIR["Oval"])
    hair_tips: list[dict[str, str]] = []
    hair_tips.append({
        "title": f"Cuts for {face_shape_name or 'balanced'} proportions",
        "detail": f"Consider {', '.join(hair_info['styles'])}. {hair_info['parting']}",
        "why": hair_info["why"],
    })
    if prefs.get("hair_texture"):
        hair_tips.append({
            "title": f"Working with {prefs['hair_texture']} texture",
            "detail": f"Ask your stylist to cut layers suited for natural {prefs['hair_texture'].lower()} movement rather than fighting it daily.",
            "why": "Honoring natural texture keeps styling effortless and reduces heat damage.",
        })
    if season.get("hair_colors", {}).get("directions"):
        dirs = [d["name"] for d in season["hair_colors"]["directions"][:3]]
        hair_tips.append({
            "title": f"Hair color directions ({season_name})",
            "detail": f"Explore {', '.join(dirs)}.",
            "why": season["hair_colors"].get("explanation", "Matches your estimated photo undertone and contrast."),
        })

    # Optional proportion tip for bangs
    mid_ratio = next((r for r in proportions if r["id"] == "eyes_nose_to_nose_mouth"), None)
    if mid_ratio and mid_ratio["actual_ratio"] > 1.85:
        hair_tips.append({
            "title": "Framing note",
            "detail": "Soft temple wisps or parted curtain bangs add relaxed movement across the mid-face.",
            "why": "Based on your measured eyes-to-nose vertical segment relative to lower segments.",
        })

    # 2. Makeup recommendations
    blush_place, blush_why = FACE_SHAPE_BLUSH.get(face_shape_name or "", FACE_SHAPE_BLUSH["Oval"])
    if "Negative" in tilt_class:
        liner_tip = "Softly lift the outer third of upper liner upward toward the tail of the brow for bright, open framing."
        liner_why = f"Your measured eye angle is {tilt_class}; upward outer tapering balances softly downward corners."
    elif "Positive" in tilt_class:
        liner_tip = "Trace cleanly along the lash line and follow your natural subtle lift — thin winged tails look crisp."
        liner_why = f"Your measured eye angle is {tilt_class}; minimal lift echoes your natural corner direction."
    else:
        liner_tip = "Both classic tightlining and subtle wings sit harmoniously with balanced horizontal corners."
        liner_why = f"Your measured eye angle is {tilt_class or 'Neutral'}; you can freely shift between classic and lifted styles."

    makeup_info: dict[str, Any] = {
        "blush_placement": {"detail": blush_place, "why": blush_why},
        "eyeliner": {"detail": liner_tip, "why": liner_why},
        "brow_styling": {
            "detail": (
                "Soft natural arch with feathered upward strokes."
                if face_shape_name in ("Square", "Round")
                else "Gently rounded or straight-soft brow following your natural bone ridge."
            ),
            "why": "Brows anchor the upper frame and complement forehead/jaw structure without harsh contrast.",
        },
        "lip_shades": season.get("makeup", {}).get("lipstick", []),
        "blush_shades": season.get("makeup", {}).get("blush", []),
        "eyeshadow_shades": season.get("makeup", {}).get("eyeshadow", []),
        "finish": season.get("makeup", {}).get("finish", "Soft natural satin finish that lets skin texture breathe."),
        "palette_why": season.get("makeup", {}).get(
            "explanation",
            "Complete Photo Color Analysis to unlock personalized lipstick, blush, and eyeshadow HEX shades.",
        ),
    }

    # 3. Clothing recommendations
    necklines, neck_why = FACE_SHAPE_NECKLINES.get(face_shape_name or "", FACE_SHAPE_NECKLINES["Oval"])
    body_low = (body_shape or "").lower()
    if "pear" in body_low or "triangle" in body_low:
        silhouette_tip = "Structured tops, interesting collars, and clean A-line or straight-leg bottoms."
        silhouette_why = "Draws subtle balance between shoulders and lower silhouette."
    elif "hourglass" in body_low:
        silhouette_tip = "Tailored wrap styles, belted layers, or fitted separates that honor natural waist definition."
        silhouette_why = "Follows your balanced upper and lower circumference ratios."
    elif "inverted" in body_low:
        silhouette_tip = "Open V/scoop necklines paired with wide-leg trousers or textured midi skirts."
        silhouette_why = "Creates calm harmony between upper frame and lower proportions."
    elif "rectangle" in body_low:
        silhouette_tip = "Layered separates, textured knits, cropped jackets, or optional belted waists."
        silhouette_why = "Adds dimension and styling versatility across balanced straight lines."
    elif "apple" in body_low:
        silhouette_tip = "Flowing open-front layers, vertical seams, and breathable draped fabrics."
        silhouette_why = "Offers comfortable ease and refined vertical drape."
    else:
        silhouette_tip = "Start with versatile, well-fitting separates in comfortable breathable fabrics."
        silhouette_why = "Add optional body measurements anytime for silhouette-specific fit ideas."

    clothing_info: dict[str, Any] = {
        "necklines": necklines,
        "neckline_why": neck_why,
        "silhouette": silhouette_tip,
        "silhouette_why": silhouette_why,
        "key_colors": season.get("palette", [])[:6],
        "neutrals": season.get("neutrals", []),
        "metals": season.get("metals", {}).get("recommended", []),
        "metal_why": season.get("metals", {}).get("explanation", "Upload a bare-face daylight photo for personalized metal matching."),
        "color_combinations": season.get("outfit_pairings", []),
    }

    # 4. High-level Personal Styling Summary
    summary_parts = []
    if face_shape_name:
        summary_parts.append(f"Face shape template: {face_shape_name}")
    if season_name:
        summary_parts.append(f"Estimated color season: {season_name} ({undertone or 'undertone est.'})")
    if tilt_class:
        summary_parts.append(f"Eye angle: {tilt_class}")
    if body_shape and "skip" not in body_low and "not available" not in body_low:
        summary_parts.append(f"Body profile: {body_shape}")

    summary_text = (
        "Your current styling studio blueprint combines " + " · ".join(summary_parts) + "."
        if summary_parts
        else "Upload a front-facing photo to generate your personalized styling blueprint."
    )

    return {
        "summary": summary_text,
        "hairstyle": {
            "recommendations": hair_tips,
            "color_directions": season.get("hair_colors", {}).get("directions", []),
        },
        "makeup": makeup_info,
        "clothing": clothing_info,
        "disclaimer": (
            "Recommendations are rule-based creative styling suggestions built from "
            "photo-estimated proportions and tones. Treat them as ideas to explore, "
            "not strict rules or medically validated assessments."
        ),
    }
