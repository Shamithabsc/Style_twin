"""
MediaPipe 478-landmark Face Mesh detection & head-roll normalization service.

Uses `refine_landmarks=True` to obtain iris landmarks (468–477) alongside the
standard 468 facial landmarks, rejects empty or multi-face photos cleanly, and
provides roll-corrected 2D pixel coordinates so angles and ratios remain
consistent regardless of slight camera tilt.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

import mediapipe as mp
import numpy as np


@dataclass
class DetectedFace:
    width: int
    height: int
    landmarks_raw: Any                  # MediaPipe normalized landmark list
    points_px: np.ndarray               # (N, 2) float64 pixel coords
    points_leveled: np.ndarray          # (N, 2) float64 roll-corrected pixel coords
    roll_deg: float                     # Original head tilt (degrees)
    yaw_ratio: float                    # Normalized horizontal nose offset (0 = dead center)
    interocular_px: float               # Roll-corrected distance between iris/eye centers
    eye_center: np.ndarray              # Roll rotation pivot in pixel coords


def detect_single_face(rgb_image: np.ndarray) -> DetectedFace:
    """
    Detect a single face with 478 landmarks (including irises).
    Raises ValueError with clear user-facing errors for 0 or multiple faces.
    """
    height, width = rgb_image.shape[:2]

    with mp.solutions.face_mesh.FaceMesh(
        static_image_mode=True,
        max_num_faces=2,
        refine_landmarks=True,
        min_detection_confidence=0.5,
    ) as face_mesh:
        result = face_mesh.process(rgb_image)

    if not result.multi_face_landmarks:
        raise ValueError(
            "No face detected. Please upload a clear, well-lit, front-facing photo."
        )

    if len(result.multi_face_landmarks) > 1:
        raise ValueError(
            "Multiple faces detected. Please upload a photo showing only one face."
        )

    lm_list = result.multi_face_landmarks[0].landmark
    pts = np.array(
        [[lm.x * width, lm.y * height] for lm in lm_list],
        dtype=np.float64,
    )

    # Use iris centers (468, 473) when present; fall back to eye-corner midpoints
    if len(pts) > 473:
        left_eye_c = pts[468]   # subject's right eye (viewer's left)
        right_eye_c = pts[473]  # subject's left eye (viewer's right)
    else:
        left_eye_c = (pts[33] + pts[133]) / 2.0
        right_eye_c = (pts[362] + pts[263]) / 2.0

    # Ensure left_eye_c is viewer-left
    if left_eye_c[0] > right_eye_c[0]:
        left_eye_c, right_eye_c = right_eye_c, left_eye_c

    dx = float(right_eye_c[0] - left_eye_c[0])
    dy = float(right_eye_c[1] - left_eye_c[1])
    roll_rad = math.atan2(dy, dx)
    roll_deg = math.degrees(roll_rad)

    eye_center = (left_eye_c + right_eye_c) / 2.0

    # Rotate by -roll_rad around eye_center so eye line is strictly horizontal
    cos_a = math.cos(-roll_rad)
    sin_a = math.sin(-roll_rad)
    rot_matrix = np.array([[cos_a, -sin_a], [sin_a, cos_a]], dtype=np.float64)
    shifted = pts - eye_center
    leveled = (shifted @ rot_matrix.T) + eye_center

    interocular_px = float(np.linalg.norm(right_eye_c - left_eye_c))

    # Yaw estimate from nose tip (1) relative to outer cheek anchors (234, 454)
    left_edge_x = float(leveled[234][0])
    right_edge_x = float(leveled[454][0])
    span = abs(right_edge_x - left_edge_x)
    if span > 1e-3:
        nose_x = float(leveled[1][0])
        yaw_ratio = abs((nose_x - min(left_edge_x, right_edge_x)) / span - 0.5)
    else:
        yaw_ratio = 0.0

    return DetectedFace(
        width=width,
        height=height,
        landmarks_raw=lm_list,
        points_px=pts,
        points_leveled=leveled,
        roll_deg=round(roll_deg, 2),
        yaw_ratio=round(yaw_ratio, 3),
        interocular_px=round(interocular_px, 2),
        eye_center=eye_center,
    )


def norm_point(face: DetectedFace, index: int) -> list[float]:
    lm = face.landmarks_raw[index]
    return [
        round(float(np.clip(lm.x, 0.0, 1.0)), 4),
        round(float(np.clip(lm.y, 0.0, 1.0)), 4),
    ]
