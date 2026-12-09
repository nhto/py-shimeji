"""Pointer hit zones for head pat, cheek rub, and body drag."""

from __future__ import annotations

from typing import Literal

from settings.core import CHEEK_ZONE_END_RATIO, HEAD_ZONE_END_RATIO

HitZone = Literal["head", "cheek", "body"]


def pointer_hit_zone(y_ratio: float) -> HitZone:
    """Classify a vertical pointer fraction (0=top, 1=bottom) into a pet hit zone."""
    if y_ratio < 0:
        y_ratio = 0.0
    if y_ratio > 1:
        y_ratio = 1.0
    if y_ratio <= HEAD_ZONE_END_RATIO:
        return "head"
    if y_ratio <= CHEEK_ZONE_END_RATIO:
        return "cheek"
    return "body"