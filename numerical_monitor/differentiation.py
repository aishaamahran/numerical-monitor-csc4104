"""Finite-difference formulas and step-size sensitivity analysis."""
from __future__ import annotations

import math

from .validation import finite_number, paired_series, uniform_step


def _check_h(h: float) -> float:
    h = finite_number(h, "h")
    if h <= 0:
        raise ValueError("h must be positive")
    return h


def forward_difference(y0: float, y1: float, h: float) -> float:
    h = _check_h(h); return (finite_number(y1,"y1")-finite_number(y0,"y0"))/h


def backward_difference(y_prev: float, y0: float, h: float) -> float:
    h = _check_h(h); return (finite_number(y0,"y0")-finite_number(y_prev,"y_prev"))/h


def central_difference(y_prev: float, y_next: float, h: float) -> float:
    h = _check_h(h); return (finite_number(y_next,"y_next")-finite_number(y_prev,"y_prev"))/(2*h)


def second_difference(y_prev: float, y0: float, y_next: float, h: float) -> float:
    h = _check_h(h)
    return (finite_number(y_next,"y_next")-2*finite_number(y0,"y0")+finite_number(y_prev,"y_prev"))/(h*h)


def validate_sample_grid(x, y) -> float:
    xs, _ = paired_series(x, y)
    return uniform_step(xs)


def step_study(f, df_exact, d2f_exact, x0: float, steps=(1.0, 0.5, 0.1)) -> list[dict[str, float]]:
    x0 = finite_number(x0, "x0")
    if len(steps) != 3:
        raise ValueError("exactly three h values are required")
    rows = []
    exact = float(df_exact(x0))
    for h0 in steps:
        h = _check_h(h0)
        central = (f(x0+h)-f(x0-h))/(2*h)
        second = (f(x0+h)-2*f(x0)+f(x0-h))/(h*h)
        rounded = round(central, 3)
        truncated = math.trunc(central*1000)/1000
        rows.append({"h":h, "central":central,"central_abs_error":abs(central-exact),
                     "second":second,"second_abs_error":abs(second-float(d2f_exact(x0))),
                     "rounded_3dp":rounded,"truncated_3dp":truncated,
                     "rounding_abs_error":abs(rounded-exact),"truncation_abs_error":abs(truncated-exact)})
    return rows
