# Requirements traceability checklist

The project brief is the assignment source. Lecture 9 informs the integrated pipeline and server-queue topic, but its examples do not override the brief. Items below distinguish explicit deliverables from project interpretations.

## Assignment requirements

- [x] Eight role-specific tasks A-H, with one Python function/module per numerical link.
- [x] README, report, and slides distinguish the eight required work packages from the actual two-person team.
- [x] One shared measurement series; 49 deterministic fixed-step samples (within required 40-60), units and source provenance recorded.
- [x] Synthetic data script; documented noise, one missing sample, and a known 4% reading error.
- [x] Preserve generated raw data before cleaning; provide cleaned `data.csv` and data card.
- [x] A: absolute, relative, percent error and tolerance decision; validation tests.
- [x] B: interpolation vs extrapolation, repeated x rejection, one inside and one outside estimate.
- [x] C: least-squares intercept/slope, predictions, residuals, SSE, plot and unit interpretation.
- [x] D: bisection/Newton, iteration comparison, bad-sign-change rejection, threshold-crossing estimate.
- [x] E: forward/backward/central first differences, second difference, positive h validation, equally-spaced data check, three-h comparison, rounding/truncation comparison.
- [x] F: trapezoid and Simpson, equal spacing check for Simpson, odd-interval rejection, correct request-minute unit.
- [x] G: complete Euler/RK4 trajectories, h=0.5 and h=0.1 comparisons, exact-solution error.
- [x] H: integrated `main.py`, shared pipeline, broad pytest suite, README and generated artifacts.
- [x] Every reported numerical value has method/context, units where applicable, and error/limitation discussion.
- [x] Methods are implemented manually; NumPy only for vectorized work and least squares. No SciPy solvers/integrators.
- [x] Include clean data table, formulas and intermediate evidence, code, comparison tables/plots, units, error analysis and decision memo.
- [x] Report is 12 pages: collective introduction, eight role pages, collective conclusion, and full cleaned-data appendix.
- [x] Slide deck is 12 slides; timed script targets the allowed 12-minute total.
- [x] Five-minute individual role defense guide addresses the oral-explanation rubric.
- [x] AI assistance is disclosed; each team member is instructed to review and explain assigned code.
- [x] Include ready-to-fill team assessment rubric sheet (`docs/team_assessment.csv`).

## Instructor brief constraints requiring real team action

- [ ] Record a genuine commit from each actual member. Current history is authored by Aisha's account only; Rola still needs to commit using her own GitHub identity. Do not fabricate contributor history.
- [ ] Resolve presentation timing with instructor: eight x two minutes is 16 minutes, which conflicts with the 10-12 minute total. Included script is 12 minutes, with dedicated role turns.
- [x] Include the provided team member names, Aisha Samir and Rola Hany, in the report, presentation, and project documentation.
- [ ] Confirm the proposed speaking split (Aisha: A-D; Rola: E-H) with the team before presenting.
- [ ] Actual team size is 2, while the brief specifies 8 members. Obtain instructor approval or accommodation; the software implements all A-H work packages but cannot satisfy the eight-person roster requirement.

## Lecture 9 alignment

- [x] Sequence: prepare -> interpolate -> differentiate -> integrate/model -> validate -> decide.
- [x] Lecture's queue state, decay ODE, units, exact comparison, and model assumptions are reflected.
- [x] Lecture examples are referenced as conceptual support; project-specific generated data and parameters are separately disclosed.
