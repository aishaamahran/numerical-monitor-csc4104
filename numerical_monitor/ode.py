"""Explicit Euler and classical fourth-order Runge-Kutta ODE solvers."""
from __future__ import annotations

import math
from collections.abc import Callable


def _validate(f, t0, y0, h, steps):
    vals = (float(t0), float(y0), float(h))
    if not all(math.isfinite(v) for v in vals) or vals[2] <= 0:
        raise ValueError("t0 and y0 must be finite and h must be finite and positive")
    if not isinstance(steps, int) or steps < 1:
        raise ValueError("steps must be a positive integer")
    if not callable(f):
        raise ValueError("f must be callable")
    return vals


def solve_euler(f: Callable[[float,float],float], t0: float, y0: float, h: float, steps: int) -> dict[str, list[float]]:
    t0,y0,h = _validate(f,t0,y0,h,steps)
    ts=[t0]; ys=[y0]
    for _ in range(steps):
        slope=float(f(ts[-1],ys[-1]))
        if not math.isfinite(slope): raise ValueError("f returned a non-finite slope")
        ts.append(ts[-1]+h); ys.append(ys[-1]+h*slope)
    return {"t":ts,"y":ys}


def solve_rk4(f: Callable[[float,float],float], t0: float, y0: float, h: float, steps: int) -> dict[str, list[float]]:
    t0,y0,h = _validate(f,t0,y0,h,steps)
    ts=[t0]; ys=[y0]
    for _ in range(steps):
        t,y=ts[-1],ys[-1]
        k1=float(f(t,y)); k2=float(f(t+h/2,y+h*k1/2))
        k3=float(f(t+h/2,y+h*k2/2)); k4=float(f(t+h,y+h*k3))
        if not all(math.isfinite(v) for v in (k1,k2,k3,k4)):
            raise ValueError("f returned a non-finite slope")
        ts.append(t+h); ys.append(y+h*(k1+2*k2+2*k3+k4)/6)
    return {"t":ts,"y":ys}
