from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, KeepTogether
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY

OUTPUT = "/Users/shivamkanchole/Desktop/Dissertation_work/Paper_Guide_ggad029.pdf"

doc = SimpleDocTemplate(
    OUTPUT,
    pagesize=A4,
    rightMargin=2*cm,
    leftMargin=2*cm,
    topMargin=2*cm,
    bottomMargin=2*cm,
    title="Study Guide: Trans-Dimensional Bayesian Joint Inversion (ggad029)",
    author="Claude Code"
)

# ── Styles ──────────────────────────────────────────────────────────────────
base = getSampleStyleSheet()

cover_title = ParagraphStyle("cover_title", parent=base["Title"],
    fontSize=22, leading=28, textColor=colors.HexColor("#1a237e"),
    spaceAfter=10, alignment=TA_CENTER)

cover_sub = ParagraphStyle("cover_sub", parent=base["Normal"],
    fontSize=13, leading=18, textColor=colors.HexColor("#37474f"),
    spaceAfter=6, alignment=TA_CENTER)

cover_meta = ParagraphStyle("cover_meta", parent=base["Normal"],
    fontSize=10, leading=14, textColor=colors.HexColor("#78909c"),
    alignment=TA_CENTER)

h1 = ParagraphStyle("h1", parent=base["Heading1"],
    fontSize=16, leading=20, textColor=colors.HexColor("#1a237e"),
    spaceBefore=18, spaceAfter=6, borderPad=4,
    borderWidth=0, leftIndent=0)

h2 = ParagraphStyle("h2", parent=base["Heading2"],
    fontSize=13, leading=17, textColor=colors.HexColor("#283593"),
    spaceBefore=12, spaceAfter=4)

h3 = ParagraphStyle("h3", parent=base["Heading3"],
    fontSize=11, leading=15, textColor=colors.HexColor("#37474f"),
    spaceBefore=8, spaceAfter=3)

body = ParagraphStyle("body", parent=base["Normal"],
    fontSize=10, leading=15, textColor=colors.HexColor("#212121"),
    spaceAfter=6, alignment=TA_JUSTIFY)

bullet = ParagraphStyle("bullet", parent=base["Normal"],
    fontSize=10, leading=14, textColor=colors.HexColor("#212121"),
    leftIndent=16, spaceAfter=3,
    bulletIndent=4, bulletFontName="Helvetica", bulletFontSize=10)

sub_bullet = ParagraphStyle("sub_bullet", parent=base["Normal"],
    fontSize=9.5, leading=13, textColor=colors.HexColor("#424242"),
    leftIndent=30, spaceAfter=2,
    bulletIndent=18)

code_style = ParagraphStyle("code", parent=base["Code"],
    fontSize=9, leading=13, textColor=colors.HexColor("#1b5e20"),
    backColor=colors.HexColor("#f1f8e9"),
    leftIndent=12, rightIndent=12,
    spaceBefore=4, spaceAfter=4, borderPad=6,
    fontName="Courier")

highlight = ParagraphStyle("highlight", parent=base["Normal"],
    fontSize=10, leading=14, textColor=colors.HexColor("#bf360c"),
    backColor=colors.HexColor("#fff3e0"),
    leftIndent=12, rightIndent=12,
    spaceBefore=4, spaceAfter=6, borderPad=6)

def hr(): return HRFlowable(width="100%", thickness=0.5,
                             color=colors.HexColor("#c5cae9"), spaceAfter=4, spaceBefore=4)

def section_break(): return Spacer(1, 0.3*cm)

def B(text): return f"<b>{text}</b>"
def I(text): return f"<i>{text}</i>"

# ── Table helper ─────────────────────────────────────────────────────────────
HEADER_BG   = colors.HexColor("#3949ab")
ALT_ROW_BG  = colors.HexColor("#e8eaf6")
GRID_COLOR  = colors.HexColor("#9fa8da")

def make_table(data, col_widths=None):
    t = Table(data, colWidths=col_widths, repeatRows=1)
    style = [
        ("BACKGROUND",  (0, 0), (-1, 0),  HEADER_BG),
        ("TEXTCOLOR",   (0, 0), (-1, 0),  colors.white),
        ("FONTNAME",    (0, 0), (-1, 0),  "Helvetica-Bold"),
        ("FONTSIZE",    (0, 0), (-1, 0),  9),
        ("BOTTOMPADDING",(0,0), (-1, 0),  6),
        ("TOPPADDING",  (0, 0), (-1, 0),  6),
        ("FONTNAME",    (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE",    (0, 1), (-1, -1), 9),
        ("TOPPADDING",  (0, 1), (-1, -1), 4),
        ("BOTTOMPADDING",(0,1), (-1,-1),  4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING",(0, 0), (-1, -1), 6),
        ("GRID",        (0, 0), (-1, -1), 0.4, GRID_COLOR),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),  [colors.white, ALT_ROW_BG]),
        ("VALIGN",      (0, 0), (-1, -1), "MIDDLE"),
    ]
    t.setStyle(TableStyle(style))
    return t

# ── Content ──────────────────────────────────────────────────────────────────
story = []

# ── Cover ────────────────────────────────────────────────────────────────────
story.append(Spacer(1, 2*cm))
story.append(Paragraph("Study Guide", cover_meta))
story.append(Spacer(1, 0.3*cm))
story.append(Paragraph("Trans-Dimensional Bayesian Joint Inversion<br/>of MT and GDS Responses", cover_title))
story.append(Spacer(1, 0.4*cm))
story.append(Paragraph("Constraining Mantle Electrical Discontinuities", cover_sub))
story.append(Spacer(1, 0.3*cm))
story.append(Paragraph("Yao, Ren, Tang, Guo &amp; Yan — <i>Geophysical Journal International</i>, 2023", cover_meta))
story.append(Paragraph("DOI: 10.1093/gji/ggad029", cover_meta))
story.append(Spacer(1, 1*cm))
story.append(hr())
story.append(Spacer(1, 0.5*cm))
story.append(Paragraph(
    "This guide explains the paper from first principles — what it solves, why it matters, "
    "the mathematics behind it, and the key results. Work through it section by section.",
    ParagraphStyle("intro", parent=body, alignment=TA_CENTER, textColor=colors.HexColor("#37474f"), fontSize=10.5)))
story.append(PageBreak())

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 1 — Overview
# ─────────────────────────────────────────────────────────────────────────────
story.append(Paragraph("1. The Big Picture", h1))
story.append(hr())
story.append(Paragraph(
    "The Earth's interior conducts electricity differently at different depths. "
    "Electrical conductivity is sensitive to <b>temperature</b>, <b>water content</b>, and <b>melt presence</b> — "
    "so mapping it tells us about the composition and dynamics of the mantle.", body))
story.append(Paragraph(
    "This paper develops a new open-source computational framework to image these "
    "<b>deep conductivity structures</b> using natural electromagnetic (EM) signals from the Sun and space. "
    "No artificial sources, no drilling — purely passive measurement.", body))
story.append(Paragraph("Why does this matter?", h3))
for pt in [
    "The <b>Lithosphere-Asthenosphere Boundary (LAB)</b> controls plate tectonics — its depth and sharpness are debated.",
    "The <b>Mantle Transition Zone (~410–660 km)</b> hosts major mineral phase transitions and likely stores water.",
    "Conductivity anomalies can indicate partial melt or fluid pathways that seismology alone cannot resolve.",
]:
    story.append(Paragraph(f"• {pt}", bullet))

story.append(section_break())

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 2 — Two Methods
# ─────────────────────────────────────────────────────────────────────────────
story.append(Paragraph("2. The Two Methods Being Combined", h1))
story.append(hr())

story.append(Paragraph("2.1  Magnetotelluric (MT)", h2))
story.append(Paragraph(
    "MT uses natural EM variations (periods: seconds to a few hours). "
    "It measures both <b>electric</b> and <b>magnetic</b> fields at the surface. "
    "The scalar MT impedance relates them:", body))
story.append(Paragraph("Z_MT(ω) = Ex / Hy  =  −Ey / Hx", code_style))
story.append(Paragraph("From the impedance we derive two observables used in inversion:", body))
story.append(Paragraph("ρₐ = (1/ωμ₀)|Z|²     (apparent resistivity)", code_style))
story.append(Paragraph("φ  = arctan(Im(Z)/Re(Z))     (phase)", code_style))
story.append(Paragraph(
    "MT is excellent at imaging the <b>crust down to the upper mantle (~0–400 km)</b>. "
    "Below that, sensitivity drops because long-period electric fields are hard to measure from land.", body))

story.append(Paragraph("2.2  Geomagnetic Depth Sounding (GDS)", h2))
story.append(Paragraph(
    "GDS uses geomagnetic variations from ionospheric and magnetospheric sources "
    "(periods: hours to months). It uses only <b>magnetic field</b> data, measured at ground "
    "observatories or satellites. It images <b>deeper structures</b>: upper mantle, transition zone, "
    "and lower mantle.", body))

story.append(Paragraph("GDS Transfer Functions supported in this paper:", h3))
tbl_gds = make_table([
    ["Transfer Function", "Source", "Data Type", "Depth Sensitivity"],
    ["Global Q-response",    "Magnetospheric ring current", "Ground/Satellite", "Transition zone → Lower mantle"],
    ["Global C-response",    "Magnetospheric ring current", "Ground/Satellite", "Transition zone → Lower mantle"],
    ["Local C-response",     "Magnetospheric ring current", "Ground",           "Local mantle column"],
    ["Global-to-Local (G2L)","Ionospheric Sq / Magnetospheric","Ground",        "Upper mantle (100–600 km)"],
], col_widths=[3.8*cm, 4.5*cm, 3.0*cm, 5.2*cm])
story.append(tbl_gds)

story.append(Spacer(1, 0.3*cm))
story.append(Paragraph("2.3  Why Combine Both?", h2))
story.append(Paragraph(
    "Neither method alone gives reliable full-depth coverage:", body))
for pt in [
    "<b>MT alone:</b> good at 0–400 km, poor resolution below (needs long-period electric data).",
    "<b>GDS alone:</b> poor at shallow depths, good sensitivity below 100 km.",
    "<b>Joint inversion:</b> complementary sensitivities stack — better resolution everywhere, reduced uncertainty.",
]:
    story.append(Paragraph(f"• {pt}", bullet))

story.append(PageBreak())

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 3 — The Problem with Old Methods
# ─────────────────────────────────────────────────────────────────────────────
story.append(Paragraph("3. The Problem with Classical Inversion", h1))
story.append(hr())

story.append(Paragraph("3.1  Deterministic (Gradient-Based) Methods", h2))
for pt in [
    "Find one best-fit model by minimizing a misfit function.",
    "Sensitive to the starting model — can get trapped in <b>local minima</b>.",
    "<b>No uncertainty estimate</b> — you get a single model with no confidence measure.",
    "Layer discontinuities must be imposed manually; they won't emerge automatically.",
]:
    story.append(Paragraph(f"• {pt}", bullet))

story.append(Paragraph("3.2  Fixed-Dimensional Bayesian/MCMC", h2))
for pt in [
    "Uses MCMC to sample many models → gives uncertainty.",
    "But the <b>number of layers is fixed in advance</b> — you must guess it.",
    "Too few layers → under-parametrization (miss real features).",
    "Too many layers → over-parametrization (fit noise, spurious structure).",
    "Results are <b>parametrization-dependent</b>.",
]:
    story.append(Paragraph(f"• {pt}", bullet))

story.append(Paragraph(
    "This paper's solution: treat the number of layers as an unknown too.",
    highlight))

story.append(section_break())

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 4 — Trans-Dimensional Bayesian MCMC
# ─────────────────────────────────────────────────────────────────────────────
story.append(Paragraph("4. The Core Method: Trans-Dimensional Bayesian MCMC", h1))
story.append(hr())

story.append(Paragraph("4.1  What is MCMC?", h2))
story.append(Paragraph(
    "Markov Chain Monte Carlo (MCMC) is a sampling algorithm. Instead of finding one best model, "
    "it generates <b>thousands of models</b> that are consistent with the data. "
    "The collection of accepted models forms the <b>posterior distribution</b> — "
    "giving you not just a model but a full picture of what models are plausible.", body))
story.append(Paragraph(
    "The Metropolis-Hastings rule: a candidate model m' is accepted with probability:", body))
story.append(Paragraph("α(m'|m) = min(1,  [p(d|m') × p(m') × q(m|m')] / [p(d|m) × p(m) × q(m'|m)])", code_style))
story.append(Paragraph(
    "If the candidate fits the data better, it's always accepted. If worse, it may still be accepted "
    "with some probability — this prevents getting stuck in local minima.", body))

story.append(Paragraph("4.2  What does Trans-Dimensional Mean?", h2))
story.append(Paragraph(
    "The model is: <b>m = [k, z, σ]</b>", body))
for item in [
    "<b>k</b> — number of layers (this is the dimension, and it varies!)",
    "<b>z</b> — vector of layer interface depths",
    "<b>σ</b> — vector of layer log-conductivities",
]:
    story.append(Paragraph(f"• {item}", bullet))

story.append(Paragraph(
    "At each MCMC step, one of four moves is proposed with equal probability (25% each):", body))

tbl_moves = make_table([
    ["Move", "What Happens", "Effect on k"],
    ["Birth",  "Add a new layer interface at a random depth", "k → k+1"],
    ["Death",  "Remove a randomly selected layer interface",   "k → k−1"],
    ["Move",   "Shift a randomly selected interface depth",    "k unchanged"],
    ["Update", "Perturb a randomly selected layer's conductivity", "k unchanged"],
], col_widths=[2.5*cm, 9.5*cm, 3.5*cm])
story.append(tbl_moves)

story.append(Spacer(1, 0.3*cm))
story.append(Paragraph("4.3  Why Trans-Dimensional is Better", h2))
for pt in [
    "<b>Self-parametrizing:</b> the algorithm finds the right number of layers from the data.",
    "<b>Parsimony (Occam's Razor):</b> mathematically, simpler models (fewer layers) are statistically preferred unless the data demands more complexity.",
    "<b>Automatic discontinuity detection:</b> conductivity jumps emerge as peaks in interface depth probability — no need to specify them.",
    "<b>Full uncertainty quantification:</b> the posterior distribution gives credible intervals at every depth.",
]:
    story.append(Paragraph(f"• {pt}", bullet))

story.append(PageBreak())

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 5 — Bayesian Framework & Maths
# ─────────────────────────────────────────────────────────────────────────────
story.append(Paragraph("5. The Mathematical Framework", h1))
story.append(hr())

story.append(Paragraph("5.1  Bayes' Theorem", h2))
story.append(Paragraph("The foundation:", body))
story.append(Paragraph("p(m | d)  ∝  p(d | m)  ×  p(m)", code_style))

tbl_bayes = make_table([
    ["Term", "Name", "Meaning"],
    ["p(m|d)", "Posterior",  "Probability of model m given the observed data d — this is what we want"],
    ["p(d|m)", "Likelihood", "How well does model m predict the data? Computed via forward modelling"],
    ["p(m)",   "Prior",      "What we believe about models before seeing any data"],
], col_widths=[2.5*cm, 3.0*cm, 10.0*cm])
story.append(tbl_bayes)
story.append(Spacer(1, 0.3*cm))

story.append(Paragraph("5.2  The Likelihood Function", h2))
story.append(Paragraph("Data errors are assumed Gaussian, so:", body))
story.append(Paragraph(
    "p(d|m) ∝ exp( −½ × Σⱼ (dⱼ − Fⱼ(m))ᵀ Cⱼ⁻¹ (dⱼ − Fⱼ(m)) )", code_style))
for item in [
    "<b>dⱼ</b> — observed data for data type j (MT or GDS)",
    "<b>Fⱼ(m)</b> — forward model prediction (computed analytically from EM theory)",
    "<b>Cⱼ</b> — data covariance matrix (diagonal: assumes uncorrelated errors)",
]:
    story.append(Paragraph(f"  {item}", sub_bullet))

story.append(Paragraph("5.3  Prior Distributions", h2))
story.append(Paragraph("<b>Prior on number of layers k:</b> Uniform between kmin and kmax", body))
story.append(Paragraph("p(k) = 1 / (kmax − kmin + 1)", code_style))

story.append(Paragraph("<b>Prior on interface depths z:</b>", body))
story.append(Paragraph("p(z|k) = (k−1)! / (Δz)^(k−1)     [Poisson process on depth interval]", code_style))

story.append(Paragraph("<b>Two options for conductivity prior:</b>", body))
story.append(Paragraph("(1) Uniform prior:", body))
story.append(Paragraph("p(σ|k) = 1 / (Δσ)^k", code_style))
story.append(Paragraph(
    "Simple but allows unrealistic oscillations where data has no resolution.", body))

story.append(Paragraph("(2) Smooth prior (preferred):", body))
story.append(Paragraph(
    "p(σ|k) ∝ exp( −(∇σ)ᵀ Cσ⁻¹ (∇σ) / 2 )     where ∇σᵢ = σᵢ₊₁ − σᵢ", code_style))
story.append(Paragraph(
    "Penalises large conductivity jumps between adjacent layers. "
    "Prior covariance Cσ controls how smooth — smaller value = smoother model. "
    "The authors found <b>Cσ = 0.5</b> works best.", body))

story.append(Paragraph("5.4  Acceptance Probabilities for Each Move", h2))
tbl_acc = make_table([
    ["Move",   "Acceptance Probability α(m'|m)"],
    ["Birth",  "min(1, [p(d|m')/p(d|m)] × [p(σ'|k')/p(σ|k)] × √(2π) σ_σ × exp((σ−σ')²/2σ_σ²))"],
    ["Death",  "min(1, [p(d|m')/p(d|m)] × [p(σ'|k')/p(σ|k)] × (1/√(2π) σ_σ) × exp(−(σ−σ')²/2σ_σ²))"],
    ["Move",   "min(1, [p(d|m')/p(d|m)] × [p(σ'|k')/p(σ|k)])"],
    ["Update", "min(1, [p(d|m')/p(d|m)] × [p(σ'|k')/p(σ|k)])"],
], col_widths=[2.0*cm, 13.5*cm])
story.append(tbl_acc)

story.append(PageBreak())

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 6 — Algorithm & Implementation
# ─────────────────────────────────────────────────────────────────────────────
story.append(Paragraph("6. Algorithm Flow & Implementation", h1))
story.append(hr())

story.append(Paragraph("6.1  Algorithm Steps", h2))
steps = [
    ("Initialise", "Start with a 2-layer model; interface depth and conductivities are random within prior bounds."),
    ("Propose",    "Choose one of Birth/Death/Move/Update at random (25% each). Generate candidate model m'."),
    ("Evaluate",   "Run forward model F(m') to compute predicted data. Calculate likelihood p(d|m')."),
    ("Accept/Reject","Compute α(m'|m). Draw random r ∈ [0,1]. If r < α, accept m'; else keep m."),
    ("Burn-in",    "Discard the first ~10,000–200,000 samples (chain needs time to converge)."),
    ("Collect",    "After burn-in, save every 100th accepted model to reduce correlation."),
    ("Posterior",  "Aggregate all saved models → posterior distribution of conductivity vs depth."),
]
for i, (step, desc) in enumerate(steps, 1):
    story.append(Paragraph(f"{i}. <b>{step}:</b> {desc}", bullet))

story.append(Paragraph("6.2  Convergence Check", h2))
story.append(Paragraph(
    "Plot RMS misfit vs. number of iterations for each chain. "
    "All chains should converge to RMS ≈ 1.0 (meaning models fit data within error bars). "
    "Multiple chains with different starting points ensure the algorithm isn't stuck in a local region.", body))

story.append(Paragraph("6.3  Parallel Implementation (MPI)", h2))
for pt in [
    "Code written in <b>C++</b>, parallelised with <b>MPI</b>.",
    "Run <b>48 Markov chains simultaneously</b>, each with a different random starting model.",
    "Multiple chains escape local probability maxima and cover the model space better.",
    "Total run time for 48-chain joint inversion on HPC: <b>~2 minutes</b>.",
    "Open-source code: <b>github.com/hongbo-yao/BayesMTGDS-released</b>",
]:
    story.append(Paragraph(f"• {pt}", bullet))

story.append(Paragraph("6.4  Model Parametrisation", h2))
story.append(Paragraph(
    "The Earth is modelled as <b>1D horizontal layers</b> from surface to core-mantle boundary (2890 km). "
    "Core conductivity is fixed at 5×10⁵ S/m. "
    "Log-conductivity parametrisation ensures positivity and handles the wide dynamic range (10⁻⁴ to 10² S/m).", body))
story.append(Paragraph(
    "Minimum layer thickness: h_min = (z_max − z_min) / (2 × k_max)    [prevents unrealistically thin layers]", code_style))

story.append(PageBreak())

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 7 — Synthetic Tests
# ─────────────────────────────────────────────────────────────────────────────
story.append(Paragraph("7. Synthetic Data Tests", h1))
story.append(hr())
story.append(Paragraph(
    "Before applying to real data, the authors validate their method on synthetic data "
    "(known true model → generate synthetic data with 3% Gaussian noise → invert → compare).", body))

story.append(Paragraph("7.1  Test 1: Separate vs. Joint Inversion", h2))
story.append(Paragraph(
    "A globally averaged Earth conductivity model (from Kuvshinov et al. 2021) was used as the true model. "
    "Synthetic MT, Sq-G2L, and Dst-Q responses were generated and inverted separately and jointly.", body))

tbl_sep = make_table([
    ["Inversion Type", "Depth Range Well-Constrained", "Most Probable # Layers"],
    ["MT only",        "0 – 400 km",                  "11"],
    ["Sq (ionospheric) only", "100 – 600 km",          "8"],
    ["Dst (magnetospheric) only", "400 km – lower mantle", "5"],
    ["Joint (MT + Sq + Dst)", "Full depth 0 – 2000 km", "12"],
], col_widths=[4.5*cm, 5.5*cm, 5.5*cm])
story.append(tbl_sep)
story.append(Spacer(1, 0.2*cm))
story.append(Paragraph(
    "Key result: Joint inversion recovered the true model with <b>narrower credible intervals</b> "
    "and improved resolution at all depths. The true model had 37 layers; the algorithm preferred 12 — "
    "demonstrating parsimony.", body))

story.append(Paragraph("7.2  Test 2: Effect of Prior Distribution", h2))
story.append(Paragraph("Three prior settings were compared on a smooth model and a blocky (sharp jumps) model:", body))

tbl_prior = make_table([
    ["Prior",          "Behaviour",                                      "Verdict"],
    ["Uniform",        "Large uncertainty where data has no resolution; unrealistic oscillations possible", "Works but not ideal"],
    ["Smooth (σ=1.0)", "Suppresses oscillations; moderate smoothing",    "Good"],
    ["Smooth (σ=0.5)", "Tighter smoothing; smaller credible intervals; most realistic", "Best — chosen for field data"],
], col_widths=[3.5*cm, 8.5*cm, 3.5*cm])
story.append(tbl_prior)
story.append(Spacer(1, 0.2*cm))
story.append(Paragraph(
    "Importantly: <b>all three priors correctly detected the preset layer interfaces</b>. "
    "The choice of prior affects model smoothness but not the ability to find discontinuities.", body))

story.append(PageBreak())

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 8 — Real Data: Tucson
# ─────────────────────────────────────────────────────────────────────────────
story.append(Paragraph("8. Real Data Application: Tucson Observatory", h1))
story.append(hr())

story.append(Paragraph("8.1  Data Used", h2))
for pt in [
    "<b>MT data:</b> Very long-period (0.19–5 days), from Egbert et al. (1992) using 11 years of electric potential + geomagnetic data at Tucson, Arizona, USA.",
    "<b>GDS C-responses:</b> Re-estimated by the authors from <b>100+ years (1919–2020)</b> of Tucson observatory data. Longer baseline → more reliable, lower-uncertainty responses.",
    "IGRF-13 model used to remove main field and secular variation from raw data before estimation.",
]:
    story.append(Paragraph(f"• {pt}", bullet))

story.append(Paragraph("8.2  MT Error Floor Investigation", h2))
story.append(Paragraph(
    "The MT apparent resistivity and phase from Egbert et al. (1992) are not mutually consistent "
    "with a 1D model (real Earth isn't perfectly 1D). The authors tested 6 error floor assignments:", body))

tbl_err = make_table([
    ["Dataset", "Error Floor (ρₐ / phase)", "RMS Misfit", "Lower Mantle Conductivity Result"],
    ["1 — All periods, default errors", "Default", "~3.6", "Unrealistic (tens of S/m)"],
    ["2 — Periods < 1d, default errors", "Default", "~1.9", "Unrealistic lower mantle"],
    ["3 — Periods 1–5d, default errors", "Default", "~1.7", "Realistic deep, poor upper"],
    ["4 — All periods", "3.5% / 1°",   "Moderate", "Better"],
    ["5 — All periods", "5% / 1.5°",   "Better",   "Better"],
    ["6 — All periods", "10% / 2°",    "~1.14",    "Realistic (order of 1 S/m) ✓"],
], col_widths=[4.0*cm, 3.5*cm, 2.0*cm, 6.0*cm])
story.append(tbl_err)
story.append(Spacer(1, 0.2*cm))
story.append(Paragraph("<b>Chosen: Dataset 6</b> — error floor 10% for ρₐ, 2° for phase.", highlight))

story.append(Paragraph("8.3  Inversion Setup", h2))
for pt in [
    "48 Markov chains run simultaneously on HPC (48 cores, 192 GB RAM).",
    "2 million MCMC iterations per chain. Burn-in: 200,000 samples.",
    "Every 100th post-burn-in model saved.",
    "Also inverted using deterministic L-BFGS for comparison.",
    "Total run time for 48-chain joint inversion: <b>~125 seconds (~2 min)</b>.",
]:
    story.append(Paragraph(f"• {pt}", bullet))

story.append(PageBreak())

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 9 — Results
# ─────────────────────────────────────────────────────────────────────────────
story.append(Paragraph("9. Key Results", h1))
story.append(hr())

story.append(Paragraph("9.1  Conductivity Structure Beneath Tucson", h2))
tbl_res = make_table([
    ["Depth Range", "Avg. Conductivity", "Conductance (S)", "Interpretation"],
    ["0 – 85 km",    "~0.015 S/m", "50–2900 S (avg 1275 S)",       "Lithosphere"],
    ["85 – 440 km",  "~0.06 S/m",  "16,000–37,000 S (avg 21,300 S)","Asthenosphere"],
    ["440 – 870 km", "~0.39 S/m",  "100,000–260,000 S (avg 167,000 S)","Mantle Transition Zone"],
    ["Below 900 km", "~1 S/m",     "—",                              "Lower Mantle"],
], col_widths=[2.8*cm, 3.0*cm, 5.0*cm, 4.7*cm])
story.append(tbl_res)

story.append(Spacer(1, 0.3*cm))
story.append(Paragraph("9.2  Two Detected Conductivity Discontinuities", h2))

story.append(Paragraph("Discontinuity 1: ~85 km — Lithosphere-Asthenosphere Boundary (LAB)", h3))
for pt in [
    "Sharp conductivity increase from lithosphere (~0.015 S/m) to asthenosphere (~0.06 S/m).",
    "High interface probability peak — well-constrained by MT data.",
    "<b>Sensitivity test:</b> removing the jump (model LAB1) increases total RMS by 188%. Halving it (LAB2) increases RMS by 83%. The data <i>requires</i> this jump.",
    "Depth range: 85–110 km. Consistent with seismic LAB estimates beneath western USA (60–104 km from multiple studies).",
    "Likely caused by thermal gradient and/or presence of partial melt/fluids in the asthenosphere.",
]:
    story.append(Paragraph(f"• {pt}", bullet))

story.append(Spacer(1, 0.15*cm))
story.append(Paragraph("Discontinuity 2: ~440 km — Upper Interface of Mantle Transition Zone", h3))
for pt in [
    "Conductivity jumps from ~0.06 S/m (asthenosphere) to ~0.39 S/m (transition zone).",
    "Constrained simultaneously by MT and GDS data.",
    "<b>Sensitivity test:</b> removing the jump (MTZ1) increases total RMS by 204%. Halving it (MTZ2) increases by 65%.",
    "Depth range: 440–460 km. Likely related to the global <b>410 km seismic discontinuity</b> (olivine → wadsleyite phase transition).",
    "May reflect enhanced conductivity due to water stored in wadsleyite (high water solubility compared to olivine).",
]:
    story.append(Paragraph(f"• {pt}", bullet))

story.append(Spacer(1, 0.2*cm))
story.append(Paragraph(
    "These discontinuities were detected AUTOMATICALLY by the trans-dimensional algorithm — "
    "no layer interfaces were specified in the inversion setup.",
    highlight))

story.append(PageBreak())

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 10 — Comparison Table
# ─────────────────────────────────────────────────────────────────────────────
story.append(Paragraph("10. Method Comparison: Bayesian vs. Deterministic", h1))
story.append(hr())

tbl_comp = make_table([
    ["Feature",                        "Trans-Dimensional Bayesian", "Deterministic (L-BFGS)"],
    ["Model uncertainty",              "✓ Full posterior distribution", "✗ Limited / none"],
    ["Number of layers",               "✓ Self-determined by data",  "✗ Must be fixed manually"],
    ["Detect discontinuities",         "✓ Automatic (interface peaks)", "✗ Requires explicit constraints"],
    ["Starting model dependence",      "✓ None (random init)",       "✗ Sensitive to starting model"],
    ["Local minima",                   "✓ Escaped via multiple chains","✗ Can get trapped"],
    ["Parsimony (simplest model)",     "✓ Built into acceptance rule","✗ Regularisation needed"],
    ["Computational cost",             "Fast with MPI (~2 min, 48 chains)", "Very fast (seconds)"],
    ["Works for 3D problems",          "✗ Not feasible (too expensive)","✓ Yes"],
    ["Quantitative credible intervals","✓ Yes (e.g. 90% CI)",        "✗ No"],
], col_widths=[5.5*cm, 5.5*cm, 4.5*cm])
story.append(tbl_comp)

story.append(section_break())

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 11 — Key Concepts Glossary
# ─────────────────────────────────────────────────────────────────────────────
story.append(Paragraph("11. Key Concepts Glossary", h1))
story.append(hr())

glossary = [
    ("Posterior Distribution", "The result of Bayesian inversion. A probability distribution over all plausible models given the data. Encodes both the best-fit model and its uncertainty."),
    ("Prior Distribution", "What you believe about the model before seeing data. Can be uniform (no preference) or informative (e.g., smooth models preferred)."),
    ("Likelihood", "How probable is the observed data given a specific model? Computed using forward modelling + data error model."),
    ("MCMC", "Markov Chain Monte Carlo — a random walk algorithm that generates samples from the posterior distribution by accepting/rejecting candidate models probabilistically."),
    ("Trans-Dimensional / rjMCMC", "MCMC where the dimension of the model (here: number of layers) is itself an unknown, treated as a free parameter. Uses reversible jump moves (birth/death)."),
    ("Parsimony", "The tendency of trans-dimensional MCMC to prefer simpler models. Fewer layers = higher prior probability. Complexity is added only when data requires it."),
    ("Credible Interval", "Bayesian equivalent of a confidence interval. The 90% credible interval means 90% of all accepted models fall within this range at a given depth."),
    ("Burn-in Period", "The early part of an MCMC chain, before it converges to sampling the true posterior. These samples are discarded."),
    ("Forward Model", "The physics calculation: given a conductivity model, compute what the data should look like. Uses analytic EM solutions (Ward & Hohmann 1987; Kuvshinov & Semenov 2012)."),
    ("RMS Misfit", "Root Mean Square data misfit. RMS ≈ 1.0 means the model fits the data within the assigned error bars — convergence criterion."),
    ("LAB", "Lithosphere-Asthenosphere Boundary. The base of the rigid tectonic plate. Detected here at ~85 km depth beneath Tucson."),
    ("Mantle Transition Zone", "Layer from 410–660 km depth. Bounded by mineral phase transitions: olivine→wadsleyite at 410 km, wadsleyite→ringwoodite at 520 km, ringwoodite→bridgmanite at 660 km."),
    ("MT Impedance (Z)", "Complex transfer function relating horizontal electric and magnetic fields at the surface. Its magnitude and phase give apparent resistivity and phase — the two MT observables."),
    ("C-response", "A GDS transfer function (Banks 1969) relating vertical and horizontal geomagnetic field components. Sensitive to conductivity at depths of hundreds of km."),
    ("G2L Transfer Functions", "Global-to-Local TFs (Püthe et al. 2015). Relate global spherical harmonic source coefficients to local magnetic field at a single observatory — handles complex source geometry."),
    ("MPI", "Message Passing Interface — parallelisation protocol used to run multiple independent Markov chains simultaneously on multi-core HPC systems."),
    ("Error Floor", "A minimum assigned uncertainty for data that may have underestimated measurement errors. Applied here to MT data to ensure physically realistic 1D inversions."),
    ("Conductance", "Conductivity × thickness product (unit: Siemens, S). A useful integrated measure for a depth layer."),
]

for term, defn in glossary:
    story.append(KeepTogether([
        Paragraph(f"<b>{term}</b>", ParagraphStyle("gt", parent=body,
            textColor=colors.HexColor("#1a237e"), spaceBefore=6, spaceAfter=1)),
        Paragraph(defn, ParagraphStyle("gd", parent=body,
            leftIndent=12, spaceAfter=2, textColor=colors.HexColor("#37474f"))),
    ]))

story.append(PageBreak())

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 12 — Limitations
# ─────────────────────────────────────────────────────────────────────────────
story.append(Paragraph("12. Limitations", h1))
story.append(hr())
for pt in [
    "<b>1D only:</b> The MCMC framework only handles horizontally layered Earth models. Real Earth is 3D — lateral heterogeneity, ocean induction effects, and near-surface distortions are ignored.",
    "<b>Not feasible for 3D:</b> The number of model parameters in 3D makes MCMC computationally impractical.",
    "<b>Correlated noise:</b> The likelihood assumes uncorrelated data errors. In practice, field EM data often has correlated noise (e.g., from cultural EM sources), which can bias results.",
    "<b>Ocean induction:</b> Not treated here. For island or coastal observatories, the highly conductive ocean significantly distorts EM signals and must be accounted for in 3D forward modelling.",
    "<b>Source effect:</b> MT assumes plane-wave source. At very long periods, this assumption breaks down.",
]:
    story.append(Paragraph(f"• {pt}", bullet))

story.append(section_break())

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 13 — What's Novel
# ─────────────────────────────────────────────────────────────────────────────
story.append(Paragraph("13. What Is New in This Paper", h1))
story.append(hr())
for i, pt in enumerate([
    "First trans-dimensional Bayesian MCMC framework for joint inversion of both MT and GDS data.",
    "Supports all major GDS transfer function types (Q, C, local C, G2L) in a single framework.",
    "New 100+ year GDS C-response dataset estimated for Tucson (1919–2020).",
    "Automatic detection of LAB at ~85 km and MTZ interface at ~440 km beneath Tucson — without prior constraints.",
    "Open-source C++ code released publicly: github.com/hongbo-yao/BayesMTGDS-released",
], 1):
    story.append(Paragraph(f"{i}. {pt}", bullet))

story.append(section_break())

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 14 — Summary
# ─────────────────────────────────────────────────────────────────────────────
story.append(Paragraph("14. One-Page Summary", h1))
story.append(hr())

summary_data = [
    ["Aspect", "Answer"],
    ["What problem?",
     "Imaging Earth's deep electrical conductivity structure from crust to lower mantle"],
    ["What data?",
     "MT (surface EM, periods ~seconds to days) + GDS (geomagnetic field, periods hours to months)"],
    ["What method?",
     "Trans-dimensional Bayesian MCMC — samples the posterior distribution while the number of layers self-adapts"],
    ["Key improvement over old methods?",
     "No fixed parametrisation; full uncertainty quantification; automatic discontinuity detection; no local minima"],
    ["What did synthetic tests show?",
     "Joint inversion beats separate inversions. Smooth prior outperforms uniform prior."],
    ["What was found beneath Tucson?",
     "LAB at ~85 km and MTZ interface at ~440 km, both confirmed by sensitivity tests"],
    ["Limitations?",
     "1D only; correlated noise not handled; ocean effect not included"],
    ["Code available?",
     "Yes — github.com/hongbo-yao/BayesMTGDS-released"],
]

tbl_summary = make_table(summary_data, col_widths=[4.0*cm, 11.5*cm])
story.append(tbl_summary)

story.append(Spacer(1, 1*cm))
story.append(hr())
story.append(Paragraph(
    "Generated from paper DOI: 10.1093/gji/ggad029  |  Study guide prepared April 2026",
    ParagraphStyle("footer", parent=base["Normal"],
        fontSize=8, textColor=colors.HexColor("#9e9e9e"), alignment=TA_CENTER)))

# ── Build ────────────────────────────────────────────────────────────────────
doc.build(story)
print(f"PDF created: {OUTPUT}")
