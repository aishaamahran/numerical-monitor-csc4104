# Individual oral defense guide (five minutes per person)

The actual team has two students, Aisha Samir and Rola Hany. The brief's role pages A-H are work packages, not eight people. Suggested five-minute individual defenses: Aisha covers roles A-D (about one minute per role); Rola covers roles E-H (about one minute per role), then use the remaining time to connect the methods and discuss one failure/limitation. The detailed role notes below are preparation references, not a claim about who authored each file. Confirm the speaking split with the team and get instructor approval for a two-person team because the brief describes eight members.

## A - Data and error report

1. **0:00-1:00 - Data provenance:** explain the seeded generator, 49 samples, 0.5-minute spacing, requests unit, 0.75% noise, missing sample, known +4% bias, and preserved raw file.
2. **1:00-2:00 - Cleaning:** show how the 8-minute interior gap uses adjacent values; distinguish observed from interpolated rows and explain why the reference column is validation only.
3. **2:00-3:00 - Function walkthrough:** define measured/reference/tolerance and explain absolute, relative, and percentage error plus acceptance decision.
4. **3:00-4:00 - Hand check:** for measured 104 and reference 100, derive absolute error 4, relative error 0.04, percentage 4%, and acceptance at 5%.
5. **4:00-5:00 - Failure cases:** zero reference, non-finite values, invalid tolerance, and unsupported missing-value cases; state that synthetic provenance differs from real monitoring data.

## B - Interpolation and extrapolation

1. **0:00-1:00 - Need:** explain why the isolated missing sensor value can be estimated and what local linearity assumes.
2. **1:00-2:00 - Formula:** derive `y = y1 + (y2-y1)(x-x1)/(x2-x1)` and define its inputs and units.
3. **2:00-3:00 - Hand check:** use 120 ms at 2 min and 180 ms at 4 min to derive 150 ms at 3 min; relate this to the queue's 8-minute gap.
4. **3:00-4:00 - Output and confidence:** show the inside-range estimate and the 25-minute extrapolated value; explain why confidence drops outside support.
5. **4:00-5:00 - Failure cases:** repeated abscissas, reversed bounds, non-finite values, and spikes hidden between observations.

## C - Least-squares trend

1. **0:00-1:00 - Model:** define `Q_hat(t)=a+b*t`; explain intercept and slope units.
2. **1:00-2:00 - Fit walkthrough:** explain the design matrix and why NumPy least squares is the permitted library call.
3. **2:00-3:00 - Residuals:** define observed minus predicted, then SSE as the sum of squared residuals; distinguish SSE units.
4. **3:00-4:00 - Evidence:** interpret the fitted slope, plot and trend crossing; explain why this global line is not the exponential decay law.
5. **4:00-5:00 - Failure cases:** unequal lengths, too few points, duplicate x, non-finite observations, and sensitivity to outliers/model form.

## D - Bisection and Newton

1. **0:00-1:00 - Decision equation:** set `g(t)=Q_fit(t)-50`; a root is the threshold time.
2. **1:00-2:00 - Bisection:** explain sign-changing bracket and interval halving; state the convergence condition and iteration count.
3. **2:00-3:00 - Newton:** derive `t_next=t-g(t)/g_prime(t)` and explain the starting guess and derivative requirement.
4. **3:00-4:00 - Compare:** show both results and residuals; compare with the exact synthetic exponential crossing and explain the model-form gap.
5. **4:00-5:00 - Failure cases:** no sign change, zero derivative, non-finite function values, poor starting guess, and max-iteration non-convergence.

## E - Finite differences

1. **0:00-1:00 - Question and units:** define a local rate in requests/minute and curvature in requests/minute squared.
2. **1:00-2:00 - Formula comparison:** explain forward, backward, central, and second difference formulas; central uses both neighboring points.
3. **2:00-3:00 - Hand check:** evaluate a simple quadratic with a positive h; explain why its central difference is accurate for a linear derivative.
4. **3:00-4:00 - h study:** interpret h=1, 0.5, 0.1 results, absolute error, rounding versus truncation, and eventual floating-point cancellation.
5. **4:00-5:00 - Failure cases:** h<=0, irregular grid, endpoints lacking neighbors, noise amplification, and the difference between rounding and truncation.

## F - Numerical integration

1. **0:00-1:00 - Accumulated quantity:** explain why integrating requests over minutes gives request-minutes, not energy.
2. **1:00-2:00 - Trapezoid:** derive a panel area and explain the composite sum; note support for a nonuniform grid.
3. **2:00-3:00 - Simpson:** explain alternating 4/2 weights, equal-spacing requirement, and even interval count.
4. **3:00-4:00 - Results:** compare both numerical totals with the exact synthetic integral and explain absolute error.
5. **4:00-5:00 - Failure cases:** mismatched arrays, duplicate x, insufficient observations, Simpson unequal spacing, and an odd interval count.

## G - ODE solvers

1. **0:00-1:00 - Model:** define queue state, time units, `dQ/dt=-0.05Q`, initial condition, and exact solution.
2. **1:00-2:00 - Euler:** explain one slope update and how the whole trajectory is stored.
3. **2:00-3:00 - RK4:** explain four stage slopes and weighted update without relying on a library solver.
4. **3:00-4:00 - Comparison:** show h=0.5 and h=0.1 errors at 10 minutes against the exact reference; discuss refinement and units.
5. **4:00-5:00 - Failure cases:** nonpositive h, invalid step count, non-finite slopes, and why real service behavior may not follow exponential decay.

## H - Integration and quality

1. **0:00-1:00 - Architecture:** trace `main.py` into the pipeline and show where each role function is called.
2. **1:00-2:00 - Contracts:** explain shared data, returned context, validation boundaries, units, and error reporting.
3. **2:00-3:00 - Tests:** show valid, boundary, rejected and hand/reference tests for the seven method roles, plus the integrated output test.
4. **3:00-4:00 - Reproduction:** run `python main.py`, then `python -m pytest`; identify generated CSV, JSON and chart artifacts.
5. **4:00-5:00 - Limits and ethics:** disclose AI assistance, model/data limitations, timing conflict, and why actual student commit authorship must be authentic.
