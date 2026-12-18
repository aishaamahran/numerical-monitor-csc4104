"""Build the twelve-page report, twelve-slide deck, and timed presentation script."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.platypus import Paragraph
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

NAVY=colors.HexColor("#10213B"); BLUE=colors.HexColor("#2563EB"); TEAL=colors.HexColor("#0F766E")
PALE=colors.HexColor("#F3F6FA"); MUTED=colors.HexColor("#526174"); ORANGE=colors.HexColor("#EA7A22")
INK=colors.HexColor("#172033"); WHITE=colors.white
W,H=A4

def styles():
    return {
      "body":ParagraphStyle("body",fontName="Helvetica",fontSize=9.2,leading=13.1,textColor=INK,spaceAfter=6),
      "small":ParagraphStyle("small",fontName="Helvetica",fontSize=8,leading=10.5,textColor=MUTED),
      "title":ParagraphStyle("title",fontName="Helvetica-Bold",fontSize=22,leading=26,textColor=NAVY),
      "h2":ParagraphStyle("h2",fontName="Helvetica-Bold",fontSize=12,leading=15,textColor=BLUE,spaceBefore=4,spaceAfter=5),
      "center":ParagraphStyle("center",fontName="Helvetica",fontSize=10,leading=14,textColor=INK,alignment=TA_CENTER),
    }

S=styles()

def paragraph(c,text,x,y,width,style="body"):
    p=Paragraph(text,S[style]); ww,hh=p.wrap(width, H)
    p.drawOn(c,x,y-hh)
    return y-hh

def heading(c,title,kicker,page):
    c.setFillColor(PALE); c.rect(0,H-78,W,78,fill=1,stroke=0)
    c.setFillColor(BLUE); c.setFont("Helvetica-Bold",8); c.drawString(42,H-26,kicker.upper())
    c.setFillColor(NAVY); c.setFont("Helvetica-Bold",20); c.drawString(42,H-54,title)
    c.setStrokeColor(colors.HexColor("#D9E2EE")); c.line(42,33,W-42,33)
    c.setFillColor(MUTED); c.setFont("Helvetica",7.5); c.drawString(42,20,"CSC4104 | Integrated Numerical Monitor | Synthetic queue case")
    c.drawRightString(W-42,20,f"{page:02d} / 12")

def section(c,title,x,y):
    c.setFillColor(BLUE); c.setFont("Helvetica-Bold",11); c.drawString(x,y-7,title)
    c.setStrokeColor(colors.HexColor("#D9E2EE")); c.line(x,y-12,W-42,y-12)
    return y-26

def table(c,headers,rows,x,y,total,widths,row_h=24,font_size=8):
    if abs(sum(widths)-total)>0.1:
        raise ValueError("table column widths must sum to table width")
    x0=x; y0=y
    c.setFillColor(NAVY); c.rect(x0,y0-row_h,total,row_h,fill=1,stroke=0)
    c.setFillColor(WHITE); c.setFont("Helvetica-Bold",font_size)
    xx=x0
    for h,w in zip(headers,widths): c.drawString(xx+5,y0-row_h+8,str(h)[:38]); xx+=w
    yy=y0-row_h
    for i,row in enumerate(rows):
        c.setFillColor(WHITE if i%2 else PALE); c.rect(x0,yy-row_h,total,row_h,fill=1,stroke=0)
        xx=x0; c.setFillColor(INK); c.setFont("Helvetica",font_size)
        for val,w in zip(row,widths):
            text=str(val)
            while stringWidth(text,"Helvetica",font_size)>w-9 and len(text)>4: text=text[:-4]+"..."
            c.drawString(xx+5,yy-row_h+8,text); xx+=w
        c.setStrokeColor(colors.HexColor("#D9E2EE")); c.rect(x0,yy-row_h,total,row_h,fill=0,stroke=1)
        yy-=row_h
    return yy-12

def box(c,x,y,w,h,title,body,accent=BLUE):
    c.setFillColor(PALE); c.roundRect(x,y-h,w,h,8,fill=1,stroke=0)
    c.setFillColor(accent); c.roundRect(x,y-h,5,h,2,fill=1,stroke=0)
    title_size=9.0
    while stringWidth(title,"Helvetica-Bold",title_size)>w-18 and title_size>7.0:
        title_size-=0.5
    c.setFillColor(NAVY); c.setFont("Helvetica-Bold",title_size); c.drawString(x+13,y-18,title)
    paragraph(c,body,x+13,y-25,w-25,"small")

def draw_plot(c,results,x,y,w,h):
    ts=[i*.5 for i in range(49)]
    fitdata=results["linear_fit"]
    observed=[yp+res for yp,res in zip(fitdata["predicted"],fitdata["residuals"])]
    a=results["linear_fit"]["intercept_requests"]; b=results["linear_fit"]["slope_requests_per_min"]
    L=x+35; B=y+28; PW=w-48; PH=h-40; ymax=100
    def px(t):return L+PW*t/24
    def py(q):return B+PH*q/ymax
    c.setFillColor(colors.HexColor("#FBFCFE")); c.roundRect(x,y,w,h,6,fill=1,stroke=0)
    for j in range(5):
        yy=B+j*PH/4; c.setStrokeColor(colors.HexColor("#DFE7F0")); c.line(L,yy,L+PW,yy)
        c.setFillColor(MUTED); c.setFont("Helvetica",7); c.drawRightString(L-4,yy-2,str(j*25))
    c.setStrokeColor(colors.HexColor("#DC2626")); c.setDash(3,2); yy=py(50); c.line(L,yy,L+PW,yy); c.setDash()
    c.setStrokeColor(BLUE); c.setLineWidth(1.4)
    for i in range(48): c.line(px(ts[i]),py(observed[i]),px(ts[i+1]),py(observed[i+1]))
    c.setFillColor(BLUE)
    for t,q in zip(ts,observed): c.circle(px(t),py(q),1.7,fill=1,stroke=0)
    c.setStrokeColor(ORANGE); c.setLineWidth(2)
    c.line(px(0),py(a),px(24),py(a+b*24))
    c.setFillColor(MUTED); c.setFont("Helvetica",7)
    c.drawCentredString(L+PW/2,y+7,"Time (minutes)")
    c.saveState(); c.translate(x+9,B+PH/2); c.rotate(90); c.drawCentredString(0,0,"Queued requests"); c.restoreState()

def build_report(r):
    path=ROOT/"docs"/"team_report.pdf"; path.parent.mkdir(parents=True,exist_ok=True)
    c=__import__("reportlab.pdfgen.canvas",fromlist=["Canvas"]).Canvas(str(path),pagesize=A4)
    # 1: collective introduction and architecture
    heading(c,"From raw samples to an operational decision","Team project | collective introduction",1)
    y=H-105
    y=paragraph(c,"<b>Team members:</b> Aisha Samir and Rola Hany",42,y,W-84)
    y=paragraph(c,"<b>Actual team size:</b> 2 students. The brief specifies an eight-member team; A-H below are the eight work packages completed in this project, not eight people. Instructor approval for the two-person team is still needed.",42,y,W-84,"small")
    y-=4
    y=paragraph(c,"<b>Project question.</b> How quickly is a monitored server request queue declining, when will it fall below the 50-request service threshold, and how dependable is that estimate?",42,y,W-84)
    y-=8; y=section(c,"Shared data and reproducibility",42,y)
    y=paragraph(c,"The team generates 49 observations from 0 to 24 minutes at a fixed step of 0.5 minutes. The synthetic process is Q(t)=100e<super>-0.05t</super> requests, with a reproducible random seed, 0.75% multiplicative noise, one missing point at 8 minutes, and a deliberately injected +4% reading at 17 minutes. The original CSV remains unchanged; the cleaned CSV marks the interpolated row.",42,y,W-84)
    y=table(c,["Dataset property","Project value"],[
      ("Variable / units","Queued requests / requests"),("Source","Generated locally; no external dataset"),
      ("Samples / interval","49 / 0.5 min; 0-24 min"),("Data quality events","one missing; one known 4% biased value"),
      ("Reference","Synthetic ground truth, validation only")],42,y,W-84,[185,W-84-185],24)
    y=section(c,"Integrated decision chain",42,y)
    labels=[("01 Prepare","check units, order, gaps"),("02 Estimate","interpolate; fit a trend"),("03 Differentiate","estimate local rates"),("04 Model + total","quadrature and ODE paths"),("05 Validate / decide","compare errors and threshold")]
    gap=5; bw=(W-84-4*gap)/5
    for i,(a,b) in enumerate(labels):
        bx=42+i*(bw+gap); box(c,bx,y,bw,62,a,b,TEAL if i==4 else BLUE)
    y-=80; y=paragraph(c,"<b>Interpretation guardrail.</b> The integral is queue burden (request-minutes), not energy. Every estimate is tied to units, a method, an error check, and a limitation. The exact generator formula is a validation reference, not an observed real-system law.",42,y,W-84)
    c.showPage()

    # 2: A
    heading(c,"A | Prepare data and measure error","Role A | data collection and quality",2); y=H-105
    y=paragraph(c,"The generator saves a preserved raw series before any cleaning. A's `error_report` returns absolute error |m-r|, relative error |m-r|/|r|, percentage error, and an explicit accept/reject decision for a stated tolerance. When the reference is zero, exact agreement gives zero error; any nonzero reading has infinite relative error.",42,y,W-84)
    y=section(c,"Known-error acceptance check",42,y)
    e=r["measurement_quality"]
    y=table(c,["Reading check","Result","Meaning"],[
      ("Injected error","+4.00%","17 min; reference is synthetic truth"),
      ("Allowed tolerance","5.00%","specified group acceptance case"),
      ("Absolute error",f"{e['absolute_error']:.4f} requests","measured minus reference magnitude"),
      ("Decision","ACCEPT","4% <= 5%")],42,y,W-84,[150,120,W-84-270],27)
    y=section(c,"Cleaning policy and limits",42,y)
    y=paragraph(c,"One interior missing value at 8 min is estimated from its immediately adjacent readings by linear interpolation. The raw blank remains blank in `raw_data.csv`; `data.csv` marks its replacement as <b>linearly interpolated</b>. Timestamps are strictly increasing and checked for equal spacing. Invalid or multiple gaps are rejected by this dataset-specific cleaning path.",42,y,W-84)
    box(c,42,y-4,W-84,82,"Why preserve provenance?","The algorithm has no access to the reference column. The truth is used only after estimation to report error, preventing an artificially perfect reconstruction.",TEAL)
    y-=105; paragraph(c,"Test evidence: exact match, within tolerance, above tolerance, and zero-reference cases; non-finite values and an unsupported boundary gap are rejected.",42,y,W-84)
    c.showPage()

    # 3: B
    heading(c,"B | Fill a gap, label extrapolation","Role B | linear interpolation",3); y=H-105
    y=paragraph(c,"For adjacent points (t1,Q1) and (t2,Q2), Q(t)=Q1+(Q2-Q1)*(t-t1)/(t2-t1). The code rejects equal abscissas, non-finite inputs, and reversed endpoints. It labels an in-range answer as interpolation and an out-of-range answer as extrapolation.",42,y,W-84)
    y=section(c,"Calculated values",42,y); p=r["interpolation"]; ex=r["extrapolation"]
    y=table(c,["Estimate","Method","Value","Reference / note"],[
      ("t=8.0 min","interpolation",f"{p['value']:.3f} req",f"truth {p['reference']:.3f}; error {p['absolute_error']:.3f}"),
      ("t=25.0 min","extrapolation",f"{ex['value']:.3f} req","outside 0-24 min support")],42,y,W-84,[92,105,112,W-84-309],31)
    y=section(c,"Hand calculation at the missing point",42,y)
    y=paragraph(c,"Using the two half-minute neighbors around 8 min: Q(8) = Q(7.5) + (Q(8.5)-Q(7.5))*0.5/1.0. The software applies the same formula and records the truth-based absolute error only after estimating the missing point.",42,y,W-84)
    box(c,42,y-2,W-84,96,"Confidence changes outside the observations","At 25 minutes, the estimate extends the slope of the last two observations. It is explicitly marked lower confidence. A queue governed by exponential decay bends toward zero, so linear extrapolation should not guide an operational commitment.",ORANGE)
    y-=120; paragraph(c,"Evidence: the lecture latency example (120 ms at 2 min, 180 ms at 4 min) gives the hand-check 150 ms at 3 min. Tests also reject repeated x and non-finite values.",42,y,W-84)
    c.showPage()

    # 4: C
    heading(c,"C | Describe the noisy trend","Role C | least-squares line",4); y=H-105
    fit=r["linear_fit"]
    y=paragraph(c,"A straight-line least-squares model Q_fit(t)=a+b*t is fit to all cleaned observations using NumPy's least-squares routine. NumPy is limited to vectorized calculations and least squares. Residuals are observed minus predicted and SSE is their squared sum.",42,y,W-84)
    y=table(c,["Parameter","Estimate","Units / interpretation"],[
      ("a",f"{fit['intercept_requests']:.4f}","requests at model t=0"),
      ("b",f"{fit['slope_requests_per_min']:.4f}","requests per minute; negative means decline"),
      ("SSE",f"{fit['sse_requests_squared']:.3f}","requests squared")],42,y,W-84,[70,125,W-84-195],27)
    draw_plot(c,r,48,115,W-96,260)
    paragraph(c,"The fitted global line is a compact trend summary, not the physical queue-decay equation. Its 50-request crossing is later than the known exponential reference crossing. The plot includes observations, line, and the service limit.",42,103,W-84,"small")
    c.showPage()

    # 5: D
    heading(c,"D | Estimate the threshold time","Role D | root finding",5); y=H-105
    th=r["threshold_decision"]; b=th["bisection"]; n=th["newton"]
    y=paragraph(c,"Define g(t)=Q_fit(t)-50. Bisection needs opposite signs at the endpoints; it repeatedly halves the valid bracket. Newton updates t_next=t-g(t)/g_prime(t) and rejects a zero or non-finite derivative. Both solve the same straight-line crossing independently.",42,y,W-84)
    y=table(c,["Method","Crossing (min)","Iterations","Residual"],[
      ("Bisection",f"{b['root']:.8f}",str(b["iterations"]),f"{b['residual']:.2e}"),
      ("Newton",f"{n['root']:.8f}",str(n["iterations"]),f"{n['residual']:.2e}")],42,y,W-84,[110,140,100,W-84-350],28)
    y=section(c,"Decision and method-form error",42,y)
    y=paragraph(c,f"The exact synthetic decay reaches 50 requests at {th['reference_crossing_min']:.3f} min. The line crossing is {th['linear_fit_crossing_abs_error_min']:.3f} min later. This error is driven by using a straight line for a curved decay, not by failure of the root algorithms. The valid bracket spans the observed interval; a bracket with no sign change is rejected.",42,y,W-84)
    box(c,42,y-4,W-84,94,"Decision rule","Use the fitted trend as an alert that the 50-request level is approaching near 15 minutes in this synthetic run. Do not interpret that value as a guarantee; retain model uncertainty and monitor new samples.",TEAL)
    c.showPage()

    # 6: E
    heading(c,"E | Estimate rate and inspect h","Role E | finite differences",6); y=H-105
    d=r["finite_differences"]
    y=paragraph(c,"For positive h, forward and backward differences use one-sided neighbors; the central difference uses both sides. The second difference estimates curvature. The data grid is checked for equal spacing before formulas that assume uniform samples.",42,y,W-84)
    y=table(c,["Estimate at 10 min","Value","Units"],[
      ("Forward",f"{d['forward_requests_per_min']:.5f}","requests/min"),
      ("Backward",f"{d['backward_requests_per_min']:.5f}","requests/min"),
      ("Central",f"{d['central_requests_per_min']:.5f}","requests/min"),
      ("Second difference",f"{d['second_requests_per_min2']:.5f}","requests/min^2")],42,y,W-84,[190,120,W-84-310],25)
    y=section(c,"Three-step central difference study on exact reference",42,y)
    rows=[]
    for v in d["step_study"]:
        rows.append((f"{v['h']:g}",f"{v['central']:.6f}",f"{v['central_abs_error']:.2e}",f"{v['rounded_3dp']:.3f}",f"{v['truncated_3dp']:.3f}"))
    y=table(c,["h (min)","Central","Abs. error","Rounded","Truncated"],rows,42,y,W-84,[70,115,105,90,W-84-380],25,7.5)
    y=paragraph(c,"The exact derivative at 10 min is %.6f requests/min. Central-difference truncation error falls as h is refined for this smooth exponential. Rounding selects the nearest decimal; truncation chops extra digits toward zero. At very small h, floating-point cancellation can eventually reverse the trend."%d["step_study_reference_derivative"],42,y,W-84)
    box(c,42,y-3,W-84,65,"Input safeguards","Each formula rejects h <= 0. The grid validator rejects unequal spacing; the study requires exactly three positive h values.",ORANGE)
    c.showPage()

    # 7: F
    heading(c,"F | Accumulate queue burden","Role F | numerical integration",7); y=H-105
    z=r["accumulation"]
    y=paragraph(c,"The composite trapezoidal rule sums panel areas. Simpson's one-third rule uses alternating 4/2 weights and requires equally spaced samples and an even number of subintervals. With 49 samples there are 48 valid intervals. Integrating requests over minutes yields request-minutes.",42,y,W-84)
    y=table(c,["Method","Estimate","Reference","Absolute error"],[
      ("Trapezoid",f"{z['trapezoid']['value']:.4f}",f"{z['exact_reference']:.4f}",f"{z['trapezoid_abs_error']:.4f}"),
      ("Simpson 1/3",f"{z['simpson']['value']:.4f}",f"{z['exact_reference']:.4f}",f"{z['simpson_abs_error']:.4f}")],42,y,W-84,[105,115,115,W-84-335],29)
    y=section(c,"Formula and interpretation",42,y)
    y=paragraph(c,"Trapezoid: T = h*[(Q0+Qn)/2 + sum(Qi for interior i)] for equal h. Simpson: h/3*[Q0+Qn+4*sum(Qi at odd i)+2*sum(Qi at even i)]. The exact integral of the synthetic decay over 0-24 min is 100*(1-exp(-0.05*24))/0.05 request-minutes. Both quadrature results are compared against this generator-based reference.",42,y,W-84)
    box(c,42,y-3,W-84,92,"Reject invalid Simpson input","A grid with unequal spacing or an odd interval count is rejected rather than silently evaluated with an invalid rule. The test suite checks the hand-integrable quadratic case and verifies trapezoid can handle a nonuniform grid.",TEAL)
    c.showPage()

    # 8: G
    heading(c,"G | Simulate queue decay","Role G | Euler and RK4",8); y=H-105
    ode=r["ode_forecast"]
    y=paragraph(c,"The model is dQ/dt=-k*Q with k=0.05 per minute, initial state from the first cleaned measurement, and exact reference Q(t)=Q0*exp(-k*t). Euler uses one slope per step; classical RK4 evaluates four slopes. Both functions return the full time/state path.",42,y,W-84)
    rows=[]
    for a in ode["h_comparisons"]:
        rows.append((f"{a['h_min']:.1f}",f"{a['euler']['y'][-1]:.5f}",f"{a['euler_final_abs_error']:.2e}",f"{a['rk4']['y'][-1]:.5f}",f"{a['rk4_final_abs_error']:.2e}"))
    y=table(c,["h (min)","Euler Q(10)","Euler error","RK4 Q(10)","RK4 error"],rows,42,y,W-84,[74,112,105,112,W-84-403],28,7.5)
    y=section(c,"What the comparison shows",42,y)
    y=paragraph(c,"The reference value at 10 minutes is {:.5f} requests. Reducing h from 0.5 to 0.1 reduces Euler error; RK4 is more accurate for both tested steps. This conclusion applies to this smooth decay equation and interval, not every stiff or misspecified system.".format(ode["h_comparisons"][0]["exact"][-1]),42,y,W-84)
    box(c,42,y-4,W-84,87,"Model boundary","The rate parameter is known because the data are synthetic. A real deployment would need to estimate k from observations and assess whether a first-order decay model remains valid as arrivals and service capacity change.",ORANGE)
    c.showPage()

    # 9: H
    heading(c,"H | Integrate, test, and report","Role H | pipeline and quality",9); y=H-105
    y=paragraph(c,"`main.py` is the single entry point. It preserves or generates the source, performs validation and cleaning, invokes each role function, and writes machine-readable results and figures. Computation is separate from input checks and reporting.",42,y,W-84)
    y=section(c,"Quality evidence",42,y)
    y=table(c,["Group case","Implementation evidence","Result"],[
      ("4% reading / 5% limit","absolute, relative, percent error","accepted"),
      ("inside and outside value","kind + confidence note","both labeled"),
      ("invalid and valid root bracket","sign change check + two solvers","reject / solve"),
      ("odd interval Simpson","parity validation","rejected"),
      ("Euler/RK4 h=0.5, 0.1","full paths vs exact reference","errors recorded")],42,y,W-84,[135,245,W-84-380],31)
    y=section(c,"Reproducible artifacts",42,y)
    y=paragraph(c,"49 raw and cleaned records; JSON data card; full JSON results; concise CSV summary; queue/trend and step-error SVG charts; twelve-page role-organized report with data appendix; twelve-slide presentation; timed speaker script; checklist and assessment sheet.",42,y,W-84)
    box(c,42,y-3,W-84,92,"Tests and team constraint","The pytest suite covers hand checks, accepted/rejected boundaries, and integrated file generation. NumPy is limited to vectorized operations and least squares. This is a two-person team completing eight work packages; the brief's eight-member roster still needs instructor approval. GitHub currently records Aisha's account only; Rola must make her own authentic commit.",TEAL)
    c.showPage()

    # 10: conclusion
    heading(c,"Conclusion | a qualified service decision","Collective conclusion | evidence and limits",10); y=H-105
    y=paragraph(c,"The monitored queue declines throughout the sampled window. Against a 50-request alert line, the fitted straight trend predicts a crossing around {:.2f} minutes, while the synthetic exponential reference crosses around {:.2f} minutes. The roughly {:.2f}-minute difference demonstrates that model choice affects the decision more than root-solver precision.".format(th["bisection"]["root"],th["reference_crossing_min"],th["linear_fit_crossing_abs_error_min"]),42,y,W-84)
    y-=8
    y=section(c,"Decision memo",42,y)
    box(c,42,y-2,W-84,104,"Recommendation","Treat approximately 15 minutes as a trend-based threshold alert for this generated scenario. Continue sampling, compare a decay model with the local trend, and use real system-specific thresholds before making a production service decision.",TEAL)
    y-=126; y=section(c,"Limitations to disclose",42,y)
    y=paragraph(c,"The series is synthetic and unusually well documented; it cannot represent all real arrival/service dynamics. The known reference is not available for real readings. A global straight-line fit is structurally different from exponential decay. Linear extrapolation beyond the observed window has low confidence. The report's integral is request-minutes, not kWh. Numerical precision does not remove data or model uncertainty.",42,y,W-84)
    y-=8
    y=section(c,"Completion and team preparation",42,y)
    y=paragraph(c,"All seven method links, integration code, tests, source data, plots, report and presentation files are included. Aisha Samir and Rola Hany are the two actual students; the proposed presentation split is A-D for Aisha and E-H for Rola and should be confirmed. Rola still needs an authentic GitHub commit. The brief also assumes eight team members and has a 10-12 minute total versus two minutes each; both team size and talk duration need instructor confirmation.",42,y,W-84)
    c.showPage()
    # Appendix: complete clean data table (all 49 observations, 25 + 24 rows).
    clean_rows=[]
    with (ROOT/"data"/"data.csv").open(encoding="utf-8",newline="") as stream:
        import csv
        clean_rows=list(csv.DictReader(stream))
    for page_no,subset in ((11,clean_rows[:25]),(12,clean_rows[25:])):
        heading(c,"Appendix | cleaned measurement table","Data appendix | status and synthetic reference",page_no)
        yy=H-105
        yy=paragraph(c,"All cleaned observations supplied to the numerical pipeline. The synthetic reference column is included only for post-estimate validation and is not used by method functions.",42,yy,W-84)
        shown=[(f"{float(row['time_min']):.1f}",f"{float(row['queue_requests']):.4f}",f"{float(row['reference_requests']):.4f}",row["status"]) for row in subset]
        table(c,["Time (min)","Queue (requests)","Reference (requests)","Provenance"],shown,42,yy,W-84,[105,135,150,W-84-390],18,7.5)
        c.showPage()
    c.save()
    return path


def build_presentation(r):
    prs=Presentation(); prs.slide_width=Inches(13.333); prs.slide_height=Inches(7.5)
    blank=prs.slide_layouts[6]
    navy=RGBColor(16,33,59); blue=RGBColor(37,99,235); teal=RGBColor(15,118,110); orange=RGBColor(234,122,34)
    pale=RGBColor(243,246,250); ink=RGBColor(23,32,51); muted=RGBColor(82,97,116); white=RGBColor(255,255,255)
    def rect(slide,x,y,w,h,fill,rounded=False):
        sh=slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
        sh.fill.solid(); sh.fill.fore_color.rgb=fill; sh.line.fill.background(); return sh
    def text(slide,x,y,w,h,txt,size=18,color=ink,bold=False,font="Aptos",align=PP_ALIGN.LEFT):
        sh=slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h)); tf=sh.text_frame; tf.clear(); tf.word_wrap=True
        tf.margin_left=Inches(.04); tf.margin_right=Inches(.04); tf.margin_top=Inches(.02); tf.margin_bottom=Inches(.02)
        for i,line in enumerate(txt.split("\n")):
            p=tf.paragraphs[0] if i==0 else tf.add_paragraph(); p.text=line; p.alignment=align
            p.font.name=font; p.font.size=Pt(size); p.font.bold=bold; p.font.color.rgb=color
        return sh
    def base(title,kicker,n,accent=blue):
        s=prs.slides.add_slide(blank); s.background.fill.solid(); s.background.fill.fore_color.rgb=white
        rect(s,0,0,13.333,.14,accent); text(s,.65,.34,12,.25,kicker.upper(),10,accent,True)
        text(s,.65,.72,12, .62,title,28,navy,True); rect(s,.65,1.48,12,.015,pale)
        text(s,.65,7.12,10,.2,"CSC4104  •  Integrated Numerical Monitor",9,muted)
        text(s,12.05,7.09,.65,.22,f"{n:02d} / 12",9,muted,True,align=PP_ALIGN.RIGHT)
        return s
    def card(s,x,y,w,h,title,body,accent=blue,body_size=16):
        rect(s,x,y,w,h,pale,True); rect(s,x,y,.07,h,accent); text(s,x+.22,y+.18,w-.4,.35,title,15,navy,True)
        text(s,x+.22,y+.64,w-.42,h-.77,body,body_size,ink)
    def bullet(s,x,y,w,items,size=18,accent=blue):
        for i,item in enumerate(items):
            rect(s,x,y+i*.66,.11,.11,accent,True); text(s,x+.28,y-.04+i*.66,w-.3,.55,item,size,ink)

    s=prs.slides.add_slide(blank); s.background.fill.solid(); s.background.fill.fore_color.rgb=navy
    rect(s,.7,.85,.12,5.6,teal); text(s,1.15,1.0,10,.35,"CSC4104  /  NUMERICAL METHODS",12,RGBColor(140,190,255),True)
    text(s,1.15,1.75,10,1.55,"From raw samples\nto a service decision",36,white,True)
    text(s,1.18,4.05,9,.75,"Integrated numerical monitor | server request queue",21,RGBColor(205,219,239))
    text(s,1.18,5.25,10,.4,"Team members: Aisha Samir  •  Rola Hany",16,RGBColor(205,219,239),True)
    text(s,1.18,6.45,10,.3,"Team roles A-H  •  synthetic and reproducible dataset",13,RGBColor(205,219,239))
    text(s,12.05,7.09,.65,.22,"01 / 12",9,RGBColor(205,219,239),True,align=PP_ALIGN.RIGHT)

    s=base("One queue, eight linked responsibilities","Problem and architecture",2,teal)
    card(s,.75,1.85,3.7,2.0,"Question","When does the queue fall below 50 requests, and how much should we trust that estimate?",teal,17)
    card(s,4.8,1.85,3.7,2.0,"Shared signal","49 synthetic readings, every 0.5 min from 0 to 24 min; unit: queued requests.",blue,17)
    card(s,8.85,1.85,3.7,2.0,"Output","A threshold alert supported by interpolation, trend, rates, accumulation, ODE and validation.",orange,17)
    bullet(s,1.05,4.45,11,["Prepare → estimate → differentiate → integrate/model → validate → decide","One preserved raw file; every role runs on the same cleaned observations"],17,teal)

    d=r["measurement_quality"]
    s=base("A | Preserve data and quantify error","Role A · data quality",3,teal)
    card(s,.9,1.9,3.6,2.2,"Data construction","Seed 4104; exponential decay; 0.75% noise; one missing point; one known +4% bias.",teal,16)
    card(s,4.9,1.9,3.6,2.2,"Cleaning","Keep raw CSV unchanged. Fill only the isolated interior gap by linear interpolation; mark its status.",blue,16)
    card(s,8.9,1.9,3.45,2.2,"Error decision",f"|m-r| = {d['absolute_error']:.3f} requests\nRelative = {100*d['relative_error']:.2f}%\nTolerance = 5%; result: ACCEPT",orange,16)
    text(s,1,4.65,11,.8,"Ground truth is synthetic validation metadata only; methods never receive it as an input.",20,navy,True)

    p=r["interpolation"]
    s=base("B | Estimate a gap, label the confidence","Role B · interpolation",4,blue)
    text(s,.95,1.85,11,.65,"Q(t) = Q₁ + (Q₂ − Q₁)(t − t₁)/(t₂ − t₁)",24,navy,True)
    card(s,.95,2.8,5.35,2.2,"Inside observations · t = 8 min",f"Estimate {p['value']:.3f} requests\nReference {p['reference']:.3f}; abs. error {p['absolute_error']:.3f}\nStatus: interpolation",blue,17)
    card(s,6.95,2.8,5.35,2.2,"Outside observations · t = 25 min",f"Estimate {r['extrapolation']['value']:.3f} requests\nStatus: extrapolation; confidence lower\nTrend may curve toward zero",orange,17)
    text(s,1,5.65,11,.5,"Repeated x values and non-finite inputs are rejected.",17,muted)

    fit=r["linear_fit"]
    s=base("C | Fit a line and inspect residuals","Role C · least squares",5,blue)
    card(s,.9,1.85,4.0,2.5,"Model",f"Q̂(t) = a + bt\na = {fit['intercept_requests']:.3f} requests\nb = {fit['slope_requests_per_min']:.3f} requests/min\nSSE = {fit['sse_requests_squared']:.2f} requests²",blue,17)
    card(s,5.35,1.85,3.0,2.5,"Reading the slope","Average fitted decline across the full observation window; it is not the exponential decay model.",teal,16)
    card(s,8.8,1.85,3.55,2.5,"Evidence","Predictions, observed-minus-fit residuals, SSE, unit interpretation and plot are saved.",orange,16)
    text(s,1,5.05,11,.9,"NumPy is used for the least-squares solve; numerical methods are otherwise implemented directly.",16,muted)

    th=r["threshold_decision"]
    s=base("D | Find when the fitted trend crosses 50","Role D · roots and decision",6,orange)
    card(s,.9,1.9,3.65,2.4,"Bisection",f"t = {th['bisection']['root']:.5f} min\n{th['bisection']['iterations']} iterations\nSmall final residual",blue,18)
    card(s,4.85,1.9,3.65,2.4,"Newton",f"t = {th['newton']['root']:.5f} min\n{th['newton']['iterations']} iterations\nSame line crossing",teal,18)
    card(s,8.8,1.9,3.55,2.4,"Reference",f"Exponential crossing = {th['reference_crossing_min']:.2f} min\nTrend/model gap = {th['linear_fit_crossing_abs_error_min']:.2f} min",orange,16)
    text(s,1,4.85,11,.8,"Reject a bracket without sign change. Root precision cannot fix the trend model's form error.",18,navy,True)

    d=r["finite_differences"]
    s=base("E | Estimate the rate; vary h","Role E · numerical differentiation",7,teal)
    card(s,.9,1.8,5.0,2.45,"At 10 minutes · data step h = 0.5",f"Forward  {d['forward_requests_per_min']:.4f} req/min\nBackward {d['backward_requests_per_min']:.4f} req/min\nCentral  {d['central_requests_per_min']:.4f} req/min\nSecond   {d['second_requests_per_min2']:.4f} req/min²",teal,16)
    card(s,6.4,1.8,5.95,2.45,"Three h values on exact reference", "h = 1, 0.5, 0.1 min\nCentral and second differences compared with exact derivatives.\nRounding-to-3dp compared with truncation-to-3dp.",blue,17)
    text(s,1,4.95,11,.7,"All h must be positive. Uniform-grid formulas reject unequal spacing.",18,navy,True)

    integ=r["accumulation"]
    s=base("F | Accumulate queue burden","Role F · quadrature",8,blue)
    card(s,.9,1.9,5.0,2.45,"Trapezoidal",f"{integ['trapezoid']['value']:.3f} request-minutes\nAbsolute error {integ['trapezoid_abs_error']:.3f}\nWorks on a nonuniform grid.",blue,18)
    card(s,6.4,1.9,5.95,2.45,"Simpson 1/3",f"{integ['simpson']['value']:.3f} request-minutes\nAbsolute error {integ['simpson_abs_error']:.3f}\n48 equal subintervals; odd count rejected.",teal,18)
    text(s,1,5.0,11,.75,"These totals measure accumulated queue burden, not energy. Requests × minutes are explicit.",18,navy,True)

    ode=r["ode_forecast"]
    s=base("G | Forecast the decay trajectory","Role G · Euler and RK4",9,teal)
    bullets=[]
    for a in ode["h_comparisons"]:
        bullets.append(f"h={a['h_min']:.1f} min: Euler error {a['euler_final_abs_error']:.3e}; RK4 error {a['rk4_final_abs_error']:.3e} at 10 min")
    card(s,.95,1.85,5.3,2.6,"Model","dQ/dt = -0.05 Q\nQ(0) from first cleaned reading\nExact reference Q₀e⁻⁰·⁰⁵ᵗ",teal,19)
    card(s,6.85,1.85,5.45,2.6,"Accuracy check","\n".join(bullets)+"\nSmaller h reduces Euler error; RK4 is closer here.",blue,15)
    text(s,1,5.1,11,.8,"Both solvers return every time/state pair. A real system needs a rate estimated from observations.",18,navy,True)

    s=base("H | Integrate and test every link","Role H · pipeline and quality",10,orange)
    card(s,.9,1.85,3.8,3.0,"One entry point","main.py → preserve/generate → clean → A-G functions → results.json, summary.csv, SVG figures",orange,17)
    card(s,4.85,1.85,3.8,3.0,"Test patterns","Hand checks\nValid boundary cases\nInvalid input rejected\nExact-reference comparison\nIntegrated file outputs",blue,17)
    card(s,8.8,1.85,3.65,3.0,"Ready to review","README, 12-page report, 12-slide deck, speaker script, assessment sheet, requirements checklist",teal,16)

    s=base("A useful alert—and its uncertainty","Validation results",11,orange)
    card(s,.9,1.8,3.65,2.55,"Global line",f"50-request crossing\n{th['bisection']['root']:.2f} min\nMethod: least-squares trend + bisection",blue,17)
    card(s,4.85,1.8,3.65,2.55,"Known generator",f"50-request crossing\n{th['reference_crossing_min']:.2f} min\nMethod: exact exponential",teal,17)
    card(s,8.8,1.8,3.65,2.55,"Model gap",f"{th['linear_fit_crossing_abs_error_min']:.2f} min\nUse as alert, not guarantee\nContinue real sampling",orange,16)
    text(s,1,5.0,11,.9,"Recommendation: treat ~15 min as a trend-based alert in this synthetic case, then validate with operational observations.",20,navy,True)

    s=base("Decision memo and next steps","Collective close",12,teal)
    bullet(s,.95,1.9,11,["Actual team: Aisha Samir and Rola Hany; proposed speaking split is A-D / E-H.",
                         "The brief specifies eight people; ask the instructor to approve the two-person team.",
                         "Eight x two-minute role talks is 16 minutes; this script targets 12 minutes, about six minutes each.",
                         "GitHub has Aisha's commits only; Rola needs an authentic commit from her own account."],17,teal)
    text(s,.95,5.55,11,.5,"Thank you  •  Questions",22,navy,True)

    path=ROOT/"docs"/"presentation.pptx"; path.parent.mkdir(parents=True,exist_ok=True); prs.save(path); return path


def build_script(r):
    th=r["threshold_decision"]; d=r["finite_differences"]; integ=r["accumulation"]
    lines=["# 12-minute presentation script", "", "The actual team has two students: Aisha Samir and Rola Hany. Suggested split: Aisha presents roles A-D and Rola presents E-H. This is a proposed speaking division, not a claim about who authored each source file. The brief describes an eight-person team, so ask the instructor to approve the two-person team. It also asks for 10-12 minutes total and two minutes for each of eight members (16 minutes); confirm the required duration.", ""]
    agenda=[
      ("00:00-01:00 | opening (Aisha and Rola)","We built one numerical workflow around a server request queue. It estimates when the queue falls below 50 requests, while keeping method and model error visible. The shared synthetic dataset has 49 readings every half minute from 0 to 24 minutes, with one missing observation and one known measurement error."),
      ("01:00-02:00 | pipeline (Aisha and Rola)","The chain is prepare, estimate, differentiate, integrate or model, validate, and decide. Every work package uses the same cleaned series. We preserve raw data, and use its synthetic reference only to check estimates after calculation."),
      ("02:00-03:00 | Role A, data quality (Aisha)","The reproducible generator uses Q(t)=100e^-0.05t, seed 4104 and 0.75 percent Gaussian noise. We preserve all original rows. The intentionally missing eight-minute sample is interpolated and marked. A separate reading has a known plus four percent bias; its error is 4 percent, so it passes the five percent tolerance. The synthetic truth is never fed into the numerical methods."),
      ("03:00-04:00 | Role B, interpolation (Aisha)",f"At eight minutes, linear interpolation estimates {r['interpolation']['value']:.3f} requests, compared with {r['interpolation']['reference']:.3f} in the generated truth. At 25 minutes, the estimate is extrapolation and lower confidence. Repeated time coordinates and invalid numbers are rejected."),
      ("04:00-05:00 | Role C, trend (Aisha)",f"The least-squares fit gives intercept {r['linear_fit']['intercept_requests']:.3f} requests and slope {r['linear_fit']['slope_requests_per_min']:.3f} requests per minute, with SSE {r['linear_fit']['sse_requests_squared']:.2f} requests squared. We retain predictions and residuals. This straight line summarizes a curved process; it is not the ODE model."),
      ("05:00-06:00 | Role D, threshold (Aisha)",f"Bisection and Newton locate the fitted line's 50-request crossing at about {th['bisection']['root']:.2f} minutes. We report iterations and residuals, and reject bisection intervals without a sign change. The exact synthetic decay crosses at {th['reference_crossing_min']:.2f} minutes; the line's model-form error is about {th['linear_fit_crossing_abs_error_min']:.2f} minutes."),
      ("06:00-07:00 | Role E, rates (Rola)",f"At ten minutes and a half-minute step, the data-based central difference is {d['central_requests_per_min']:.4f} requests per minute. We also implement forward, backward and second differences. A three-h study compares central and second differences with exact derivatives and shows rounding versus truncation. Nonpositive h and nonuniform grids are rejected."),
      ("07:00-08:00 | Role F, accumulation (Rola)",f"Integrating the queue over 24 minutes gives accumulated burden in request-minutes. Trapezoid reports {integ['trapezoid']['value']:.2f}; Simpson reports {integ['simpson']['value']:.2f}. Both are compared with the exact synthetic integral. Simpson requires equal spacing and an even interval count."),
      ("08:00-09:00 | Role G, forecast (Rola)","We solve dQ/dt = -0.05 Q from the first cleaned observation. Euler and RK4 each return the full path and are compared with the exact decay at ten minutes, using h=0.5 and 0.1. A smaller Euler step reduces error, and RK4 is more accurate in this smooth example."),
      ("09:00-10:00 | Role H, engineering (Rola)","The main program integrates the seven method links. Validation and reporting are separated from computations. NumPy is used for vector work and least squares only; root solvers, differences, quadrature and ODE methods are direct implementations. Tests include hand checks, invalid inputs, exact comparisons and output generation."),
      ("10:00-11:00 | evidence (Aisha and Rola)","The package includes original and cleaned CSV files, a data card, JSON and CSV results, SVG plots, the twelve-page report, twelve-slide deck, role defense guide, and tests. Results carry units and limitations. Our synthetic evidence does not claim real production performance."),
      ("11:00-12:00 | close and decision (Aisha and Rola)",f"For this synthetic case, use about 15 minutes as a trend-based alert, not a service guarantee. The difference between the line and exact decay crossings shows model uncertainty can dominate solver precision. Real deployment needs system measurements, rate estimation, threshold validation, and ongoing monitoring. Thank you."),
    ]
    for title,text0 in agenda: lines += [f"## {title}","",text0,""]
    lines += ["## Team speaking assignment", "", "Suggested division: Aisha presents roles A-D (02:00-06:00); Rola presents roles E-H (06:00-10:00); both share the introduction, integration evidence and close (about six minutes each). This is a presentation plan, not a verified record of past file authorship. The two-person team should obtain instructor approval because the written brief describes an eight-member team.", ""]
    path=ROOT/"docs"/"presentation_script.md"; path.write_text("\n".join(lines),encoding="utf-8"); return path


if __name__=="__main__":
    results_path=ROOT/"outputs"/"results.json"
    if not results_path.exists():
        from numerical_monitor.pipeline import run_pipeline
        result=run_pipeline(ROOT)
    else: result=json.loads(results_path.read_text(encoding="utf-8"))
    print(build_report(result)); print(build_presentation(result)); print(build_script(result))
