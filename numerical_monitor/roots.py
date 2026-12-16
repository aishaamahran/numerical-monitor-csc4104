"""Bisection and Newton root solvers with convergence diagnostics."""
from __future__ import annotations

import math
from collections.abc import Callable


def bisection(f: Callable[[float], float], left: float, right: float, *, tol: float = 1e-10, max_iter: int = 200) -> dict[str, float | int | bool]:
    a, b = float(left), float(right)
    if not all(map(math.isfinite, (a, b, tol))) or tol <= 0 or a >= b or max_iter < 1:
        raise ValueError("require finite a < b, tol > 0, and max_iter >= 1")
    fa, fb = float(f(a)), float(f(b))
    if not math.isfinite(fa) or not math.isfinite(fb):
        raise ValueError("function must be finite at the bracket endpoints")
    if fa == 0:
        return {"root": a, "iterations": 0, "residual": 0.0, "converged": True}
    if fb == 0:
        return {"root": b, "iterations": 0, "residual": 0.0, "converged": True}
    if fa*fb > 0:
        raise ValueError("bisection interval must contain a sign change")
    mid = a
    for iteration in range(1, max_iter+1):
        mid = (a+b)/2.0; fm = float(f(mid))
        if not math.isfinite(fm):
            raise ValueError("function returned a non-finite value")
        if abs(fm) <= tol or (b-a)/2 <= tol:
            return {"root": mid, "iterations": iteration, "residual": abs(fm), "converged": True}
        if fa*fm < 0:
            b, fb = mid, fm
        else:
            a, fa = mid, fm
    return {"root": mid, "iterations": max_iter, "residual": abs(float(f(mid))), "converged": False}


def newton(f: Callable[[float], float], df: Callable[[float], float], x0: float, *, tol: float = 1e-10, max_iter: int = 100) -> dict[str, float | int | bool]:
    x = float(x0)
    if not math.isfinite(x) or not math.isfinite(tol) or tol <= 0 or max_iter < 1:
        raise ValueError("require finite x0, tol > 0, and max_iter >= 1")
    for iteration in range(max_iter+1):
        fx = float(f(x))
        if not math.isfinite(fx):
            raise ValueError("function returned a non-finite value")
        if abs(fx) <= tol:
            return {"root": x, "iterations": iteration, "residual": abs(fx), "converged": True}
        if iteration == max_iter:
            break
        dfx = float(df(x))
        if not math.isfinite(dfx) or abs(dfx) <= 1e-15:
            raise ValueError("derivative is zero or non-finite; Newton step is undefined")
        x -= fx/dfx
    return {"root": x, "iterations": max_iter, "residual": abs(float(f(x))), "converged": False}
