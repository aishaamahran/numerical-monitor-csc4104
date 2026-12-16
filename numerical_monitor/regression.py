"""Least-squares straight-line fit (NumPy used only for least squares)."""
from __future__ import annotations

import numpy as np

from .validation import paired_series


def fit_line(x, y) -> dict[str, object]:
    xs, ys = paired_series(x, y)
    coefficients = np.linalg.lstsq(np.column_stack((np.ones(len(xs)), xs)), np.asarray(ys), rcond=None)[0]
    intercept, slope = map(float, coefficients)
    predicted = [intercept+slope*v for v in xs]
    residuals = [v-p for v, p in zip(ys, predicted)]
    sse = float(sum(r*r for r in residuals))
    return {"intercept": intercept, "slope": slope, "predicted": predicted,
            "residuals": residuals, "sse": sse,
            "interpretation": f"Queue changes by {slope:.4f} requests/minute on average over the fitted window; the line is a local trend, not the decay law."}
