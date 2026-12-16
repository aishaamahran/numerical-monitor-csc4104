"""Linear interpolation and explicitly labeled extrapolation."""
from __future__ import annotations

from .validation import finite_number


def interpolate(x: float, x1: float, y1: float, x2: float, y2: float) -> dict[str, float | str]:
    x = finite_number(x, "x"); x1 = finite_number(x1, "x1"); x2 = finite_number(x2, "x2")
    y1 = finite_number(y1, "y1"); y2 = finite_number(y2, "y2")
    if x1 == x2:
        raise ValueError("x1 and x2 must be distinct")
    if x1 > x2:
        raise ValueError("x1 must be less than x2")
    kind = "interpolation" if x1 <= x <= x2 else "extrapolation"
    value = y1 + (y2-y1)*(x-x1)/(x2-x1)
    return {"x": x, "value": value, "kind": kind,
            "confidence_note": "local estimate between measured neighbors" if kind == "interpolation" else "lower confidence outside observed support"}
