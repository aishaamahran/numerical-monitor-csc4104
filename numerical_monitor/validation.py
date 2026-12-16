"""Shared input checks for numerical methods."""
from __future__ import annotations

import math
from collections.abc import Sequence


def finite_number(value: float, name: str) -> float:
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a finite number") from exc
    if not math.isfinite(result):
        raise ValueError(f"{name} must be a finite number")
    return result


def paired_series(x: Sequence[float], y: Sequence[float]) -> tuple[list[float], list[float]]:
    if len(x) != len(y):
        raise ValueError("x and y must have equal length")
    if len(x) < 2:
        raise ValueError("at least two paired samples are required")
    xs = [finite_number(v, "x value") for v in x]
    ys = [finite_number(v, "y value") for v in y]
    if any(b <= a for a, b in zip(xs, xs[1:])):
        raise ValueError("x values must be strictly increasing and unique")
    return xs, ys


def uniform_step(x: Sequence[float], *, rel_tol: float = 1e-9) -> float:
    if len(x) < 2:
        raise ValueError("at least two x values are required")
    steps = [float(b) - float(a) for a, b in zip(x, x[1:])]
    if any(step <= 0 for step in steps):
        raise ValueError("x values must be strictly increasing")
    h = steps[0]
    if any(abs(step - h) > rel_tol * max(1.0, abs(h)) for step in steps[1:]):
        raise ValueError("samples must be equally spaced")
    return h
