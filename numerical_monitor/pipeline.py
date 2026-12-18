"""End-to-end seven-link numerical monitoring pipeline."""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import numpy as np

from .data import (DECAY_RATE_PER_MIN, TRUE_INITIAL_REQUESTS, clean_dataset,
                   error_report, generate_dataset)
from .differentiation import (backward_difference, central_difference,
                              forward_difference, second_difference, step_study,
                              validate_sample_grid)
from .integration import simpson, trapz
from .interpolation import interpolate
from .ode import solve_euler, solve_rk4
from .regression import fit_line
from .roots import bisection, newton


def _read_clean(path: Path):
    with path.open(newline="",encoding="utf-8") as stream:
        source=list(csv.DictReader(stream))
    rows=[{"time_min":float(r["time_min"]),"queue_requests":float(r["queue_requests"]),
           "reference_requests":float(r["reference_requests"]),"status":r["status"]} for r in source]
    return ([r["time_min"] for r in rows], [r["queue_requests"] for r in rows],
            [r["reference_requests"] for r in rows], rows)


def run_pipeline(project_dir: str | Path) -> dict[str, object]:
    """Generate/reclean source data, run every numerical method, and save results."""
    root=Path(project_dir); data_dir=root/"data"; out_dir=root/"outputs"
    raw_path=data_dir/"raw_data.csv"; clean_path=data_dir/"data.csv"; card_path=data_dir/"data_card.json"
    if not raw_path.exists(): generate_dataset(raw_path)
    clean_dataset(raw_path,clean_path,card_path)
    t,q,qref,rows=_read_clean(clean_path)

    measured_at_bias=next(r for r in rows if math.isclose(r["time_min"],17.0))
    accuracy=error_report(measured_at_bias["queue_requests"],measured_at_bias["reference_requests"],5.0)

    missing_i=next(i for i,r in enumerate(rows) if r["status"]=="linearly interpolated")
    interpolation=interpolate(t[missing_i],t[missing_i-1],q[missing_i-1],t[missing_i+1],q[missing_i+1])
    interpolation.update({"reference":qref[missing_i],"absolute_error":abs(interpolation["value"]-qref[missing_i])})
    extra=interpolate(25.0,t[-2],q[-2],t[-1],q[-1])

    fit=fit_line(t,q)
    threshold=50.0
    line=lambda x: fit["intercept"]+fit["slope"]*x-threshold
    derivative=lambda _x: fit["slope"]
    br=bisection(line,t[0],t[-1],tol=1e-12)
    nr=newton(line,derivative,(t[0]+t[-1])/2,tol=1e-12)
    exact_crossing=math.log(TRUE_INITIAL_REQUESTS/threshold)/DECAY_RATE_PER_MIN
    roots={"limit_requests":threshold,"bisection":br,"newton":nr,
           "iteration_difference":abs(br["iterations"]-nr["iterations"]),
           "reference_crossing_min":exact_crossing,
           "linear_fit_crossing_abs_error_min":abs(float(br["root"])-exact_crossing),
           "interpretation":"The threshold is crossed in the fitted straight-line trend; this is not an extrapolation of the exponential ODE."}

    # Three point derivative estimates at t=10 on the analytic reference, across three h values.
    f=lambda x: TRUE_INITIAL_REQUESTS*math.exp(-DECAY_RATE_PER_MIN*x)
    df=lambda x: -DECAY_RATE_PER_MIN*f(x)
    d2f=lambda x: DECAY_RATE_PER_MIN**2*f(x)
    study=step_study(f,df,d2f,10.0,(1.0,0.5,0.1))
    i20=next(i for i,x in enumerate(t) if math.isclose(x,10.0))
    grid_h=validate_sample_grid(t,q)
    diff={"at_time_min":t[i20],"h_min":grid_h,
          "forward_requests_per_min":forward_difference(q[i20],q[i20+1],grid_h),
          "backward_requests_per_min":backward_difference(q[i20-1],q[i20],grid_h),
          "central_requests_per_min":central_difference(q[i20-1],q[i20+1],grid_h),
          "second_requests_per_min2":second_difference(q[i20-1],q[i20],q[i20+1],grid_h),
          "step_study":study,"step_study_reference_derivative":df(10.0),
          "step_study_reference_second_derivative":d2f(10.0)}

    energy_trap=trapz(t,q); energy_simp=simpson(t,q)
    # Queue burden has requests x minutes units (not physical energy).
    integral={"trapezoid":energy_trap,"simpson":energy_simp,
              "exact_reference":TRUE_INITIAL_REQUESTS*(1-math.exp(-DECAY_RATE_PER_MIN*t[-1]))/DECAY_RATE_PER_MIN,
              "unit":"request-minutes","trapezoid_abs_error":abs(energy_trap["value"]-TRUE_INITIAL_REQUESTS*(1-math.exp(-DECAY_RATE_PER_MIN*t[-1]))/DECAY_RATE_PER_MIN),
              "simpson_abs_error":abs(energy_simp["value"]-TRUE_INITIAL_REQUESTS*(1-math.exp(-DECAY_RATE_PER_MIN*t[-1]))/DECAY_RATE_PER_MIN)}

    model=lambda _time,y: -DECAY_RATE_PER_MIN*y
    ode={"model":"dQ/dt = -0.05 Q; Q(0) = first cleaned observation; rate estimated from documented synthetic generating process",
         "rate_per_min":DECAY_RATE_PER_MIN,"h_comparisons":[]}
    initial=q[0]
    for h in (0.5,0.1):
        steps=round(10.0/h); exact=[initial*math.exp(-DECAY_RATE_PER_MIN*x) for x in [i*h for i in range(steps+1)]]
        eu=solve_euler(model,0.0,initial,h,steps); rk=solve_rk4(model,0.0,initial,h,steps)
        ode["h_comparisons"].append({"h_min":h,"euler":eu,"rk4":rk,"exact":exact,
                                     "euler_final_abs_error":abs(eu["y"][-1]-exact[-1]),
                                     "rk4_final_abs_error":abs(rk["y"][-1]-exact[-1]),
                                     "comparison_time_min":10.0})

    results={"project":"CSC4104 Integrated Numerical Monitor","data":{"count":len(t),"start_min":t[0],"end_min":t[-1],"step_min":grid_h,"missing_value_count":sum(r["status"]=="linearly interpolated" for r in rows)},
             "measurement_quality":accuracy,"interpolation":interpolation,"extrapolation":extra,
             "linear_fit":{"intercept_requests":fit["intercept"],"slope_requests_per_min":fit["slope"],"sse_requests_squared":fit["sse"],"predicted":fit["predicted"],"residuals":fit["residuals"],"interpretation":fit["interpretation"]},
             "threshold_decision":roots,"finite_differences":diff,"accumulation":integral,"ode_forecast":ode,
             "decision_memo":("Estimated queue is below the 50-request service threshold by approximately "+f"{br['root']:.2f} min in the global linear trend. The generating-model crossing is {exact_crossing:.2f} min; the {abs(float(br['root']) - exact_crossing):.2f} min discrepancy shows model-form sensitivity. Use the local trend for a conservative operational alert, and validate with more real samples before acting.")}
    out_dir.mkdir(parents=True,exist_ok=True)
    (out_dir/"results.json").write_text(json.dumps(results,indent=2),encoding="utf-8")
    _write_summary_csv(out_dir/"summary.csv",results)
    _write_plot_svg(out_dir/"queue_and_fit.svg",t,q,fit["intercept"],fit["slope"],threshold)
    _write_step_svg(out_dir/"step_sensitivity.svg",study,df(10.0))
    return results


def _write_summary_csv(path: Path,r:dict[str,object]):
    entries=[("samples",r["data"]["count"],"count"),("missing interpolated",r["data"]["missing_value_count"],"count"),
             ("4% reading accepted",r["measurement_quality"]["accepted"],"boolean"),
             ("interpolation estimate",r["interpolation"]["value"],"requests"),
             ("extrapolation estimate",r["extrapolation"]["value"],"requests"),
             ("least-squares slope",r["linear_fit"]["slope_requests_per_min"],"requests/min"),
             ("50-request linear crossing",r["threshold_decision"]["bisection"]["root"],"min"),
             ("integrated queue burden",r["accumulation"]["simpson"]["value"],"request-minutes")]
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f); w.writerow(["result","value","unit"]); w.writerows(entries)


def _write_plot_svg(path:Path,t,q,a,b,threshold):
    W,H=900,520; L,R,T,B=82,34,38,66; pw=W-L-R; ph=H-T-B
    xmin,xmax=min(t),max(t); ymin,ymax=0,max(q)*1.12
    X=lambda x:L+(x-xmin)/(xmax-xmin)*pw
    Y=lambda y:T+ph-(y-ymin)/(ymax-ymin)*ph
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
           '<rect width="100%" height="100%" fill="#f8fafc"/>',
           '<text x="82" y="26" font-family="Arial" font-size="19" font-weight="bold" fill="#172554">Queue observations and least-squares trend</text>']
    for j in range(6):
        y=ymax*j/5; yy=Y(y); parts.append(f'<line x1="{L}" y1="{yy:.1f}" x2="{W-R}" y2="{yy:.1f}" stroke="#dbe3ee"/>')
        parts.append(f'<text x="{L-12}" y="{yy+4:.1f}" text-anchor="end" font-family="Arial" font-size="12" fill="#475569">{y:.0f}</text>')
        x=xmin+(xmax-xmin)*j/5; xx=X(x); parts.append(f'<line x1="{xx:.1f}" y1="{T}" x2="{xx:.1f}" y2="{T+ph}" stroke="#edf1f6"/>')
        parts.append(f'<text x="{xx:.1f}" y="{H-38}" text-anchor="middle" font-family="Arial" font-size="12" fill="#475569">{x:.0f}</text>')
    yy=Y(threshold); parts.append(f'<line x1="{L}" y1="{yy:.1f}" x2="{W-R}" y2="{yy:.1f}" stroke="#dc2626" stroke-dasharray="8 6" stroke-width="2"/>')
    parts.append(f'<text x="{W-R-4}" y="{yy-7:.1f}" text-anchor="end" font-family="Arial" font-size="12" fill="#b91c1c">50-request limit</text>')
    pts=' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in zip(t,q)); parts.append(f'<polyline points="{pts}" fill="none" stroke="#2563eb" stroke-width="2" opacity="0.65"/>')
    for x,y in zip(t,q): parts.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="3" fill="#1d4ed8"/>')
    fitpts=' '.join(f'{X(xmin+(xmax-xmin)*j/100):.1f},{Y(a+b*(xmin+(xmax-xmin)*j/100)):.1f}' for j in range(101))
    parts.append(f'<polyline points="{fitpts}" fill="none" stroke="#f97316" stroke-width="3"/>')
    parts.append(f'<line x1="{L}" y1="{T+ph}" x2="{W-R}" y2="{T+ph}" stroke="#334155"/><line x1="{L}" y1="{T}" x2="{L}" y2="{T+ph}" stroke="#334155"/>')
    parts += [f'<text x="{L+pw/2:.0f}" y="{H-8}" text-anchor="middle" font-family="Arial" font-size="14" fill="#334155">Time (minutes)</text>',
              f'<text x="20" y="{T+ph/2:.0f}" transform="rotate(-90 20 {T+ph/2:.0f})" text-anchor="middle" font-family="Arial" font-size="14" fill="#334155">Queued requests</text>',
              f'<text x="{L+12}" y="{T+20}" font-family="Arial" font-size="12" fill="#1d4ed8">observations</text>',
              f'<line x1="{L+110}" y1="{T+16}" x2="{L+140}" y2="{T+16}" stroke="#f97316" stroke-width="3"/><text x="{L+146}" y="{T+20}" font-family="Arial" font-size="12" fill="#334155">linear least-squares fit</text>',
              '</svg>']
    path.write_text('\n'.join(parts),encoding='utf-8')


def _write_step_svg(path:Path,rows,exact):
    W,H=760,400; L,R,T,B=80,30,38,64; vals=[r["central_abs_error"] for r in rows]; ymax=max(vals)*1.25 or 1
    points=[]
    for i,row in enumerate(rows):
        x=L+i*(W-L-R)/(len(rows)-1); y=T+(H-T-B)*(1-row["central_abs_error"]/ymax); points.append((x,y))
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">','<rect width="100%" height="100%" fill="#f8fafc"/>',
         '<text x="80" y="25" font-family="Arial" font-size="18" font-weight="bold" fill="#172554">Central difference error by step size</text>']
    for j in range(5):
        y=T+j*(H-T-B)/4; v=ymax*(1-j/4); svg.append(f'<line x1="{L}" y1="{y:.1f}" x2="{W-R}" y2="{y:.1f}" stroke="#dbe3ee"/><text x="{L-10}" y="{y+4:.1f}" text-anchor="end" font-family="Arial" font-size="11" fill="#475569">{v:.2e}</text>')
    svg.append('<polyline points="'+' '.join(f'{x:.1f},{y:.1f}' for x,y in points)+'" fill="none" stroke="#7c3aed" stroke-width="3"/>')
    for (x,y),r in zip(points,rows):
        svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="#7c3aed"/><text x="{x:.1f}" y="{H-37}" text-anchor="middle" font-family="Arial" font-size="12" fill="#334155">h={r["h"]:g}</text>')
    svg+=['<text x="380" y="382" text-anchor="middle" font-family="Arial" font-size="13" fill="#334155">Step h (minutes; categorical spacing)</text>','</svg>']
    path.write_text('\n'.join(svg),encoding='utf-8')
