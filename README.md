# CSC4104 Integrated Numerical Monitor

**Team project:** From raw server queue observations to a defensible threshold decision  
**Course:** CSC4104 Numerical Methods  
**Language:** Python 3.10+  
**Team members:** Aisha Samir; Rola Hany  
**Data:** reproducible 49-sample synthetic queue series, 0.5-minute spacing

**Public GitHub repository:** [aishaamahran/numerical-monitor-csc4104](https://github.com/aishaamahran/numerical-monitor-csc4104)

## Project scope

The pipeline joins the seven individual numerical-method roles A-G, with role H providing integration and quality. The shared system variable is the number of queued requests, measured at half-minute intervals from 0 through 24 minutes. This choice follows the Lecture 9 server queue example. It avoids presenting request-minutes as physical energy: the accumulated quantity is clearly labeled queue burden in request-minutes.

The generator uses the documented synthetic truth `Q(t) = 100 exp(-0.05 t)` requests, seed 4104, and multiplicative Gaussian measurement noise (standard deviation 0.75%). It records one missing value at 8 minutes and injects a known +4% bias at 17 minutes. `raw_data.csv` is preserved; cleaning creates `data.csv` with a single interior linear interpolation. `reference_requests` is ground truth for evaluation only and is never passed into the numerical methods.

## Install and run

From this folder:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python main.py
python -m pytest
python scripts/build_deliverables.py
```

Alternatively, install just the runtime requirement with `python -m pip install numpy`, then run `python main.py`. The report and slides require `reportlab` and `python-pptx`; tests require `pytest`.

`main.py` is run from any directory using its own project path. It creates data files on first run, reruns the deterministic cleaning and pipeline, and writes `outputs/results.json`, `outputs/summary.csv`, and two standalone SVG figures. It does not overwrite the raw source file if one already exists.

## Pipeline and individual responsibilities

| Member | Responsibility | Module and key output |
|---|---|---|
| A | Generate/preserve data, clean one missing observation, quantify known error | `data.py`: `error_report`; data card and raw/clean CSV |
| B | Linear interpolation and labeled extrapolation | `interpolation.py`: `interpolate` |
| C | Least-squares trend, predictions, residuals, SSE | `regression.py`: `fit_line` |
| D | Threshold crossing by bisection and Newton | `roots.py`: `bisection`, `newton` |
| E | Forward, backward, central and second differences; h study | `differentiation.py` |
| F | Composite trapezoid and Simpson integration | `integration.py`: `trapz`, `simpson` |
| G | Complete Euler and RK4 trajectories | `ode.py`: `solve_euler`, `solve_rk4` |
| H | Validate integration, tests, docs, report and presentation | `pipeline.py`, `main.py`, `tests/`, `scripts/` |

NumPy is used for vectorized construction and `numpy.linalg.lstsq` only. Bisection, Newton, finite differences, quadrature, Euler and RK4 are implemented directly; SciPy numerical solver/integration functions are not used.

## Reproducible outputs

- `data/raw_data.csv`: original 49 generated rows, including the documented missing reading and reference series.
- `data/data.csv`: cleaned measurements and per-row observed/interpolated status.
- `data/data_card.json`: source, units, seed, generation model, edits and limitations.
- `outputs/results.json`: full numerical results, residuals, root iterations, errors and ODE paths.
- `outputs/summary.csv`: concise labeled decision metrics.
- `outputs/queue_and_fit.svg`, `outputs/step_sensitivity.svg`: generated figures.
- `docs/team_report.pdf`: twelve-page report (introduction, one page per role, conclusion, full clean-data appendix).
- `docs/presentation.pptx`: twelve-slide presentation.
- `docs/presentation_script.md`: timed speaking script, one segment per team member.
- `docs/oral_defense_guide.md`: five-minute individual explanation outline for each role.
- `docs/requirements_checklist.md`: traceability to the brief and identified conflict.
- `docs/git_contribution_template.md`: authentic per-member commit instructions/template.
- `docs/github_setup.md`: repository connection and safe push instructions.

## Important interpretation

For the generated data, the 4% reading is accepted against the 5% tolerance. The missing observation at 8 minutes is linearly interpolated. A least-squares straight line crosses 50 requests at about 14.97 minutes; the generating exponential crosses at about 13.86 minutes. That difference is a material model-form limitation, so the recommendation is to treat the linear result as a trend alert, not a calibrated service guarantee. Integrals have units of request-minutes. Queue counts are treated continuously for numerical methods.

## Presentation timing conflict in the brief

The brief asks both for a total presentation of 10-12 minutes and for two minutes per each of eight members (16 minutes). Both cannot hold simultaneously. The included script targets 12 minutes total and gives each member a dedicated speaking segment; confirm the instructor's preferred timing before presenting.

## Git contribution record

The brief asks for commits under each student's own name. The provided team members are Aisha Samir and Rola Hany. Git emails/accounts and mapping to the eight A-H assignment roles were not provided, so no commit history or role ownership has been fabricated. Use `docs/git_contribution_template.md` and have each actual member commit their role work with their configured Git identity.

## AI disclosure

AI assistance was used to draft and organize project code, documentation, tests, and presentation materials. Team members should review each assigned function, run the tests, and be prepared to explain the implementation, assumptions, error behavior, and limitations. The numerical formulas were checked against hand-calculable cases and an exact synthetic reference; the test results are in `docs/test_results.txt`.
