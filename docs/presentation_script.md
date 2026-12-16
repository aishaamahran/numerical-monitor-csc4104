# 12-minute presentation script

The actual team has two students: Aisha Samir and Rola Hany. Suggested split: Aisha presents roles A-D and Rola presents E-H. This is a proposed speaking division, not a claim about who authored each source file. The brief describes an eight-person team, so ask the instructor to approve the two-person team. It also asks for 10-12 minutes total and two minutes for each of eight members (16 minutes); confirm the required duration.

## 00:00-01:00 | opening (Aisha and Rola)

We built one numerical workflow around a server request queue. It estimates when the queue falls below 50 requests, while keeping method and model error visible. The shared synthetic dataset has 49 readings every half minute from 0 to 24 minutes, with one missing observation and one known measurement error.

## 01:00-02:00 | pipeline (Aisha and Rola)

The chain is prepare, estimate, differentiate, integrate or model, validate, and decide. Every work package uses the same cleaned series. We preserve raw data, and use its synthetic reference only to check estimates after calculation.

## 02:00-03:00 | Role A, data quality (Aisha)

The reproducible generator uses Q(t)=100e^-0.05t, seed 4104 and 0.75 percent Gaussian noise. We preserve all original rows. The intentionally missing eight-minute sample is interpolated and marked. A separate reading has a known plus four percent bias; its error is 4 percent, so it passes the five percent tolerance. The synthetic truth is never fed into the numerical methods.

## 03:00-04:00 | Role B, interpolation (Aisha)

At eight minutes, linear interpolation estimates 67.206 requests, compared with 67.032 in the generated truth. At 25 minutes, the estimate is extrapolation and lower confidence. Repeated time coordinates and invalid numbers are rejected.

## 04:00-05:00 | Role C, trend (Aisha)

The least-squares fit gives intercept 92.421 requests and slope -2.835 requests per minute, with SSE 495.50 requests squared. We retain predictions and residuals. This straight line summarizes a curved process; it is not the ODE model.

## 05:00-06:00 | Role D, threshold (Aisha)

Bisection and Newton locate the fitted line's 50-request crossing at about 14.97 minutes. We report iterations and residuals, and reject bisection intervals without a sign change. The exact synthetic decay crosses at 13.86 minutes; the line's model-form error is about 1.10 minutes.

## 06:00-07:00 | Role E, rates (Rola)

At ten minutes and a half-minute step, the data-based central difference is -3.4973 requests per minute. We also implement forward, backward and second differences. A three-h study compares central and second differences with exact derivatives and shows rounding versus truncation. Nonpositive h and nonuniform grids are rejected.

## 07:00-08:00 | Role F, accumulation (Rola)

Integrating the queue over 24 minutes gives accumulated burden in request-minutes. Trapezoid reports 1398.64; Simpson reports 1398.26. Both are compared with the exact synthetic integral. Simpson requires equal spacing and an even interval count.

## 08:00-09:00 | Role G, forecast (Rola)

We solve dQ/dt = -0.05 Q from the first cleaned observation. Euler and RK4 each return the full path and are compared with the exact decay at ten minutes, using h=0.5 and 0.1. A smaller Euler step reduces error, and RK4 is more accurate in this smooth example.

## 09:00-10:00 | Role H, engineering (Rola)

The main program integrates the seven method links. Validation and reporting are separated from computations. NumPy is used for vector work and least squares only; root solvers, differences, quadrature and ODE methods are direct implementations. Tests include hand checks, invalid inputs, exact comparisons and output generation.

## 10:00-11:00 | evidence (Aisha and Rola)

The package includes original and cleaned CSV files, a data card, JSON and CSV results, SVG plots, the twelve-page report, twelve-slide deck, role defense guide, and tests. Results carry units and limitations. Our synthetic evidence does not claim real production performance.

## 11:00-12:00 | close and decision (Aisha and Rola)

For this synthetic case, use about 15 minutes as a trend-based alert, not a service guarantee. The difference between the line and exact decay crossings shows model uncertainty can dominate solver precision. Real deployment needs system measurements, rate estimation, threshold validation, and ongoing monitoring. Thank you.

## Team speaking assignment

Suggested division: Aisha presents roles A-D (02:00-06:00); Rola presents roles E-H (06:00-10:00); both share the introduction, integration evidence and close (about six minutes each). This is a presentation plan, not a verified record of past file authorship. The two-person team should obtain instructor approval because the written brief describes an eight-member team.
