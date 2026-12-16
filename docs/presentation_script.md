# 12-minute presentation script

The brief has a timing conflict: eight members x two minutes is 16 minutes, but the presentation must total 10-12 minutes. This script chooses the 12-minute total and gives each role one focused speaking segment. Please confirm the instructor's preference.

## 00:00-01:00 | opening (Member H)

We built one numerical workflow around a server request queue. It answers when a queue is expected to fall below 50 requests, but keeps method and model error visible. The shared synthetic dataset has 49 readings every half minute from 0 through 24 minutes, with one missing value and one injected known measurement error.

## 01:00-02:00 | pipeline (Member H)

The chain is prepare, estimate, differentiate, integrate or model, validate, and decide. Every role consumes the same cleaned series. Raw data is preserved; the reference truth is only used to check accuracy after estimates are calculated.

## 02:00-03:00 | A, data quality

The reproducible generator uses Q(t)=100e^-0.05t, seed 4104 and 0.75 percent Gaussian noise. We keep the original 49 rows. The intentionally missing eight-minute sample is interpolated and marked. A separate reading has a known plus four percent bias: its measured error is 4 percent, so it passes the stated five percent tolerance. The synthetic truth is not used to feed the methods.

## 03:00-04:00 | B, interpolation

At eight minutes, linear interpolation estimates 67.206 requests, compared with 67.032 in the generated truth. At 25 minutes, the estimate is extrapolation and is explicitly lower confidence. The code rejects repeated time coordinates and invalid numbers.

## 04:00-05:00 | C, trend

The least-squares fit gives intercept 92.421 requests and slope -2.835 requests per minute, with SSE 495.50 requests squared. Residuals and predictions are kept, and the plot overlays observations, fitted trend and 50-request limit. This line summarizes a curved process; it is not the ODE model.

## 05:00-06:00 | D, threshold

Bisection and Newton both locate the fitted line's 50-request crossing at about 14.97 minutes. We report iteration counts and residuals. Bisection rejects an interval without a sign change. The exact synthetic decay crosses at 13.86 minutes, so the line's model-form error is about 1.10 minutes.

## 06:00-07:00 | E, rates

At ten minutes and a half-minute step, our data-based central difference is -3.4973 requests per minute. We also implement forward, backward and second differences. An h study at one, half and one tenth minute compares central and second difference with exact derivatives, showing rounding and truncation separately. Nonpositive h and nonuniform grids are rejected.

## 07:00-08:00 | F, accumulation

Integrating the queue over 24 minutes gives accumulated burden in request-minutes. Trapezoid reports 1398.64; Simpson reports 1398.26. Both are compared with the exact synthetic integral. Simpson requires equal spacing and an even number of intervals, so the odd-interval test fails safely.

## 08:00-09:00 | G, forecast

We solve dQ/dt equals minus 0.05 Q, starting from the first cleaned observation. Euler and RK4 each return their full path and are compared with the exact decay at ten minutes using h equal to 0.5 and 0.1. The refined Euler error falls, and RK4 is more accurate in this smooth test case.

## 09:00-10:00 | H, engineering

The main program ties the seven links together. Input validation and reporting are separated from the method functions. NumPy is used for vector work and least squares only; the root solvers, differences, quadrature and ODE methods are direct implementations. Tests include hand-checkable values, invalid inputs, exact comparisons and pipeline output generation.

## 10:00-11:00 | whole-team evidence

The full package includes raw and cleaned CSV files, a data card, JSON results, a summary CSV, two SVG plots, a twelve-page report with full cleaned-data appendix, a twelve-slide deck, a five-minute role defense guide, test suite, and team assessment sheet. Each reported result includes units and limitations. Our working software run and tests are recorded separately from claims about real service behavior.

## 11:00-12:00 | close and decision

For this synthetic case, use approximately 15 minutes as a trend-based alert, not as a service guarantee. The difference between the line crossing and exact decay crossing shows model uncertainty can dominate numeric solver precision. Real deployment needs actual queue measurements, rate estimation, threshold validation, and continued monitoring. Thank you.

## Team speaking assignment

Members A-G deliver their role segments (03:00-10:00); member H handles the opening, pipeline, integration evidence and conclusion. The slot should be adjusted if the instructor confirms the alternative 16-minute duration.
