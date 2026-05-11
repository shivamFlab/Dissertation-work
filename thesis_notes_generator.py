"""
Generate thesis speaking/learning notes PDF.
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                 HRFlowable, PageBreak, Table, TableStyle,
                                 ListFlowable, ListItem)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY

# ── Output path ──────────────────────────────────────────────────────────────
OUT = "/Users/shivamkanchole/Desktop/Dissertation_work/Thesis_Study_Notes.pdf"

doc = SimpleDocTemplate(
    OUT,
    pagesize=A4,
    leftMargin=2*cm, rightMargin=2*cm,
    topMargin=2.2*cm, bottomMargin=2.2*cm,
    title="Thesis Study Notes — Bayesian MT Inversion",
    author="Shivam Kanchole"
)

W = A4[0] - 4*cm   # usable width

# ── Colour palette ────────────────────────────────────────────────────────────
DARK_BLUE   = colors.HexColor("#1a237e")
MID_BLUE    = colors.HexColor("#1565c0")
ACCENT      = colors.HexColor("#e53935")
GREEN       = colors.HexColor("#2e7d32")
ORANGE      = colors.HexColor("#e65100")
PURPLE      = colors.HexColor("#6a1b9a")
BG_YELLOW   = colors.HexColor("#fffde7")
BG_BLUE     = colors.HexColor("#e3f2fd")
BG_GREEN    = colors.HexColor("#e8f5e9")
BG_RED      = colors.HexColor("#ffebee")
LIGHT_GREY  = colors.HexColor("#f5f5f5")
MID_GREY    = colors.HexColor("#9e9e9e")
DARK_GREY   = colors.HexColor("#424242")

# ── Styles ────────────────────────────────────────────────────────────────────
base = getSampleStyleSheet()

def S(name, parent="Normal", **kw):
    return ParagraphStyle(name, parent=base[parent], **kw)

cover_title = S("cover_title",
    fontSize=28, textColor=DARK_BLUE, spaceAfter=8,
    alignment=TA_CENTER, fontName="Helvetica-Bold", leading=34)

cover_sub = S("cover_sub",
    fontSize=14, textColor=MID_BLUE, spaceAfter=6,
    alignment=TA_CENTER, fontName="Helvetica", leading=18)

cover_meta = S("cover_meta",
    fontSize=10, textColor=MID_GREY, alignment=TA_CENTER,
    fontName="Helvetica", spaceAfter=4)

ch_title = S("ch_title",
    fontSize=20, textColor=DARK_BLUE, spaceBefore=18, spaceAfter=8,
    fontName="Helvetica-Bold", leading=24,
    borderPad=4)

sec_title = S("sec_title",
    fontSize=14, textColor=MID_BLUE, spaceBefore=12, spaceAfter=4,
    fontName="Helvetica-Bold", leading=17)

subsec_title = S("subsec_title",
    fontSize=12, textColor=PURPLE, spaceBefore=8, spaceAfter=3,
    fontName="Helvetica-Bold", leading=15)

body = S("body", fontSize=10.5, leading=15, spaceAfter=6,
    alignment=TA_JUSTIFY, textColor=DARK_GREY)

bullet_style = S("bullet_style", fontSize=10.5, leading=14, spaceAfter=3,
    textColor=DARK_GREY, leftIndent=12)

caption_style = S("caption_style", fontSize=9.5, leading=13, spaceAfter=4,
    textColor=colors.HexColor("#555555"), fontName="Helvetica-Oblique",
    leftIndent=10)

tip_style = S("tip_style", fontSize=10.5, leading=14, spaceAfter=5,
    textColor=colors.HexColor("#004d40"), leftIndent=8,
    fontName="Helvetica")

keyword_style = S("keyword_style", fontSize=10, leading=14, spaceAfter=4,
    textColor=DARK_GREY, leftIndent=6)

# ── Helper functions ──────────────────────────────────────────────────────────
def HR():
    return HRFlowable(width="100%", thickness=0.8, color=MID_BLUE,
                      spaceAfter=4, spaceBefore=4)

def thin_HR():
    return HRFlowable(width="100%", thickness=0.4, color=MID_GREY,
                      spaceAfter=3, spaceBefore=3)

def SP(n=6):
    return Spacer(1, n)

def tip_box(text, bg=BG_YELLOW, label="💡 Simple way to think about it:"):
    data = [[Paragraph(f"<b>{label}</b><br/>{text}", tip_style)]]
    t = Table(data, colWidths=[W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), bg),
        ("BOX",        (0,0), (-1,-1), 0.8, colors.HexColor("#bdbdbd")),
        ("TOPPADDING",    (0,0), (-1,-1), 7),
        ("BOTTOMPADDING", (0,0), (-1,-1), 7),
        ("LEFTPADDING",   (0,0), (-1,-1), 10),
        ("RIGHTPADDING",  (0,0), (-1,-1), 10),
    ]))
    return t

def key_box(text, bg=BG_BLUE):
    data = [[Paragraph(text, keyword_style)]]
    t = Table(data, colWidths=[W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), bg),
        ("BOX",        (0,0), (-1,-1), 0.6, MID_BLUE),
        ("TOPPADDING",    (0,0), (-1,-1), 6),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6),
        ("LEFTPADDING",   (0,0), (-1,-1), 10),
        ("RIGHTPADDING",  (0,0), (-1,-1), 10),
    ]))
    return t

def fig_box(label, description):
    data = [[Paragraph(f"<b>Figure description — {label}</b><br/>{description}", caption_style)]]
    t = Table(data, colWidths=[W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), LIGHT_GREY),
        ("BOX",        (0,0), (-1,-1), 0.6, MID_GREY),
        ("LEFTPADDING",   (0,0), (-1,-1), 10),
        ("RIGHTPADDING",  (0,0), (-1,-1), 10),
        ("TOPPADDING",    (0,0), (-1,-1), 6),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6),
    ]))
    return t

def bul(items, style=bullet_style):
    return ListFlowable(
        [ListItem(Paragraph(i, style), bulletColor=MID_BLUE, leftIndent=16) for i in items],
        bulletType="bullet", leftIndent=10, spaceAfter=4)

def num_list(items, style=bullet_style):
    return ListFlowable(
        [ListItem(Paragraph(i, style), leftIndent=16) for i in items],
        bulletType="1", leftIndent=10, spaceAfter=4)

def metric_table(rows):
    header = [Paragraph(h, ParagraphStyle("th", fontSize=9.5,
              fontName="Helvetica-Bold", textColor=colors.white)) for h in rows[0]]
    data = [header] + [
        [Paragraph(str(c), ParagraphStyle("td", fontSize=9.5, leading=13)) for c in r]
        for r in rows[1:]
    ]
    col_n = len(rows[0])
    col_w = W / col_n
    t = Table(data, colWidths=[col_w]*col_n, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), MID_BLUE),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, BG_BLUE]),
        ("GRID",       (0,0), (-1,-1), 0.4, MID_GREY),
        ("TOPPADDING",    (0,0), (-1,-1), 4),
        ("BOTTOMPADDING", (0,0), (-1,-1), 4),
        ("LEFTPADDING",   (0,0), (-1,-1), 6),
        ("RIGHTPADDING",  (0,0), (-1,-1), 6),
    ]))
    return t

# ═══════════════════════════════════════════════════════════════════════════════
# BUILD STORY
# ═══════════════════════════════════════════════════════════════════════════════
story = []

# ── COVER ─────────────────────────────────────────────────────────────────────
story += [
    SP(60),
    Paragraph("Thesis Study Notes", cover_title),
    SP(4),
    Paragraph("Bayesian Transdimensional MT Inversion<br/>Eastern North America", cover_sub),
    SP(10),
    HR(),
    SP(6),
    Paragraph("Written in plain, simple language for self-study and viva preparation", cover_meta),
    Paragraph("Shivam Kanchole · IIT Roorkee M.Tech Dissertation · 2026", cover_meta),
    SP(6),
    HR(),
    SP(20),
    tip_box(
        "These notes explain everything in the thesis — the theory, the method, every figure, "
        "and every result — as if you are hearing it for the first time. No prior knowledge needed. "
        "Read this from start to end once, then use it as a revision reference before your presentation.",
        bg=BG_GREEN, label="How to use these notes:"
    ),
    PageBreak(),
]

# ─────────────────────────────────────────────────────────────────────────────
# CHAPTER 0 — BIG PICTURE
# ─────────────────────────────────────────────────────────────────────────────
story += [
    Paragraph("START HERE — The Big Picture", ch_title),
    HR(),
    Paragraph(
        "Before going into any detail, here is the one-paragraph summary of the entire thesis "
        "in the simplest words possible:",
        body),
    SP(4),
    tip_box(
        "We have a way of measuring the Earth's electrical properties from the surface — it is called "
        "Magnetotellurics (MT). We collected MT measurements from 23 locations across Eastern North America. "
        "We then ran a computer program that tries thousands of different underground rock models until it "
        "finds the ones that best match the measurements. Instead of giving one single answer, our method "
        "gives a full range of possible answers with a confidence level at every depth. "
        "This tells us not just WHAT the rock looks like underground, but also HOW CONFIDENT we are "
        "about it at every depth. We did this for 4 carefully chosen locations and compared the results "
        "to a simple independent check called the Niblett–Bostick transform. Everything agreed, "
        "which means our results are trustworthy.",
        bg=BG_GREEN, label="THE WHOLE THESIS IN ONE PARAGRAPH:"
    ),
    SP(10),
    Paragraph("Key Words You Must Know Before Reading Anything Else", sec_title),
    SP(4),
    metric_table([
        ["Word / Term", "What it means in simple language"],
        ["Resistivity (ρ)", "How strongly a rock resists the flow of electricity. High resistivity = good insulator (like cold dry granite). Low resistivity = good conductor (like salty water or hot melt)."],
        ["MT (Magnetotellurics)", "A method that uses natural radio waves from lightning and the sun to measure resistivity underground — without drilling."],
        ["Bayesian Inversion", "A method where the computer tries many possible underground models and keeps track of which ones fit the data, giving a PROBABILITY for each answer."],
        ["RJMCMC", "The specific computer algorithm used. It randomly explores different models. It can also decide HOW MANY layers exist underground — that is the 'transdimensional' part."],
        ["Posterior / Posterior PDF", "The final probability picture: at each depth, a colour map showing which resistivity values are most likely."],
        ["nRMS", "A number that tells you how well the model fits the data. An nRMS of 1.0 is perfect. Below 0.3 or above 1.3 means something is off."],
        ["KL Divergence", "Measures how much the data taught us beyond what we already assumed. Higher = the data were very informative."],
        ["Niblett–Bostick (NB)", "A quick calculation (no computer needed) that converts the raw measurements into a rough depth profile. Used as a sanity check."],
        ["Tectonic Province", "A region of the Earth with a similar geological history — e.g. a craton (old stable rock) vs a passive margin (near the ocean)."],
        ["LAB", "Lithosphere–Asthenosphere Boundary — the base of the rigid outer shell of the Earth, below which the rock is hot and weak."],
    ]),
    PageBreak(),
]

# ─────────────────────────────────────────────────────────────────────────────
# CHAPTER 1 — MT METHOD
# ─────────────────────────────────────────────────────────────────────────────
story += [
    Paragraph("Chapter 1 — What is Magnetotellurics (MT)?", ch_title),
    HR(),
    Paragraph("Where does the signal come from?", sec_title),
    Paragraph(
        "Lightning around the world and solar wind hitting the Earth's magnetic field "
        "create natural electromagnetic (EM) waves all the time. These waves travel downward "
        "into the ground. As they go deeper, they slow down and get absorbed. "
        "The key insight: <b>long-period (slow) waves go deeper than short-period (fast) waves.</b> "
        "So by measuring waves at many different periods (from 1 second to 10,000 seconds), "
        "we can 'see' from a few kilometres to hundreds of kilometres underground.",
        body),
    SP(4),
    tip_box(
        "Think of it like X-rays at a hospital. Different 'frequencies' of X-rays penetrate "
        "to different depths in the body. Short X-rays show the skin; long X-rays show the bones. "
        "In MT: short-period waves show shallow rocks; long-period waves show the deep mantle.",
        bg=BG_YELLOW),
    SP(8),
    Paragraph("What do we actually measure?", sec_title),
    Paragraph(
        "At each station we place sensors on the ground that measure two things simultaneously:",
        body),
    bul([
        "<b>Electric field (E)</b> — how the electric field varies with time (measured with two buried electrodes).",
        "<b>Magnetic field (H)</b> — how the magnetic field varies with time (measured with a coil sensor).",
    ]),
    Paragraph(
        "The ratio of E to H at each period is called the <b>impedance (Z)</b>. "
        "From Z we calculate two things we actually use:",
        body),
    bul([
        "<b>Apparent resistivity (ρ_a)</b>: If the Earth had only ONE layer with this resistivity, "
        "it would produce the Z we measured. It changes with period, telling us how resistivity "
        "changes with depth.",
        "<b>Phase (φ)</b>: The time delay between E and H. It tells us whether the resistivity "
        "is increasing or decreasing with depth.",
    ]),
    SP(4),
    tip_box(
        "Apparent resistivity curve going UP with period → resistivity INCREASES with depth (more resistant rock below).<br/>"
        "Apparent resistivity curve going DOWN with period → resistivity DECREASES with depth (more conductive rock below, e.g. melt or brine).",
        bg=BG_YELLOW),
    SP(8),
    Paragraph("Why is resistivity useful for geology?", sec_title),
    Paragraph(
        "Different rocks have very different resistivities. This makes resistivity one of the best "
        "ways to distinguish between rock types underground:",
        body),
    metric_table([
        ["Rock / Material", "Typical Resistivity (Ω·m)", "Why"],
        ["Dry granite (craton)", "1,000 – 100,000", "No fluids, old cold rock"],
        ["Wet sediments", "1 – 100", "Salty water fills pores"],
        ["Sedimentary basin fill", "1 – 50", "Shales, carbonates, brine"],
        ["Lithospheric mantle (cold)", "1,000 – 10,000", "Dry, depleted peridotite"],
        ["Asthenosphere (hot)", "10 – 100", "Partial melt, hot rock"],
        ["Graphite film on faults", "< 1", "Highly conductive mineral"],
    ]),
    SP(4),
    tip_box(
        "The resistivity contrast between a cold cratonic mantle (10,000 Ω·m) and "
        "hot asthenosphere (10 Ω·m) is 1000× — that is a massive signal. "
        "MT can easily detect the boundary between them. This boundary is the LAB "
        "(Lithosphere–Asthenosphere Boundary).",
        bg=BG_YELLOW),
    PageBreak(),
]

# ─────────────────────────────────────────────────────────────────────────────
# CHAPTER 2 — WHY BAYESIAN
# ─────────────────────────────────────────────────────────────────────────────
story += [
    Paragraph("Chapter 2 — Why Bayesian? Old Method vs New Method", ch_title),
    HR(),
    Paragraph("The old way (Deterministic Inversion)", sec_title),
    Paragraph(
        "The traditional approach to MT inversion works like this: the computer tries to find "
        "<b>one best model</b> that fits the data. It adjusts the layer resistivities until "
        "the misfit (error between predicted and observed data) is minimised. "
        "You also have to tell the computer in advance: <b>how many layers</b> the Earth has. "
        "The output is a single resistivity profile.",
        body),
    SP(4),
    key_box(
        "<b>Problems with the old way:</b><br/>"
        "1. You get ONE answer. You do not know if there are other models that fit equally well.<br/>"
        "2. You have to pre-decide how many layers exist — this is an assumption, not a result.<br/>"
        "3. No uncertainty information — you cannot tell which parts of the model are reliable.",
        bg=BG_RED),
    SP(8),
    Paragraph("The new way (Bayesian / RJMCMC Inversion)", sec_title),
    Paragraph(
        "Our method works completely differently. Instead of finding ONE best model, "
        "the computer randomly explores <b>millions of possible models</b>. "
        "It keeps track of how often each model fits the data well. "
        "Models that fit well get visited more often. "
        "At the end, we have a <b>statistical picture</b> — at every depth, we know "
        "the full range of resistivities and how probable each one is.",
        body),
    SP(4),
    tip_box(
        "Imagine you lost your phone somewhere in your house. "
        "Old method: you check the most likely spot (sofa) and declare 'it is on the sofa.' "
        "Bayesian method: you search every room many times, keep a tally of where you "
        "found it each time, and say 'it is on the sofa 70% of the time, on the table 20%, "
        "in the kitchen 10%.' Much more honest and useful!",
        bg=BG_YELLOW),
    SP(6),
    Paragraph(
        "The Bayesian method also solves the problem of deciding how many layers exist. "
        "The algorithm can <b>add or remove layers</b> during its random walk — "
        "this is the 'Reversible-Jump' part of RJMCMC. The number of layers is itself "
        "an output of the inversion, not an input.",
        body),
    SP(4),
    key_box(
        "<b>Key advantage:</b> The posterior PDF (the colour heatmap in all result figures) "
        "shows exactly where we are confident (narrow, bright band = well constrained) "
        "and where we are uncertain (wide spread of colours = poorly constrained). "
        "No other inversion method gives you this directly.",
        bg=BG_BLUE),
    SP(8),
    Paragraph("How does the algorithm work? — The Random Walk", sec_title),
    Paragraph(
        "The RJMCMC sampler is like a random hiker exploring a landscape. "
        "The 'height' at each point represents how well that model fits the data. "
        "The hiker tends to go uphill (better fit) but occasionally goes downhill too "
        "(to avoid getting stuck). After a very long walk, the hiker has visited every "
        "important region in proportion to how good the fit is there. "
        "We record all the visited points — that is our posterior.",
        body),
    SP(4),
    Paragraph("The algorithm proposes 5 types of moves at each step:", subsec_title),
    metric_table([
        ["Move type", "What it does", "How often"],
        ["Birth", "Adds a new layer at a random depth", "5% of moves"],
        ["Death", "Removes a randomly chosen layer", "30% of moves"],
        ["Move node", "Shifts a layer boundary up or down", "35% of moves"],
        ["Change resistivity", "Changes one layer's resistivity", "30% of moves"],
        ["Change noise", "Adjusts the noise level assumption", "Always available"],
    ]),
    SP(6),
    Paragraph("Parallel Tempering — avoiding getting stuck", subsec_title),
    Paragraph(
        "We run <b>10 chains simultaneously</b>. This prevents the algorithm from getting "
        "stuck in one region and missing better solutions elsewhere. "
        "It is like having 10 hikers explore the same landscape independently — "
        "together they cover much more ground.",
        body),
    SP(8),
    Paragraph("Burn-in and Thinning", sec_title),
    Paragraph(
        "When the chains start, they take time to find the good regions of the model space. "
        "We discard the first <b>50% of samples</b> (burn-in period) because they are still "
        "exploring. From the remaining samples we keep only every 25th sample (thinning) "
        "to reduce correlation between consecutive samples. "
        "What is left is a clean, representative ensemble of posterior models.",
        body),
    PageBreak(),
]

# ─────────────────────────────────────────────────────────────────────────────
# CHAPTER 3 — DATA & STUDY AREA
# ─────────────────────────────────────────────────────────────────────────────
story += [
    Paragraph("Chapter 3 — The Data and the Study Area", ch_title),
    HR(),
    Paragraph("Where is the study area?", sec_title),
    Paragraph(
        "Eastern North America (ENA) — roughly from the US midwest to the Atlantic coast, "
        "and from Texas up to southern Canada. It contains a wide variety of geological settings "
        "in a relatively compact area, making it ideal for testing whether our method can "
        "distinguish between different rock types.",
        body),
    SP(4),
    Paragraph("The main geological provinces we deal with:", subsec_title),
    metric_table([
        ["Province", "Location", "What it is"],
        ["Superior Craton / Midcontinent", "Iowa, Minnesota, Kansas", "Ancient (3.5 billion year old) cold stable rock. Very resistive."],
        ["Midcontinent Rift (MCR)", "Iowa through Kansas", "A 1.1 Ga failed rift filled with old flood basalts. Runs through Iowa stations."],
        ["Illinois Basin", "Illinois, Indiana", "A large sedimentary basin — thick layers of old sea sediments above old basement."],
        ["New Madrid Seismic Zone (NMSZ)", "Missouri, Tennessee, Arkansas", "The most earthquake-prone region in eastern USA. Associated with an ancient rift."],
        ["Appalachian Orogen", "Eastern USA", "Old mountain belt, now eroded. Formed by ancient continental collisions."],
        ["Atlantic Coastal Plain", "Georgia, Carolinas, Virginia", "Flat coastal area with thick young sediments above old basement."],
    ]),
    SP(8),
    Paragraph("Where does the data come from?", sec_title),
    Paragraph(
        "The data were downloaded from the IRIS EMTF online archive — a free public database "
        "of MT measurements from two major US programs:",
        body),
    bul([
        "<b>USArray</b>: A large network of instruments that moved across the USA between 2007 and 2018.",
        "<b>USMTArray</b>: A dedicated MT deployment that filled gaps, especially in the eastern US.",
    ]),
    Paragraph(
        "Each station gives us the impedance tensor (the E/H ratios) at many periods, "
        "stored in an XML file. From this we extract the apparent resistivity and phase curves "
        "that we actually invert.",
        body),
    SP(8),
    Paragraph("Dimensionality Screening — selecting 1D stations", sec_title),
    Paragraph(
        "Our inversion assumes the Earth is 1D — meaning resistivity only changes with depth, "
        "not horizontally. This is NOT true everywhere. "
        "We need to test which stations are close enough to 1D for our method to be valid.",
        body),
    SP(4),
    tip_box(
        "The test we use: the <b>Phase Tensor Skew (β)</b>. "
        "For a perfectly 1D Earth, β = 0. The more 3D the Earth is, the larger β gets. "
        "We keep only stations where |β| < 0.10 (very close to 1D). "
        "This gives us <b>209 stations</b> out of many hundreds — the rest are too 3D.",
        bg=BG_YELLOW),
    SP(8),
    Paragraph("Figure Descriptions — Map Figures in the Thesis", sec_title),
    SP(4),
    fig_box("Figure 3.1 — MT Dimensionality Map",
        "A map of Eastern North America showing ALL the MT stations coloured by how 1D they are. "
        "Dark green = very 1D (good for us). Light green = somewhat 1D. Orange = ambiguous. Red = 3D (we skip these). "
        "You can see that the stable interior (craton) has more green stations, while edges and "
        "mountain belts tend to be orange/red. This makes geological sense."),
    SP(4),
    fig_box("Figure 3.2 — 1D vs non-1D Map",
        "Same map but simplified: green dots = 1D stations we kept; red dots = stations we threw away. "
        "209 green stations across Eastern North America form our working set."),
    SP(4),
    fig_box("Figure 3.3 — 1D-Strong Stations Only",
        "Shows only the 209 green (1D-strong) stations. These span all the major provinces: "
        "from the craton in the northwest to the Appalachians and coast in the east."),
    SP(4),
    fig_box("Figure 3.4 — Professional MT Map with Geology",
        "A detailed map showing the 209 stations overlaid on major faults (dark red lines) "
        "and dyke/sill complexes (purple). Province names are labelled. "
        "This is the 'pretty' version of the dimensionality map — the kind you would present to a geologist."),
    SP(4),
    fig_box("Figure 3.6 — Apparent Resistivity Curves",
        "Graphs of apparent resistivity vs period for the selected stations. "
        "Each coloured line is one station. "
        "Notice how different stations have very different shapes — some curves go up, "
        "some go down, some are flat — reflecting the different geology beneath each station."),
    SP(4),
    fig_box("Figure 3.7 — 23 Selected Stations on Lithology Map",
        "Shows the 23 stations we actually inverted (out of the 209), plotted on a map that shows "
        "the surface rock type (lithology). Green dots. The 23 were chosen to cover as many "
        "different geological settings as possible."),
    PageBreak(),
]

# ─────────────────────────────────────────────────────────────────────────────
# CHAPTER 4 — SYNTHETIC TEST
# ─────────────────────────────────────────────────────────────────────────────
story += [
    Paragraph("Chapter 4 — Proving the Method Works (Synthetic Test)", ch_title),
    HR(),
    Paragraph(
        "Before trusting any real results, we need to prove that the algorithm actually "
        "recovers the correct answer when we KNOW what the answer should be. "
        "This is called a synthetic test.",
        body),
    SP(4),
    Paragraph("What we did:", subsec_title),
    num_list([
        "<b>Create a fake Earth</b>: We invented a simple 3-layer model "
        "(0–50 km: 100 Ω·m | 50–150 km: 10,000 Ω·m | 150+ km: 10 Ω·m).",
        "<b>Generate fake MT data</b>: We computed what the MT measurements would look like "
        "above this fake Earth, then added 3% random noise (simulating real measurement errors).",
        "<b>Run the inversion</b>: We ran RJMCMC on the fake data, pretending we did not know "
        "the true answer.",
        "<b>Compare</b>: We checked whether the posterior recovered the correct layers and depths.",
    ]),
    SP(6),
    fig_box("Figure 4.1 — Synthetic Convergence",
        "Two panels. TOP: nRMS (goodness-of-fit) for all 10 chains vs number of samples. "
        "All 10 lines settle to a steady value around 1.0 early on — this means all chains converged. "
        "BOTTOM: Log-likelihood traces — all rise and stabilise. "
        "If the lines did NOT converge, we would have a serious problem."),
    SP(4),
    fig_box("Figure 4.2 — Synthetic Posterior (Linear Depth)",
        "THREE panels side by side. "
        "LEFT: A colour heatmap. X-axis = log10(resistivity), Y-axis = depth (0–350 km). "
        "Brighter yellow = more likely. Red dashed lines = 5th and 95th percentile bounds. "
        "You should see a clear pattern matching our 3 true layers. "
        "CENTRE: Interface probability density — a curve showing where layer boundaries are likely. "
        "Should show two peaks near 50 km and 150 km. "
        "RIGHT: Histogram of number of layers (k). Should peak at k=3."),
    SP(4),
    tip_box(
        "The interface probability density is like asking: 'Where do most of the posterior models "
        "agree that a layer boundary exists?' A tall spike at 50 km means almost every model "
        "the algorithm found has a boundary near 50 km. This is very strong evidence for a real "
        "geological boundary there.",
        bg=BG_YELLOW),
    SP(4),
    fig_box("Figure 4.3 — Synthetic Posterior (Log Depth)",
        "Same as Figure 4.2 but with the depth axis on a logarithmic scale. "
        "This makes the shallow part (0–10 km) easier to see — it spreads it out visually. "
        "The sharp shallow features become more visible."),
    SP(6),
    key_box(
        "<b>Result of synthetic test:</b> The inversion correctly recovered ALL THREE layers. "
        "The interface peaks appeared at exactly 50 km and 150 km. The k histogram peaked at k=3. "
        "This proves the method is implemented correctly. All subsequent results can be trusted.",
        bg=BG_GREEN),
    PageBreak(),
]

# ─────────────────────────────────────────────────────────────────────────────
# CHAPTER 5 — STATION SELECTION
# ─────────────────────────────────────────────────────────────────────────────
story += [
    Paragraph("Chapter 5 — Choosing the 4 Best Stations", ch_title),
    HR(),
    Paragraph(
        "We inverted all 23 stations. Now we need to choose 4 for detailed study. "
        "Why 4? Because showing 23 stations in detail would make the thesis unreadably long. "
        "The 4 should represent the full diversity of Eastern North America.",
        body),
    SP(6),
    Paragraph("The Quality Metrics — How we score each station", sec_title),
    Paragraph("We computed 4 numbers for each station:", body),
    metric_table([
        ["Metric", "What it measures", "Good value means..."],
        ["nRMS closeness to 1.0", "How well the noise model is calibrated", "nRMS close to 1.0 (range 0.3–1.3 is acceptable)"],
        ["Log-likelihood", "How well the final models fit the observed data", "Higher = better fit"],
        ["KL divergence", "How much the data taught us (beyond our prior assumptions)", "Higher = data were very informative"],
        ["Posterior uncertainty (p95–p5)", "Width of the confidence band in log10(ρ) space", "Lower = tighter, more certain answer"],
    ]),
    SP(4),
    Paragraph(
        "We combined these 4 metrics into one <b>composite score</b> "
        "(weighted: nRMS 30%, log-likelihood 25%, KL 20%, uncertainty 15%, sample count 10%). "
        "Then we ranked all 23 stations.",
        body),
    SP(6),
    Paragraph("The Two Selection Criteria", sec_title),
    bul([
        "<b>Criterion 1 — Data quality:</b> nRMS must be between 0.3 and 1.3. "
        "Good convergence. Reasonable posterior constraint.",
        "<b>Criterion 2 — Geological diversity:</b> The 4 stations must NOT all be from "
        "the same province. We need to sample different tectonic settings.",
    ]),
    SP(6),
    Paragraph("Why not the top-4 by score alone?", subsec_title),
    Paragraph(
        "IAN36 (nRMS=0.32) and ILN43 (nRMS=0.48) actually score better than GAX54 "
        "on data quality. BUT — both are located in the same geological province as "
        "IAL37 and IAJ39 (Iowa/midcontinent craton). "
        "Choosing them would give us 4 stations from one geological setting "
        "and zero coverage of the Appalachian coast. "
        "So we chose <b>GAX54</b> instead — the only station on the Atlantic Coastal Plain "
        "in our working set. Geological diversity wins over raw data quality score.",
        body),
    SP(4),
    tip_box(
        "Think of it like choosing a team. Having 4 excellent goalkeepers is useless — "
        "you need a goalkeeper, a defender, a midfielder, and a striker. "
        "Our 4 stations are: 2 craton (IAL37, IAJ39), 1 basin/seismic zone (ILQ44), 1 passive margin (GAX54).",
        bg=BG_YELLOW),
    SP(6),
    Paragraph("Why ILQ44 despite its low composite rank?", subsec_title),
    Paragraph(
        "ILQ44 ranks last in composite score. But its low scores are NOT a sign of bad quality. "
        "They reflect the simple, boring geology beneath it (thick flat sediments). "
        "A flat, uniform response naturally gives: low KL divergence (not much to learn), "
        "low log-likelihood (simple model converges fast). "
        "The nRMS is 0.392 — a perfectly fine fit. "
        "And ILQ44 sits above the Illinois Basin + New Madrid Seismic Zone — "
        "a geologically critical and unique target that no other station covers.",
        body),
    SP(6),
    Paragraph("The Final 4 Selected Stations", sec_title),
    metric_table([
        ["Station", "Location", "Province", "nRMS", "Log-like", "KL Div", "Uncert."],
        ["IAL37_05", "Iowa", "Midcontinent Craton / MCR axis", "1.248", "148.71", "67.44", "0.464"],
        ["IAJ39_05", "Iowa", "MCR eastern flank", "0.853", "43.74", "73.26", "0.314"],
        ["ILQ44_05", "S. Illinois", "Illinois Basin / New Madrid", "0.392", "8.72", "55.80", "0.675"],
        ["GAX54_05", "Georgia", "Appalachian / Coastal Plain", "0.941", "53.18", "59.45", "0.704"],
    ]),
    SP(8),
    Paragraph("Figure Descriptions — Station Selection Figures", sec_title),
    SP(4),
    fig_box("Figure 4.4 — Station Quality Comparison (all 23 stations)",
        "6 bar charts, one for each quality metric. All 23 stations are shown as grey bars. "
        "The 4 selected stations are RED bars with a star (★). "
        "TOP LEFT: nRMS deviation from 1.0 — lower bars are better. Dashed line at nRMS=1. "
        "TOP RIGHT: Log-likelihood — taller bars are better. "
        "MIDDLE LEFT: KL divergence — taller = data more informative. "
        "MIDDLE RIGHT: Posterior uncertainty — shorter bars mean tighter results. "
        "BOTTOM LEFT: Effective sample count. BOTTOM RIGHT: Composite rank score (lower = better overall). "
        "Reading these 6 charts together justifies why we chose the 4 red stations."),
    SP(4),
    fig_box("Figure 4.5 — NB vs Bayesian for All 23 Stations (large panel figure)",
        "23 small panels, one per station. Each panel shows: "
        "blue shaded region = 90% Bayesian confidence interval; "
        "blue line = Bayesian posterior mean; "
        "pink dashed line = Bostick-corrected NB profile. "
        "Where the pink line sits inside the blue region = the two methods agree. "
        "The 4 selected stations have RED borders. "
        "This figure is a global quality check — it shows the NB and Bayesian agree for almost every station."),
    SP(4),
    fig_box("Figure 4.6 — Data Fit for All 23 Stations",
        "23 small panels. Each panel shows: apparent resistivity (y-axis) vs period (x-axis). "
        "Black circles with error bars = real observed data. "
        "Blue line = what our best posterior model predicts. "
        "If the blue line goes through the black circles, the fit is good. "
        "The NRMS value written in each panel confirms this numerically. "
        "Red-bordered panels are the 4 selected stations."),
    SP(4),
    fig_box("Figure 4.7 — Station Location Map",
        "A geographic map of Eastern North America. "
        "Grey circles = all 23 inverted stations. "
        "Coloured stars = the 4 selected stations, annotated with their rank number and nRMS value. "
        "Province labels on the map show which geological region each star belongs to. "
        "Notice how the 4 stars are spread across a wide geographic and geological range."),
    SP(4),
    fig_box("Figure 4.8 — Detailed Data Fit for 4 Selected Stations",
        "Two rows, 4 columns. "
        "TOP ROW: Apparent resistivity vs period for each of the 4 stations. "
        "BOTTOM ROW: Phase vs period for the same stations. "
        "In all 8 panels, blue = predicted, black dots = observed. "
        "Excellent agreement in all panels confirms the inversions are valid."),
    PageBreak(),
]

# ─────────────────────────────────────────────────────────────────────────────
# CHAPTER 6 — RESULTS
# ─────────────────────────────────────────────────────────────────────────────
story += [
    Paragraph("Chapter 6 — The Main Results: What the Earth Looks Like", ch_title),
    HR(),
    Paragraph(
        "For each of the 4 selected stations, we have a series of figures. "
        "Here is how to read each figure type, then what the results mean for each station.",
        body),
    SP(6),
    Paragraph("How to read the Posterior PDF figure (the main result)", sec_title),
    tip_box(
        "There are always 3 panels:<br/><br/>"
        "<b>LEFT PANEL — Resistivity heatmap:</b><br/>"
        "X-axis = log10(resistivity). '0' means 1 Ω·m, '1' means 10 Ω·m, '2' means 100 Ω·m, etc.<br/>"
        "Y-axis = depth in km (0 at top, 350 km at bottom).<br/>"
        "Colour = probability. Bright/warm colours (yellow) = highly probable. Dark = unlikely.<br/>"
        "Dashed lines = 5th and 95th percentile bounds (our 90% confidence interval).<br/><br/>"
        "<b>CENTRE PANEL — Interface probability density:</b><br/>"
        "Each spike/peak marks a depth where many posterior models agree a layer boundary exists. "
        "A tall narrow spike = very confident boundary. A low broad hump = uncertain region.<br/><br/>"
        "<b>RIGHT PANEL — Number of layers (k) histogram:</b><br/>"
        "The bar at k=3 being tallest means most models found by the algorithm have exactly 3 layers. "
        "This is the data telling us how complex the Earth must be at this location.",
        bg=BG_BLUE, label="How to read any posterior figure:"),
    SP(8),
    Paragraph("Station IAL37_05 — Iowa, Midcontinent Craton (Rank 1)", sec_title),
    Paragraph(
        "IAL37 is the BEST station in the dataset by log-likelihood (148.71 — highest of all 23). "
        "It sits above the Midcontinent Rift System in Iowa.",
        body),
    fig_box("Figures 4.9 & 4.10 — Convergence + Posterior (linear & log depth)",
        "Convergence: All 10 chains settle quickly — IAL37 is the most 'well-behaved' station. "
        "Posterior: The heatmap shows a NARROW bright band through 0–200 km — very well constrained. "
        "Near surface (0–10 km): moderately resistive (10–100 Ω·m) = crystalline Iowa crust. "
        "Mid-crust to lithospheric mantle (10–200 km): high resistivity (~1000 Ω·m) = cold depleted craton. "
        "Below 200 km: band widens = we cannot see deeper with the available data. "
        "Interface density: a broad hump around 50–80 km suggests the crust-mantle transition. "
        "k histogram: peaks at k=3 — Earth here has 3 main layers."),
    SP(8),
    Paragraph("Station IAJ39_05 — Iowa, MCR Eastern Flank (Rank 2)", sec_title),
    Paragraph(
        "IAJ39 has the HIGHEST KL divergence (73.26) — the data here were extremely informative. "
        "It also has the LOWEST posterior uncertainty (0.314) of the 4 stations, "
        "meaning the results are very tightly constrained.",
        body),
    fig_box("Figures 4.11 & 4.12 — Convergence + Posterior",
        "Very similar to IAL37 — both are Iowa craton stations. "
        "The posterior band is even narrower (lower uncertainty). "
        "k peaks at k=3. Interface density shows a distinct peak at depth — strong boundary evidence. "
        "The tight posterior confirms this station's data are maximally informative."),
    SP(8),
    Paragraph("Station ILQ44_05 — Illinois Basin / New Madrid Seismic Zone (Rank 4)", sec_title),
    Paragraph(
        "ILQ44 is the most geologically interesting station in many ways. "
        "It sits above the Illinois Basin and near the New Madrid Seismic Zone.",
        body),
    fig_box("Figures 4.13 & 4.14 — Convergence + Posterior",
        "Convergence: chains converge, but nRMS settles below 1 (at ~0.39). "
        "This tells us the noise model inflated the error bars — the station's reported errors "
        "were conservative. The algorithm adjusted automatically. "
        "Posterior LINEAR view: "
        "Near surface (0–5 km): CONDUCTOR — low resistivity (1–10 Ω·m). "
        "This is the Paleozoic sedimentary fill of the Illinois Basin — "
        "thick layers of old sea sediments saturated with brine. "
        "Upper crust (5–30 km): resistivity rises = Precambrian basement. "
        "Lower crust to mantle: moderately resistive. "
        "k histogram peaks at k=4 — one more layer than Iowa stations, reflecting the basin's extra complexity. "
        "LOG DEPTH view: the near-surface conductor is beautifully resolved as a thin conductive layer."),
    SP(4),
    tip_box(
        "The near-surface conductor at ILQ44 is the diagnostic signature of the Illinois Basin. "
        "Illinois Basin sediments are 4–5 km thick and filled with old sea water (brine) — "
        "this makes them very conductive. Our method detected this perfectly.",
        bg=BG_YELLOW),
    SP(8),
    Paragraph("Station GAX54_05 — Atlantic Coastal Plain, Georgia (Rank 3)", sec_title),
    Paragraph(
        "GAX54 is the most geologically distinct station from the Iowa pair. "
        "It sits on the Atlantic Passive Margin — land that formed when the "
        "Atlantic Ocean opened ~200 million years ago.",
        body),
    fig_box("Figures 4.15 & 4.16 — Convergence + Posterior",
        "Convergence: noise hyperparameter stabilises slightly above 1 — meaning the instrument "
        "error bars were slightly too small, and the algorithm inflated them. Healthy behaviour. "
        "Posterior: "
        "Near surface: conductive (thick Coastal Plain sediments). "
        "Crust (5–40 km): resistive but with a wider confidence band than Iowa (more uncertain). "
        "KEY FEATURE: Interface probability density shows a PROMINENT PEAK near 40–50 km. "
        "This marks the MOHO — the crust-mantle boundary at this station is very well constrained. "
        "Below 50 km: the mantle is MORE CONDUCTIVE than Iowa stations (10–100 Ω·m vs 1000+ Ω·m). "
        "This is because the Atlantic margin has a THINNER and WARMER lithosphere than the old craton. "
        "k histogram peaks at k=4."),
    SP(4),
    tip_box(
        "The big story of GAX54: the mantle is conductive (hot/thin lithosphere). "
        "Iowa stations have insulating (cold/thick) lithosphere. "
        "This is exactly what geology predicts — the passive margin is geologically younger "
        "and warmer than the 3.5-billion-year-old craton. Our results confirm it.",
        bg=BG_YELLOW),
    PageBreak(),
]

# ─────────────────────────────────────────────────────────────────────────────
# CHAPTER 7 — CROSS-PLOTS
# ─────────────────────────────────────────────────────────────────────────────
story += [
    Paragraph("Chapter 7 — Cross-Plots: Are the Depths Independent?", ch_title),
    HR(),
    Paragraph(
        "The depth-band cross-plots are scatter plots of resistivity in one depth zone "
        "against resistivity in another depth zone, drawn from the same posterior samples.",
        body),
    SP(4),
    tip_box(
        "Imagine you have 100,000 posterior models. Each model has a resistivity at 5–15 km depth "
        "AND a resistivity at 80–150 km depth. If these two are uncorrelated — the scatter plot "
        "is a round/oval cloud — then the data independently constrain both depths. "
        "If they are correlated (elongated diagonal cloud) then knowing one tells you the other, "
        "meaning we cannot independently resolve both depths.",
        bg=BG_YELLOW),
    SP(6),
    Paragraph("Three depth bands are defined:", body),
    bul([
        "<b>Upper crust</b>: 5–15 km depth.",
        "<b>Lithospheric mantle</b>: 80–150 km depth.",
        "<b>Sub-lithospheric mantle</b>: 200–300 km depth.",
    ]),
    SP(6),
    fig_box("Figure 4.17 — IAL37 Cross-plots",
        "Three well-separated, compact clouds — the three depth zones have very different resistivities "
        "and are independently constrained. This confirms IAL37 has a genuinely 3-layer structure "
        "resolved independently at all three depths."),
    SP(4),
    fig_box("Figure 4.18 — IAJ39 Cross-plots",
        "Even tighter clusters than IAL37 — consistent with the lowest posterior uncertainty "
        "(0.314) of the 4 stations. All three zones are clearly separated."),
    SP(4),
    fig_box("Figure 4.19 — ILQ44 Cross-plots",
        "The upper-crust cloud is shifted towards lower resistivities compared to Iowa stations — "
        "confirming the sedimentary conductor. The lithospheric mantle band shows moderate spread, "
        "consistent with the slightly higher uncertainty at this station (0.675)."),
    SP(4),
    fig_box("Figure 4.20 — GAX54 Cross-plots",
        "The upper-crust and lithospheric mantle clouds partially overlap — this means the resistivity "
        "contrast between crust and mantle is smaller here than at the Iowa stations. "
        "Both are moderately conductive (warm passive margin). "
        "The sub-lithospheric mantle cloud is spread out — less constrained at depth, "
        "as expected for this province."),
    PageBreak(),
]

# ─────────────────────────────────────────────────────────────────────────────
# CHAPTER 8 — DATA FIT VERIFICATION
# ─────────────────────────────────────────────────────────────────────────────
story += [
    Paragraph("Chapter 8 — Data Fit Verification", ch_title),
    HR(),
    Paragraph(
        "Having obtained a posterior, we verify it by taking the posterior mean model, "
        "computing what MT measurements it PREDICTS, and comparing to the ACTUAL observations. "
        "This is called forward modelling of the posterior.",
        body),
    SP(4),
    tip_box(
        "This is like saying: 'Here is what underground looks like according to our result. "
        "If the Earth really looked like that, what would we measure at the surface?' "
        "If the predicted measurement matches the real measurement, we are confident. "
        "If it does not match, something is wrong.",
        bg=BG_YELLOW),
    SP(6),
    fig_box("Figure 4.21 — Data-Fit Verification (all 4 stations, 3 panels each)",
        "4 rows (one per station) × 3 columns. "
        "LEFT column: the posterior PDF heatmap (repeating the main result). "
        "CENTRE column: Apparent resistivity (y) vs period (x). Black circles = real data. "
        "Blue line = prediction from posterior mean. Blue shading = prediction from p5 to p95 models. "
        "RIGHT column: Phase — same layout as centre. "
        "All 8 data panels (4 centre + 4 right) show the real data sitting exactly on or very "
        "close to the predicted blue lines. This confirms the inversion is valid."),
    SP(8),
    Paragraph("Posterior profiles for the 4 selected stations — side by side", sec_title),
    fig_box("Figure 4.22 — Bayesian Posterior Profiles (top-4 stations, 1×4 panel)",
        "4 panels side by side, one per station. Each panel shows the full posterior profile "
        "(depth 0–300 km on y-axis, log10 resistivity on x-axis). "
        "Coloured shading = 90% CI. Bold coloured line = posterior mean. "
        "Shaded background layers = inferred geological units at each site. "
        "This is the 'summary' figure that shows all 4 results together — useful for comparison. "
        "Iowa stations (left two): narrow bands, high resistivity in mantle. "
        "ILQ44 (third): broad band at some depths, conductive near surface. "
        "GAX54 (right): conductive mantle stands out clearly."),
    PageBreak(),
]

# ─────────────────────────────────────────────────────────────────────────────
# CHAPTER 9 — NB COMPARISON
# ─────────────────────────────────────────────────────────────────────────────
story += [
    Paragraph("Chapter 9 — Niblett–Bostick (NB) Comparison", ch_title),
    HR(),
    Paragraph("What is the Niblett–Bostick transform?", sec_title),
    Paragraph(
        "The NB transform is a very simple, direct calculation that converts the apparent resistivity "
        "curve into a depth-resistivity profile WITHOUT any inversion or computer algorithm. "
        "It uses two formulas:",
        body),
    SP(4),
    key_box(
        "<b>Step 1 — Depth estimate:</b><br/>"
        "d_NB(T) = 503.3 × √(ρ_a × T)   [in metres]<br/>"
        "This says: at period T seconds, with apparent resistivity ρ_a, the wave has penetrated "
        "to depth d_NB. Longer period = deeper penetration.<br/><br/>"
        "<b>Step 2 — Bostick correction:</b><br/>"
        "ρ_B = ρ_a × (1 + n) / (1 - n)   where n = slope of log(ρ_a) vs log(T)<br/>"
        "The slope n tells us if resistivity is increasing or decreasing with depth. "
        "If ρ_a is rising with period (n > 0): conductor below → correction lowers ρ_B. "
        "If ρ_a is falling with period (n < 0): resistor below → correction raises ρ_B.",
        bg=BG_BLUE),
    SP(6),
    tip_box(
        "The NB transform is like a quick sketch — you can do it by hand in minutes. "
        "The Bayesian inversion is like a detailed painting — it takes hours of computing "
        "but gives you much richer information. We use the quick sketch to CHECK "
        "that the detailed painting makes sense.",
        bg=BG_YELLOW),
    SP(8),
    Paragraph("What do we expect to see?", subsec_title),
    Paragraph(
        "If the Bayesian result is correct, the NB profile (pink/green dashed line) should "
        "fall within the Bayesian 90% confidence band (blue/coloured shading). "
        "If it falls outside, something may be wrong — either the NB is limited "
        "(which it is at sharp contrasts) or the Bayesian result has an artefact.",
        body),
    SP(6),
    fig_box("Figure 4.23 — NB vs Bayesian for All 23 Stations",
        "Large figure with 23 small panels. Each panel: "
        "Blue shading = Bayesian 90% CI. Blue line = posterior mean. Pink dashed = Bostick NB. "
        "In almost every panel the pink dashed line sits inside the blue shading. "
        "The 4 selected stations have RED borders. "
        "This confirms that across all 23 stations, the Bayesian result is data-consistent."),
    SP(4),
    fig_box("Figure 4.24 — NB vs Bayesian for 4 Selected Stations (Detailed)",
        "4 large panels side by side. PLASMA colourmap for the posterior heatmap (purple to yellow). "
        "White dashed lines = p5 and p95 bounds. Cyan line = Bayesian posterior mean. "
        "Green dashed line = Bostick-corrected NB profile. "
        "For IAL37 and IAJ39 (Iowa): green NB line follows the cyan Bayesian mean closely through "
        "the crust and upper mantle. At very deep levels it diverges because NB cannot handle sharp boundaries well. "
        "For ILQ44: NB captures the near-surface conductor but smears it — it cannot locate the sharp sediment-basement boundary as precisely as the Bayesian result. "
        "For GAX54: NB correctly shows a more conductive mantle compared to Iowa, consistent with the Bayesian result."),
    SP(6),
    key_box(
        "<b>Key conclusion from NB comparison:</b><br/>"
        "NB and Bayesian agree at all 4 stations → our Bayesian results are trustworthy and not artefacts.<br/>"
        "BUT: NB gives a single line with no uncertainty. Bayesian gives a full probability band. "
        "Only the Bayesian result can tell us WHERE we are confident and WHERE we are uncertain at each depth.",
        bg=BG_GREEN),
    PageBreak(),
]

# ─────────────────────────────────────────────────────────────────────────────
# CHAPTER 10 — GEOLOGICAL INTERPRETATION
# ─────────────────────────────────────────────────────────────────────────────
story += [
    Paragraph("Chapter 10 — What the Results Mean for the Earth", ch_title),
    HR(),
    Paragraph(
        "Now we connect the resistivity numbers back to real geology. "
        "This is the interpretation step — the most important part for a geophysicist.",
        body),
    SP(6),
    Paragraph("Iowa Stations (IAL37 + IAJ39) — Ancient Craton", sec_title),
    bul([
        "<b>High resistivity (>1000 Ω·m) throughout the mantle</b> → The lithosphere here is cold, "
        "old (3.5 billion years), dry, and depleted. Depleted means old melting events long ago "
        "removed any easily-melted minerals, leaving behind very resistive olivine.",
        "<b>Modal k=3</b> → The Earth here needs only 3 layers to explain the data. "
        "Simple, stable geology.",
        "<b>Very tight posterior</b> → The MT data are very sensitive to this structure. "
        "High confidence in results.",
        "<b>No prominent shallow conductor</b> → No thick sediment cover. Basement is near the surface.",
        "<b>Interpretation</b>: Classic thick stable lithosphere beneath the Midcontinent Craton. "
        "The Midcontinent Rift runs through this area — the MCR mafic rocks contribute to the "
        "resistivity structure but the overall craton signature dominates.",
    ]),
    SP(6),
    Paragraph("ILQ44_05 — Illinois Basin / New Madrid Seismic Zone", sec_title),
    bul([
        "<b>Strong near-surface conductor (0–5 km, ~1–10 Ω·m)</b> → Paleozoic sediments of the Illinois Basin. "
        "Up to 5 km of limestone, shale, and sandstone saturated with ancient sea water (brine). "
        "Brine is an excellent electrical conductor.",
        "<b>IPD peak at 5–10 km</b> → This is the sediment-basement interface. "
        "The Precambrian crystalline basement begins here.",
        "<b>Modal k=4</b> → One more layer than Iowa — the basin adds complexity.",
        "<b>Moderate posterior uncertainty</b> → The simple structure means the algorithm converges fast "
        "but with slightly less depth resolution in the mantle.",
        "<b>Geological context of New Madrid</b>: The New Madrid Seismic Zone is active because "
        "old Cambrian rift faults (Reelfoot Rift) are being reactivated by the current stress "
        "of the North American plate moving. The elevated heat flow and conductive rift rocks "
        "may be detectable in the deeper part of our results.",
    ]),
    SP(6),
    Paragraph("GAX54_05 — Atlantic Coastal Plain, Georgia", sec_title),
    bul([
        "<b>Near-surface conductor</b> → Coastal Plain sediments (Mesozoic–Cenozoic, ~1–3 km).",
        "<b>PROMINENT INTERFACE PEAK AT 40–50 KM</b> → This is the MOHO — the boundary between "
        "the crust (silicate rock, ~70 km/s P-wave) and the mantle (denser, faster rock). "
        "At 35–50 km, this is consistent with a normal to slightly thinned crust for a passive margin.",
        "<b>Conductive mantle below 50 km</b> → Unlike Iowa (10,000 Ω·m), GAX54's mantle is "
        "10–100 Ω·m. This means the lithosphere here is: "
        "(a) thinner — the cold rigid lid extends only ~80–100 km vs 150–200 km for craton, "
        "(b) warmer — residual heat from Mesozoic Atlantic rifting 200 Ma ago, "
        "(c) possibly fertile — partial melt or fluids in the mantle.",
        "<b>Modal k=4</b> → More complex than simple craton.",
        "<b>Summary</b>: GAX54 is sampling a young (~200 Ma) passive margin where the lithosphere "
        "is thermally modified. It is completely different from the Iowa craton — and our method "
        "clearly captures this difference.",
    ]),
    SP(6),
    tip_box(
        "The single most important result across all 4 stations: "
        "Iowa has THICK COLD RESISTIVE lithosphere (old craton). "
        "Georgia has THIN WARM CONDUCTIVE lithosphere (young passive margin). "
        "This difference in mantle resistivity is the main scientific finding of the thesis. "
        "It matches exactly what geological theory predicts.",
        bg=BG_GREEN, label="The Main Scientific Finding:"),
    PageBreak(),
]

# ─────────────────────────────────────────────────────────────────────────────
# CHAPTER 11 — CONCLUSIONS
# ─────────────────────────────────────────────────────────────────────────────
story += [
    Paragraph("Chapter 11 — Conclusions and Future Work", ch_title),
    HR(),
    Paragraph("What we proved / achieved:", sec_title),
    num_list([
        "<b>The method works at regional scale.</b> RJMCMC runs successfully on USArray data. "
        "All stations converge within the computational budget.",
        "<b>The number of layers is data-driven.</b> k=3 for Iowa (simple craton), k=4 for basin and margin. "
        "The algorithm decides this — we did not impose it.",
        "<b>Hierarchical noise is essential.</b> Without automatic noise adjustment, the algorithm "
        "would over-fit the data and give falsely narrow (overconfident) posteriors.",
        "<b>The 4 stations sample distinct lithospheres.</b> Iowa = cold thick craton. "
        "ILQ44 = basin with sedimentary conductor. GAX54 = warm thin passive margin.",
        "<b>Geological diversity matters in station selection.</b> Pure data quality ranking "
        "would have given 4 craton stations. Adding the diversity criterion is essential.",
        "<b>NB validates the Bayesian results.</b> Agreement between NB and Bayesian at all 4 "
        "stations confirms data-consistent results. But only the Bayesian gives depth-resolved uncertainty.",
    ]),
    SP(8),
    Paragraph("Limitations — what we could not do:", sec_title),
    bul([
        "<b>1D only</b>: We assumed no horizontal variation. Real Earth does vary laterally. "
        "Our profiles are averages.",
        "<b>Depth limit ~200 km</b>: The available periods are not long enough to see reliably "
        "below 200 km. The asthenosphere is poorly constrained.",
        "<b>Only 4 stations in depth</b>: We need all 209 stations to make regional maps.",
        "<b>No directional information</b>: We used the determinant impedance which loses "
        "information about anisotropy and strike direction.",
    ]),
    SP(8),
    Paragraph("Future work:", sec_title),
    bul([
        "Run the full pipeline on all 209 stations → make probability maps of lithospheric resistivity at 50, 100, 150 km depth.",
        "2D transdimensional inversion along profiles of stations.",
        "Joint inversion with seismic data → combine electrical and velocity information.",
        "Compare all 209 stations grouped by province → statistical comparison of craton vs orogen vs passive margin.",
        "Use longer-period data (from global observatories) to see deeper into the asthenosphere.",
    ]),
    PageBreak(),
]

# ─────────────────────────────────────────────────────────────────────────────
# CHAPTER 12 — VIVA PREP
# ─────────────────────────────────────────────────────────────────────────────
story += [
    Paragraph("Chapter 12 — Viva Preparation: Questions and Answers", ch_title),
    HR(),
    Paragraph(
        "These are the most likely questions a professor will ask in a viva or presentation. "
        "Practice saying these answers out loud.",
        body),
    SP(6),

    Paragraph("Q: What is the magnetotelluric method?", subsec_title),
    key_box(
        "MT uses natural electromagnetic waves — generated by lightning and solar wind — "
        "that travel down into the Earth. We measure the electric and magnetic fields at the "
        "surface and compute their ratio (impedance). Because longer-period waves penetrate deeper, "
        "we can recover resistivity as a function of depth from just surface measurements."),
    SP(6),

    Paragraph("Q: What is transdimensional inversion?", subsec_title),
    key_box(
        "Normal Bayesian inversion fixes the number of model parameters (e.g., number of layers) "
        "in advance. Transdimensional inversion treats the number of layers as an unknown too — "
        "the algorithm can add or remove layers during sampling. This means the model complexity "
        "is determined by the data, not by the user. We use the Reversible-Jump MCMC algorithm "
        "to do this.", bg=BG_BLUE),
    SP(6),

    Paragraph("Q: What is nRMS and why should it be close to 1?", subsec_title),
    key_box(
        "nRMS (normalised RMS misfit) compares the data misfit to the assumed data errors. "
        "If nRMS = 1.0: the model fits the data to exactly the level of the assumed noise. "
        "If nRMS >> 1: the model is not fitting well (underfitting). "
        "If nRMS << 1: the model is fitting better than the noise level allows — "
        "the noise was overestimated, or the model is overfitting. "
        "The hierarchical noise parameter in our framework automatically adjusts to keep nRMS near 1."),
    SP(6),

    Paragraph("Q: Why did you choose GAX54 over IAN36 or ILN43?", subsec_title),
    key_box(
        "IAN36 and ILN43 achieve better data-quality scores than GAX54, but both are located "
        "in the Iowa/Illinois midcontinent craton — the same province as IAL37 and IAJ39. "
        "Choosing them would give 4 craton stations and zero representation of the Atlantic passive margin. "
        "GAX54 is the only station in our working set located in the Appalachian–Coastal Plain province. "
        "Geological diversity is a selection criterion alongside data quality — GAX54 was chosen "
        "because it provides the most scientifically valuable new information.", bg=BG_BLUE),
    SP(6),

    Paragraph("Q: Why is ILQ44 ranked last but still selected?", subsec_title),
    key_box(
        "ILQ44's low log-likelihood and KL divergence reflect simple geology — the Illinois Basin "
        "has thick, uniform sediments that produce a smooth, easily-fitted response. "
        "A simple structure gives quick convergence and low information gain relative to the prior. "
        "This is not poor quality — it is simple geology. The nRMS of 0.392 confirms a good fit. "
        "ILQ44 was selected because the Illinois Basin and New Madrid Seismic Zone is a critical "
        "geological target not covered by any other station in the working set."),
    SP(6),

    Paragraph("Q: What does the posterior PDF tell us?", subsec_title),
    key_box(
        "The posterior PDF at each depth is a probability distribution over log10(resistivity). "
        "Where the distribution is narrow: the data tightly constrain the resistivity — high confidence. "
        "Where it is wide: many resistivity values are compatible with the data — low confidence. "
        "This uncertainty information is what distinguishes the Bayesian result from a "
        "deterministic inversion, which gives only a single value with no uncertainty.", bg=BG_BLUE),
    SP(6),

    Paragraph("Q: What is the Bostick correction?", subsec_title),
    key_box(
        "The basic NB transform gives a depth estimate and uses the apparent resistivity at that depth. "
        "But the apparent resistivity is a smeared average over a range of depths. "
        "The Bostick correction adjusts the resistivity estimate using the local slope of the "
        "apparent resistivity curve (n = d log ρ_a / d log T): "
        "ρ_B = ρ_a × (1+n)/(1-n). "
        "When ρ_a is rising (resistive layer below, n > 0), the correction increases ρ_B. "
        "When ρ_a is falling (conductor below, n < 0), it decreases ρ_B. "
        "This makes the NB profile more sensitive to real resistivity contrasts."),
    SP(6),

    Paragraph("Q: What is KL divergence?", subsec_title),
    key_box(
        "KL (Kullback–Leibler) divergence measures how different the posterior is from the prior. "
        "If the posterior equals the prior: KL = 0 — the data taught us nothing new. "
        "If the posterior is very different from the prior: large KL — the data were highly informative. "
        "We average KL over all depth bins. "
        "IAJ39 has the highest KL (73.26) → the MT data there provide the most information about subsurface structure.", bg=BG_BLUE),
    SP(6),

    Paragraph("Q: Why do you run 10 chains?", subsec_title),
    key_box(
        "Running multiple chains reduces the risk of the algorithm getting trapped in one region "
        "of model space (a local mode). Ten chains explore independently from different starting "
        "points. If all chains converge to the same region, we have much stronger evidence that "
        "we have found the true posterior. If they diverge, it indicates convergence problems."),
    SP(6),

    Paragraph("Q: What is the Moho and can you see it?", subsec_title),
    key_box(
        "The Moho is the boundary between the Earth's crust and the mantle. "
        "In our IAL37/IAJ39 results the Moho is not sharply defined by MT alone — "
        "the resistivity in the lower crust and upper mantle are both high for Iowa. "
        "But in GAX54, there is a prominent spike in the interface probability density at 40–50 km, "
        "which we interpret as the Moho — because it is where the crust ends and the more "
        "conductive (warmer) passive margin mantle begins.", bg=BG_BLUE),
    PageBreak(),
]

# ─────────────────────────────────────────────────────────────────────────────
# CHAPTER 13 — COMPLETE FIGURE LIST
# ─────────────────────────────────────────────────────────────────────────────
story += [
    Paragraph("Complete List of All Figures in the Thesis", ch_title),
    HR(),
    Paragraph(
        "This table lists every figure, what file it comes from, and what to say about it.",
        body),
    SP(4),
    metric_table([
        ["Fig.", "File name", "What it shows in simple terms"],
        ["3.1", "MT_dimensionality_map.png", "All stations coloured by 1D/3D character. Dark green = 1D-strong, red = 3D."],
        ["3.2", "MT_1D_vs_Other_map.png", "Simplified: green = stations we kept, red = stations we discarded."],
        ["3.3", "MT_1D_Strong_only_map.png", "Only the 209 1D-strong stations. Our working set."],
        ["3.4", "MT_professional_map.png", "Detailed geological map with faults, dykes, province names."],
        ["3.6", "Selected_Stations_ZDET.png", "Apparent resistivity curves vs period for all selected stations."],
        ["3.7", "MT_Selected_1D_Strong_Colorful.png", "The 23 inverted stations plotted on a lithology map."],
        ["4.1", "SYN_3L_05_convergence.jpg", "Synthetic test: nRMS and log-likelihood convergence. Proves the algorithm works."],
        ["4.2", "SYN_3L_05_posterior.jpg", "Synthetic test posterior on linear depth. Recovers the 3 true layers."],
        ["4.3", "SYN_3L_05_logposterior.jpg", "Same as 4.2 on log depth axis. Shows shallow structure better."],
        ["4.4", "station_quality_comparison.png", "6 bar charts for all 23 stations. Red = selected 4. Justifies station choice."],
        ["4.5", "nb_comparison_all_stations.png", "NB vs Bayesian for all 23 stations. Pink dashed inside blue = consistent."],
        ["4.6", "data_fit_all_stations.png", "Data fit check for all 23 stations. Blue line = prediction, dots = data."],
        ["4.7", "station_selection_map.png", "Map showing 23 grey circles + 4 coloured stars (selected). Province labels."],
        ["4.8", "data_fit_top5_detail.png", "Detailed apparent resistivity + phase fit for 4 selected stations."],
        ["4.9", "IAL37_05_convergence.jpg", "IAL37: convergence diagnostics. nRMS and log-likelihood traces."],
        ["4.10", "IAL37_05_posterior.jpg", "IAL37: posterior heatmap (linear). Narrow band = well constrained craton."],
        ["4.11", "IAL37_05_logposterior.jpg", "IAL37: same on log depth. Shows shallow structure."],
        ["4.12", "IAJ39_05_convergence.jpg", "IAJ39: convergence. Highest KL divergence of all stations."],
        ["4.13", "IAJ39_05_posterior.jpg", "IAJ39: posterior. Tightest posterior of all 4 (uncertainty=0.314)."],
        ["4.14", "IAJ39_05_logposterior.jpg", "IAJ39: log depth view. Very well constrained near surface."],
        ["4.15", "ILQ44_05_convergence.jpg", "ILQ44: convergence. nRMS=0.39 (noise inflated by algorithm)."],
        ["4.16", "ILQ44_05_posterior.jpg", "ILQ44: posterior. Clear near-surface conductor = Illinois Basin sediments."],
        ["4.17", "ILQ44_05_logposterior.jpg", "ILQ44: log depth. Shows sediment-basement interface at ~5 km."],
        ["4.18", "GAX54_05_convergence.jpg", "GAX54: convergence. Noise slightly inflated — healthy."],
        ["4.19", "GAX54_05_posterior.jpg", "GAX54: posterior. Key feature: IPD peak at 40-50 km (Moho). Conductive mantle."],
        ["4.20", "GAX54_05_logposterior.jpg", "GAX54: log depth. Coastal Plain near-surface sediment well resolved."],
        ["4.21", "IAL37_05_crossplot.jpg + others", "Cross-plots for all 4 stations. Well-separated clusters = independent depths."],
        ["4.22 (datafit)", "datafit_verification_top5.png", "4-station forward model verification. Posterior mean predicts data well."],
        ["4.22 (profiles)", "station_selection_profiles.png", "4 posterior profiles side-by-side. Coloured by station. For comparison."],
        ["4.23", "nb_comparison_all_stations.png", "NB vs Bayesian all stations. (Same as 4.5 — cross-reference in text.)"],
        ["4.24", "nb_comparison_top5_detail.png", "Plasma colourmap. 4 panels. Cyan=Bayesian mean. Green=NB Bostick. Detailed."],
    ]),
    PageBreak(),
]

# ─────────────────────────────────────────────────────────────────────────────
# CHAPTER 14 — MATHS GLOSSARY
# ─────────────────────────────────────────────────────────────────────────────
story += [
    Paragraph("Quick Maths/Symbol Reference", ch_title),
    HR(),
    Paragraph("You do not need to derive these — just know what they mean.", body),
    SP(4),
    metric_table([
        ["Symbol", "Name", "Simple meaning"],
        ["ρ (rho)", "Resistivity", "How much a rock resists electricity. Units: Ohm-metres (Ω·m)."],
        ["ρ_a", "Apparent resistivity", "The resistivity the Earth 'looks like' at a given period. Changes with depth."],
        ["φ", "Phase", "Time delay between E and H. >45° means resistivity increases below. <45° means conductor below."],
        ["Z", "Impedance", "Ratio of electric to magnetic field. The raw output of MT measurement."],
        ["T (or ω)", "Period (or angular frequency)", "How slow/fast the EM wave oscillates. Longer T = deeper sensing."],
        ["δ", "Skin depth", "How deep a wave of period T penetrates. δ ∝ √(ρ·T)."],
        ["β", "Phase tensor skew", "Measures how 3D the Earth is. |β| < 0.10 = 1D-compatible."],
        ["k", "Number of layers", "How many distinct resistivity layers the algorithm finds."],
        ["p5, p95", "5th and 95th percentiles", "The bounds of the 90% confidence interval of the posterior."],
        ["nRMS", "Normalised RMS misfit", "How well the model fits the data. Target: ~1.0."],
        ["KLd", "KL divergence", "How different posterior is from prior. Higher = data more informative."],
        ["μ₀", "Magnetic permeability of free space", "A physical constant: 4π × 10⁻⁷ H/m."],
        ["RJMCMC", "Reversible-Jump MCMC", "The algorithm that explores models of variable dimension."],
        ["NB", "Niblett–Bostick", "A simple deterministic conversion of ρ_a to depth. Used as a check."],
        ["LAB", "Lithosphere–Asthenosphere Boundary", "Base of the rigid tectonic plate. Typically 100–200 km depth."],
        ["Moho", "Mohorovičić discontinuity", "Boundary between crust and mantle. Typically 30–50 km depth."],
    ]),
    SP(8),
    Paragraph("Units quick reference:", body),
    bul([
        "Resistivity: Ω·m (Ohm-metres). log₁₀(1000 Ω·m) = 3. log₁₀(10 Ω·m) = 1.",
        "Period: seconds (s). 1 second to 10,000 seconds covers our range.",
        "Depth: kilometres (km) for most figures.",
        "Impedance Z: [mV/km]/[nT] in EMTF files, converted to SI [V/m]/[T] for inversion.",
    ]),
    SP(8),
    HR(),
    Paragraph(
        "End of notes. Good luck with your presentation and viva!",
        ParagraphStyle("end", fontSize=13, alignment=TA_CENTER,
                       textColor=DARK_BLUE, fontName="Helvetica-Bold", spaceBefore=12)),
]

# ── Build ─────────────────────────────────────────────────────────────────────
doc.build(story)
print(f"PDF written → {OUT}")
