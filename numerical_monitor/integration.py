"""Composite trapezoidal and Simpson one-third rules."""
from __future__ import annotations

from .validation import paired_series, uniform_step


def trapz(x, y) -> dict[str, float | str | int]:
    xs, ys = paired_series(x, y)
    total = sum((xs[i+1]-xs[i])*(ys[i+1]+ys[i])/2 for i in range(len(xs)-1))
    return {"value": total, "intervals": len(xs)-1, "method": "composite trapezoidal rule"}


def simpson(x, y) -> dict[str, float | str | int]:
    xs, ys = paired_series(x, y)
    h = uniform_step(xs)
    intervals = len(xs)-1
    if intervals % 2:
        raise ValueError("composite Simpson 1/3 rule requires an even number of intervals")
    total = ys[0]+ys[-1]
    total += 4*sum(ys[i] for i in range(1, intervals, 2))
    total += 2*sum(ys[i] for i in range(2, intervals, 2))
    return {"value": h*total/3, "intervals": intervals, "method": "composite Simpson 1/3 rule"}
