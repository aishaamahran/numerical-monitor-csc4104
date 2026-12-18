import json

from numerical_monitor.pipeline import run_pipeline


def test_h_integrated_pipeline_writes_all_deliverables(tmp_path):
    result=run_pipeline(tmp_path)
    assert result["data"]["count"] == 49
    assert result["data"]["missing_value_count"] == 1
    assert result["measurement_quality"]["accepted"] is True
    assert result["interpolation"]["kind"] == "interpolation"
    assert result["extrapolation"]["kind"] == "extrapolation"
    assert result["threshold_decision"]["bisection"]["converged"]
    assert result["threshold_decision"]["newton"]["converged"]
    assert len(result["ode_forecast"]["h_comparisons"]) == 2
    assert (tmp_path/"data"/"raw_data.csv").exists()
    assert (tmp_path/"data"/"data.csv").exists()
    assert json.loads((tmp_path/"outputs"/"results.json").read_text())["accumulation"]["unit"] == "request-minutes"
    assert (tmp_path/"outputs"/"queue_and_fit.svg").exists()
    assert (tmp_path/"outputs"/"step_sensitivity.svg").exists()
    expected_gap = f"{result['threshold_decision']['linear_fit_crossing_abs_error_min']:.2f} min discrepancy"
    assert expected_gap in result["decision_memo"]
