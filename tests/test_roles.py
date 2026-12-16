"""Input, edge, rejection, and hand-check coverage for roles A-G."""
import math

import numpy as np
import pytest

from numerical_monitor.data import clean_rows, error_report, generate_raw_rows
from numerical_monitor.differentiation import (
    backward_difference, central_difference, forward_difference,
    second_difference, step_study, validate_sample_grid,
)
from numerical_monitor.integration import simpson, trapz
from numerical_monitor.interpolation import interpolate
from numerical_monitor.ode import solve_euler, solve_rk4
from numerical_monitor.regression import fit_line
from numerical_monitor.roots import bisection, newton


# A: measurements and error reporting
def test_a_known_four_percent_error_is_accepted():
    result = error_report(104, 100, 5)
    assert result["absolute_error"] == 4
    assert result["relative_error"] == pytest.approx(.04)
    assert result["percent_error"] == pytest.approx(4)
    assert result["accepted"] is True


def test_a_over_tolerance_is_rejected():
    assert error_report(106,100,5)["accepted"] is False


def test_a_zero_reference_is_well_defined():
    assert error_report(0,0)["percent_error"] == 0
    assert math.isinf(error_report(1,0)["percent_error"])


def test_a_invalid_values_and_bad_gap_are_rejected():
    with pytest.raises(ValueError): error_report(float("nan"),1)
    rows=generate_raw_rows(); rows[0]["queue_raw_requests"]=""
    with pytest.raises(ValueError): clean_rows(rows)


# B: interpolation and extrapolation
def test_b_interpolation_matches_hand_calculation():
    r=interpolate(3,2,120,4,180)
    assert r["value"] == 150 and r["kind"] == "interpolation"


def test_b_outside_support_is_labeled_lower_confidence():
    r=interpolate(5,2,120,4,180)
    assert r["value"] == 210 and r["kind"] == "extrapolation"
    assert "lower confidence" in r["confidence_note"]


def test_b_repeated_abscissa_is_rejected():
    with pytest.raises(ValueError): interpolate(3,2,1,2,4)


def test_b_non_finite_input_is_rejected():
    with pytest.raises(ValueError): interpolate(float("nan"),0,1,2,3)


# C: least-squares trend
def test_c_fit_line_matches_exact_line():
    r=fit_line([0,1,2,3],[1,3,5,7])
    assert r["intercept"] == pytest.approx(1)
    assert r["slope"] == pytest.approx(2)
    assert r["sse"] == pytest.approx(0,abs=1e-25)


def test_c_single_point_is_rejected():
    with pytest.raises(ValueError): fit_line([1],[2])


def test_c_duplicate_or_unpaired_x_is_rejected():
    with pytest.raises(ValueError): fit_line([0,0,1],[2,3,4])
    with pytest.raises(ValueError): fit_line([0,1],[2])


def test_c_predictions_and_residuals_reconstruct_observations():
    x=[0,1,2,3]; y=[1,2,2,4]; r=fit_line(x,y)
    assert np.allclose(np.asarray(r["predicted"])+np.asarray(r["residuals"]),y)
    assert r["sse"] == pytest.approx(sum(v*v for v in r["residuals"]))


# D: threshold root location
def test_d_bisection_and_newton_find_same_linear_threshold():
    f=lambda x:2*x-10; df=lambda x:2
    b=bisection(f,0,8); n=newton(f,df,3)
    assert b["root"] == pytest.approx(5)
    assert n["root"] == pytest.approx(b["root"])


def test_d_bisection_rejects_no_sign_change():
    with pytest.raises(ValueError): bisection(lambda x:x*x+1,-1,1)


def test_d_bisection_endpoint_root_and_newton_zero_derivative():
    assert bisection(lambda x:x,0,2)["root"] == 0
    with pytest.raises(ValueError): newton(lambda x:x+1,lambda x:0,0)


def test_d_both_methods_compare_iterations_on_quadratic():
    f=lambda x:x*x-2; df=lambda x:2*x
    b=bisection(f,0,2,tol=1e-10); n=newton(f,df,1.5,tol=1e-10)
    assert b["root"] == pytest.approx(math.sqrt(2),abs=1e-9)
    assert n["root"] == pytest.approx(math.sqrt(2),abs=1e-9)
    assert n["iterations"] < b["iterations"]


# E: finite differences and h study
def test_e_difference_formulas_match_polynomial_values():
    assert forward_difference(1,4,1.5) == pytest.approx(2)
    assert backward_difference(1,4,1.5) == pytest.approx(2)
    assert central_difference(1,9,2) == pytest.approx(2)
    assert second_difference(1,4,9,2) == pytest.approx(.5)


def test_e_all_derivatives_reject_nonpositive_h():
    for fn,args in [(forward_difference,(1,2,0)),(backward_difference,(1,2,-1)),
                    (central_difference,(1,2,0)),(second_difference,(1,2,3,-.1))]:
        with pytest.raises(ValueError): fn(*args)


def test_e_grid_rejects_nonuniform_samples():
    with pytest.raises(ValueError): validate_sample_grid([0,1,2.1],[2,1,.5])


def test_e_refinement_reduces_central_error_for_smooth_decay():
    f=lambda x:math.exp(-x); df=lambda x:-math.exp(-x); d2=lambda x:math.exp(-x)
    rows=step_study(f,df,d2,.7,(1,.5,.1))
    assert rows[-1]["central_abs_error"] < rows[1]["central_abs_error"] < rows[0]["central_abs_error"]
    assert rows[0]["rounded_3dp"] != rows[0]["truncated_3dp"]


# F: total accumulated queue load
def test_f_trapezoid_and_simpson_match_exact_quadratic_integral():
    x=[0,1,2,3,4]; y=[v*v for v in x]
    assert simpson(x,y)["value"] == pytest.approx(64/3)
    assert trapz(x,y)["value"] == pytest.approx(22)


def test_f_odd_interval_count_is_rejected_by_simpson():
    with pytest.raises(ValueError): simpson([0,1,2,3],[0,1,4,9])


def test_f_nonuniform_or_duplicate_grid_is_rejected():
    with pytest.raises(ValueError): simpson([0,1,2.2],[0,1,4])
    with pytest.raises(ValueError): trapz([0,1,1],[0,1,4])


def test_f_trapezoid_accepts_nonuniform_grid():
    assert trapz([0,1,3],[0,1,1])["value"] == pytest.approx(2.5)


# G: complete ODE solvers
def test_g_euler_and_rk4_return_entire_trajectory_and_rk4_is_accurate():
    f=lambda t,y:-.2*y; exact=100*math.exp(-.2)
    e=solve_euler(f,0,100,.1,10); r=solve_rk4(f,0,100,.1,10)
    assert len(e["t"])==len(e["y"])==11
    assert abs(r["y"][-1]-exact) < abs(e["y"][-1]-exact)
    assert r["y"][-1] == pytest.approx(81.8731,abs=1e-3)


def test_g_smaller_step_reduces_euler_error():
    f=lambda t,y:-.2*y; exact=100*math.exp(-.4)
    coarse=solve_euler(f,0,100,.5,4); fine=solve_euler(f,0,100,.1,20)
    assert abs(fine["y"][-1]-exact)<abs(coarse["y"][-1]-exact)


def test_g_solver_rejects_bad_step_count_and_step_size():
    with pytest.raises(ValueError): solve_euler(lambda t,y:y,0,1,0,5)
    with pytest.raises(ValueError): solve_rk4(lambda t,y:y,0,1,.1,0)


def test_g_rk4_matches_exact_linear_growth_example():
    r=solve_rk4(lambda t,y:y,0,1,.1,1)
    assert r["y"][-1] == pytest.approx(1.1051708333)

