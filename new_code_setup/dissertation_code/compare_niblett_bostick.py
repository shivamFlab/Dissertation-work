# ============================================================
# UPDATED VERSION
# - 3 panels per row
# - Bigger subplot sizes
# - Larger axis labels/ticks
# - Larger legends
# - Better spacing for thesis-quality figures
# ============================================================

import os
import h5py
import numpy as np
import matplotlib
matplotlib.use('Agg')

import matplotlib.pyplot as plt
import warnings

warnings.filterwarnings('ignore')

from station_config import SELECTED_STATIONS

# ── constants & paths ────────────────────────────────────────

MU0 = 4 * np.pi * 1e-7

BASE = "/Users/shivamkanchole/Desktop/Dissertation_work/new_code_setup/dissertation_code"

OBS = os.path.join(BASE, "data", "observed_data")
RES = os.path.join(BASE, "output", "results")
OUT = os.path.join(BASE, "output")

TOP4 = SELECTED_STATIONS

STATIONS = sorted([
    d for d in os.listdir(RES)
    if os.path.isdir(os.path.join(RES, d))
    and not d.startswith('SYN')
])

DEPTH_MAX = 350
RHO_MIN = -0.5
RHO_MAX = 3.2

# ============================================================
# GRID SETTINGS  →  ONLY 3 PANELS PER ROW
# ============================================================

NCOLS = 3
NROWS = int(np.ceil(len(STATIONS) / NCOLS))

# ── helpers ──────────────────────────────────────────────────

def niblett_bostick(dat_path):

    data = np.loadtxt(dat_path)

    T = data[:, 0]
    Z_re = data[:, 1]
    Z_im = data[:, 2]

    Z_abs2 = Z_re**2 + Z_im**2

    omega = 2 * np.pi / T

    rho_a = Z_abs2 / (MU0 * omega)

    phi = np.degrees(np.arctan2(Z_im, Z_re))

    d_NB = np.sqrt(rho_a * T / (np.pi * MU0)) / 1000

    order_T = np.argsort(T)

    T_s = T[order_T]
    rho_s = rho_a[order_T]

    log_rho = np.log10(rho_s)
    log_T = np.log10(T_s)

    n = np.gradient(log_rho, log_T)

    n = np.clip(n, -0.95, 0.95)

    rho_bostick = rho_s * (1.0 + n) / (1.0 - n)

    rho_bostick = np.maximum(rho_bostick, 1e-4)

    inv_order = np.argsort(order_T)

    rho_bostick_full = rho_bostick[inv_order]

    order = np.argsort(d_NB)

    return dict(
        T=T[order],
        rho_a=rho_a[order],
        phi=phi[order],
        d_NB=d_NB[order],
        log_rho_a=np.log10(rho_a[order]),
        log_rho_bostick=np.log10(rho_bostick_full[order]),
    )

def load_bayesian(sta):

    path = os.path.join(
        RES,
        sta,
        "MT_TD_Chain_Stat_info.mat"
    )

    with h5py.File(path, 'r') as f:

        S = f['S']

        PDF = S['posteriorPDF'][:].T

        zPlot = S['zPlot'][:].flatten() / 1000

        rhoPlot = S['rhoPlot'][:].flatten()

        p5 = S['p5'][:].flatten()

        p95 = S['p95'][:].flatten()

        pmean = S['pmean'][:].flatten()

    return dict(
        PDF=PDF,
        z=zPlot,
        rho=rhoPlot,
        p5=p5,
        p95=p95,
        pmean=pmean
    )

# ============================================================
# PRECOMPUTE NB
# ============================================================

nb_data = {}

for sta in STATIONS:

    dat_path = os.path.join(OBS, f"{sta}.dat")

    try:

        nb_data[sta] = niblett_bostick(dat_path)

        nb = nb_data[sta]

        print(
            f"{sta:12s}  "
            f"depth: {nb['d_NB'].min():.1f}-{nb['d_NB'].max():.1f} km"
        )

    except Exception as e:

        print(f"ERROR {sta}: {e}")

# ============================================================
# FIGURE A
# APPARENT RESISTIVITY SOUNDING CURVES
# ============================================================

figA, axsA = plt.subplots(
    NROWS,
    NCOLS,
    figsize=(22, 24),
    gridspec_kw=dict(
        hspace=0.85,
        wspace=0.55
    )
)

axsA = axsA.flatten()

for idx, sta in enumerate(STATIONS):

    ax = axsA[idx]

    is_top5 = sta in TOP4

    nb = nb_data.get(sta)

    if nb is None:
        ax.set_visible(False)
        continue

    ax2 = ax.twinx()

    ax.semilogx(
        nb['T'],
        np.log10(nb['rho_a']),
        color='steelblue',
        lw=1.8,
        marker='o',
        ms=3.5,
        label='log₁₀ρa'
    )

    ax2.semilogx(
        nb['T'],
        nb['phi'],
        color='darkorange',
        lw=1.5,
        linestyle='--',
        marker='s',
        ms=3,
        label='Phase'
    )

    ax2.axhline(
        45,
        color='grey',
        lw=0.8,
        linestyle=':'
    )

    ax2.set_ylim(0, 90)

    ax2.tick_params(
        axis='y',
        labelsize=9,
        colors='darkorange'
    )

    ax.set_xlabel(
        'Period (s)',
        fontsize=10
    )

    ax.set_ylabel(
        'log₁₀ρa',
        fontsize=10,
        color='steelblue'
    )

    ax.tick_params(labelsize=9)

    title_col = '#CC0000' if is_top5 else '#222222'

    ax.set_title(
        sta.replace('_05', ''),
        fontsize=12,
        fontweight='bold' if is_top5 else 'normal',
        color=title_col,
        pad=6
    )

    if is_top5:

        for sp in ax.spines.values():

            sp.set_edgecolor('#CC0000')

            sp.set_linewidth(1.8)

for idx in range(len(STATIONS), len(axsA)):

    axsA[idx].set_visible(False)

figA.suptitle(
    'MT Sounding Curves — Apparent Resistivity & Phase\n'
    'Blue = log₁₀ρa  |  Orange dashed = Phase  |  Red border = Top-4',
    fontsize=18,
    fontweight='bold',
    y=0.995
)

outA = os.path.join(
    OUT,
    "nb_apparent_resistivity.png"
)

figA.savefig(
    outA,
    dpi=180,
    bbox_inches='tight'
)

plt.close(figA)

print(f"Saved → {outA}")

# ============================================================
# FIGURE B
# BAYESIAN VS NB  (2-column layout for larger panels)
# ============================================================

NCOLS_B = 2
NROWS_B = int(np.ceil(len(STATIONS) / NCOLS_B))

figB, axsB = plt.subplots(
    NROWS_B,
    NCOLS_B,
    figsize=(16, max(NROWS_B * 8, 16)),
    gridspec_kw=dict(
        hspace=0.55,
        wspace=0.45
    )
)

axsB = axsB.flatten()

for idx, sta in enumerate(STATIONS):

    ax = axsB[idx]

    is_top5 = sta in TOP4

    nb = nb_data.get(sta)

    try:

        bay = load_bayesian(sta)

        ax.fill_betweenx(
            bay['z'],
            bay['p5'],
            bay['p95'],
            color='steelblue',
            alpha=0.22,
            label='Bayes 90% CI'
        )

        ax.plot(
            bay['pmean'],
            bay['z'],
            color='steelblue',
            lw=1.6,
            label='Bayes mean'
        )

        if nb is not None:

            ax.plot(
                nb['log_rho_bostick'],
                nb['d_NB'],
                color='#E84393',
                lw=1.6,
                linestyle='--',
                label='NB Bostick-corrected'
            )

    except Exception as e:

        ax.text(
            0.5,
            0.5,
            str(e),
            transform=ax.transAxes,
            ha='center',
            va='center',
            fontsize=8,
            color='red'
        )

    try:

        x_vals = np.concatenate([
            bay['pmean'],
            bay['p5'],
            bay['p95'],
            nb['log_rho_bostick']
            if nb is not None else [],
        ])

        x_vals = x_vals[np.isfinite(x_vals)]

        xlo = max(
            RHO_MIN,
            np.percentile(x_vals, 2) - 0.4
        )

        xhi = min(
            RHO_MAX,
            np.percentile(x_vals, 98) + 0.4
        )

        if xhi - xlo < 1.0:

            mid = (xlo + xhi) / 2

            xlo = mid - 0.5

            xhi = mid + 0.5

    except Exception:

        xlo, xhi = RHO_MIN, RHO_MAX

    ax.set_xlim(xlo, xhi)

    ax.set_ylim(0, DEPTH_MAX)

    ax.invert_yaxis()

    ax.tick_params(labelsize=13)

    ax.set_xlabel(
        'log₁₀ρ (Ω·m)',
        fontsize=14
    )

    ax.set_ylabel(
        'Depth (km)',
        fontsize=14
    )

    title_col = '#CC0000' if is_top5 else '#222222'

    ax.set_title(
        sta.replace('_05', ''),
        fontsize=16,
        fontweight='bold' if is_top5 else 'normal',
        color=title_col,
        pad=8
    )

    if is_top5:

        for sp in ax.spines.values():

            sp.set_edgecolor('#CC0000')

            sp.set_linewidth(2.0)

handles, labels = axsB[0].get_legend_handles_labels()

figB.legend(
    handles,
    labels,
    loc='lower center',
    fontsize=14,
    framealpha=0.95,
    ncol=3,
    bbox_to_anchor=(0.5, 0.01)
)

for idx in range(len(STATIONS), len(axsB)):

    axsB[idx].set_visible(False)

figB.tight_layout(pad=0.5)

outB = os.path.join(
    OUT,
    "nb_comparison_all_stations.png"
)

figB.savefig(
    outB,
    dpi=200,
    bbox_inches='tight'
)

plt.close(figB)

print(f"Saved → {outB}")

# ============================================================
# FIGURE B2 — 23 INDIVIDUAL NB COMPARISON PNGs (one per station)
# ============================================================

NB_PER_STA_DIR = os.path.join(OUT, "nb_per_station")
os.makedirs(NB_PER_STA_DIR, exist_ok=True)

for sta in STATIONS:

    is_top5 = sta in TOP4
    nb      = nb_data.get(sta)

    fig_s, ax = plt.subplots(1, 1, figsize=(5, 5))

    try:
        bay = load_bayesian(sta)

        ax.fill_betweenx(bay['z'], bay['p5'], bay['p95'],
                         color='steelblue', alpha=0.22, label='Bayes 90% CI')

        ax.plot(bay['pmean'], bay['z'], color='steelblue',
                lw=2.0, label='Bayes mean')

        if nb is not None:
            ax.plot(nb['log_rho_bostick'], nb['d_NB'],
                    color='#E84393', lw=2.0, linestyle='--',
                    label='NB Bostick-corrected')

    except Exception as e:
        ax.text(0.5, 0.5, str(e), transform=ax.transAxes,
                ha='center', va='center', fontsize=8, color='red')

    try:
        x_vals = np.concatenate([bay['pmean'], bay['p5'], bay['p95'],
                                  nb['log_rho_bostick'] if nb is not None else []])
        x_vals = x_vals[np.isfinite(x_vals)]
        xlo = max(RHO_MIN, np.percentile(x_vals, 2) - 0.4)
        xhi = min(RHO_MAX, np.percentile(x_vals, 98) + 0.4)
        if xhi - xlo < 1.0:
            mid = (xlo + xhi) / 2
            xlo, xhi = mid - 0.5, mid + 0.5
    except Exception:
        xlo, xhi = RHO_MIN, RHO_MAX

    ax.set_xlim(xlo, xhi)
    ax.set_ylim(0, DEPTH_MAX)
    ax.invert_yaxis()
    ax.tick_params(labelsize=13)
    ax.set_xlabel('log₁₀ρ (Ω·m)', fontsize=14)
    ax.set_ylabel('Depth (km)', fontsize=14)
    ax.legend(fontsize=11, loc='lower right')

    title_col = '#CC0000' if is_top5 else '#222222'
    ax.set_title(sta.replace('_05', ''), fontsize=13,
                 fontweight='bold' if is_top5 else 'normal',
                 color=title_col)

    if is_top5:
        for sp in ax.spines.values():
            sp.set_edgecolor('#CC0000')
            sp.set_linewidth(2.0)

    fig_s.tight_layout()
    out_s = os.path.join(NB_PER_STA_DIR, f"{sta.replace('_05', '')}.png")
    fig_s.savefig(out_s, dpi=180, bbox_inches='tight')
    plt.close(fig_s)

print(f"Saved 23 individual NB PNGs → {NB_PER_STA_DIR}")

# ============================================================
# FIGURE C
# TOP-4 DETAIL
# ============================================================

rank_labels = ['1st', '2nd', '3rd', '4th']

figC, axsC = plt.subplots(
    2,
    2,
    figsize=(20, 16),
    gridspec_kw=dict(
        hspace=0.30,
        wspace=0.25
    )
)

axsC = axsC.flatten()

for col, (sta, rank) in enumerate(zip(TOP4, rank_labels)):

    ax = axsC[col]

    bay = load_bayesian(sta)

    nb = nb_data[sta]

    PDF = bay['PDF'].copy().astype(float)

    PDF[PDF <= 0] = np.nan

    logPDF = np.log10(PDF)

    logPDF[logPDF < -2] = np.nan

    pcm = ax.pcolormesh(
        bay['rho'],
        bay['z'],
        logPDF,
        cmap='plasma',
        vmin=-2,
        vmax=0.5,
        shading='auto'
    )

    ax.step(
        bay['p5'],
        bay['z'],
        where='mid',
        color='white',
        lw=1.2,
        linestyle='--',
        alpha=0.85
    )

    ax.step(
        bay['p95'],
        bay['z'],
        where='mid',
        color='white',
        lw=1.2,
        linestyle='--',
        alpha=0.85
    )

    ax.step(
        bay['pmean'],
        bay['z'],
        where='mid',
        color='#00E5FF',
        lw=2.2
    )

    ax.plot(
        nb['log_rho_bostick'],
        nb['d_NB'],
        color='#76FF03',
        lw=2.2,
        linestyle='--',
        marker='s',
        ms=3,
        zorder=5
    )

    ax.set_xlim(RHO_MIN, RHO_MAX)

    ax.set_ylim(0, DEPTH_MAX)

    ax.invert_yaxis()

    ax.set_xlabel(
        'log$_{10}$ρ (Ω·m)',
        fontsize=14
    )

    ax.set_ylabel(
        'Depth (km)',
        fontsize=14
    )

    ax.tick_params(labelsize=12)

    ax.set_title(
        f'({rank})  {sta.replace("_05","")}',
        fontsize=16,
        fontweight='bold',
        color='#CC0000',
        pad=10
    )

    cb = plt.colorbar(
        pcm,
        ax=ax,
        shrink=0.70,
        pad=0.02
    )

    cb.set_label(
        'log$_{10}$(PDF)',
        fontsize=11
    )

    cb.ax.tick_params(labelsize=10)

handles_leg = [

    plt.Line2D(
        [0], [0],
        color='white',
        lw=1.2,
        ls='--',
        label='Bayesian 90% CI'
    ),

    plt.Line2D(
        [0], [0],
        color='#00E5FF',
        lw=2.0,
        label='Bayesian posterior mean'
    ),

    plt.Line2D(
        [0], [0],
        color='#76FF03',
        lw=2.0,
        ls='--',
        marker='s',
        ms=4,
        label='NB Bostick-corrected'
    ),
]

figC.legend(
    handles=handles_leg,
    loc='lower center',
    ncol=3,
    fontsize=12,
    framealpha=0.9,
    bbox_to_anchor=(0.5, -0.03)
)

figC.suptitle(
    'Top-4 Selected Stations: Bayesian Posterior vs '
    'Niblett-Bostick Transform',
    fontsize=18,
    fontweight='bold',
    y=1.02
)

outC = os.path.join(
    OUT,
    "nb_comparison_top5_detail.png"
)

figC.savefig(
    outC,
    dpi=220,
    bbox_inches='tight'
)

plt.close(figC)

print(f"Saved → {outC}")

print("\nAll done.")