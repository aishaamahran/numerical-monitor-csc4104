# Authentic team Git contribution log

The brief requires each student to contribute under their own Git identity. The provided team names are Aisha Samir and Rola Hany. Their Git emails/accounts and assignment to the A-H roles have not been supplied. Do not invent these details; configure each actual identity before that member's commit.

```powershell
git init
git config user.name "ACTUAL STUDENT NAME"
git config user.email "ACTUAL STUDENT EMAIL"
git add numerical_monitor/data.py data/raw_data.csv data/data.csv data/data_card.json
git commit -m "A: data generation cleaning and error report"
```

Repeat for each person's own changed files and commit, using the actual student's identity. Do not reuse one person's identity for another. Suggested role mapping:

| Role | Files to stage | Commit subject |
|---|---|---|
| A | `numerical_monitor/data.py`, `scripts/generate_data.py`, `data/` | A: data generation cleaning and error report |
| B | `numerical_monitor/interpolation.py` | B: interpolation and extrapolation |
| C | `numerical_monitor/regression.py`, `outputs/queue_and_fit.svg` | C: least squares trend analysis |
| D | `numerical_monitor/roots.py` | D: threshold roots by bisection and Newton |
| E | `numerical_monitor/differentiation.py`, `outputs/step_sensitivity.svg` | E: finite differences and step study |
| F | `numerical_monitor/integration.py` | F: cumulative queue burden |
| G | `numerical_monitor/ode.py` | G: Euler and RK4 trajectories |
| H | `numerical_monitor/pipeline.py`, `main.py`, `tests/`, `README.md`, `docs/` | H: pipeline, tests and submission docs |

Before submission run `git log --format="%h %an <%ae> %s"` and verify all eight actual members appear. The current workspace has no real team roster; a truthful authorship history must be made by the students themselves.
