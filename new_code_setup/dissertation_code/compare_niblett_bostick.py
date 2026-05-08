"""
Compare Bayesian 1D MT inversion (this thesis) against the Niblett-Bostick (NB)
deterministic transform for all 23 stations.

The NB transform is computed directly from each station's observed impedance data:
  - Apparent resistivity: rho_a = |Z|^2 / (mu0 * omega)
  - Phase:                phi   = atan2(Im(Z), Re(Z))   [degrees]
  - NB depth:             d_NB  = sqrt(rho_a * T / (pi * mu0))  [metres]
  - NB resistivity:       rho_NB(d) = rho_a(T)          [Ohm.m]

Outputs:
  output/nb_comparison_all_stations.png  -- 5x5 grid, all 23 stations, top-5 highlighted
  output/nb_comparison_top5_detail.png   -- 1x5 detail panel, full PDF + NB line
  output/nb_apparent_resistivity.png     -- sounding curves (rho_a and phi) for all stations
"""

import os, h5py, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

# ── constants & paths ──────────────────────────────────────────────────────────
MU0   = 4 * np.pi * 1e-7          # H/m
BASE  = "/Users/shivamkanchole/Desktop/Dissertation_work/new_code_setup/dissertation_code"
OBS   = os.path.join(BASE, "data", "observed_data")
RES   = os.path.join(BASE, "output", "results")
OUT   = os.path.join(BASE, "output")

TOP5      = ['IAL37_05', 'IAJ39_05', 'CON27_05', 'OKU32_05', 'GAX54_05']
STATIONS  = sorted([d for d in os.listdir(RES) if os.path.isdir(os.path.join(RES, d))])
DEPTH_MAX = 350        # km
RHO_MIN, RHO_MAX = -0.5, 3.2

# ── helpers ────────────────────────────────────────────────────────────────────
def niblett_bostick(dat_path):
    """
    Compute basic and Bostick (1977) phase-corrected NB transform.

    Basic NB   : rho_NB = rho_a,  d_NB = sqrt(rho_a*T / (pi*mu0))
    Bostick NB : rho_B  = rho_a * (1+n)/(1-n),  same depth
                 where n = d(log10 rho_a)/d(log10 T)  [log-log slope]
                 n > 0  → phase > 45°, resistor below → correction raises rho
                 n < 0  → phase < 45°, conductor below → correction lowers rho
    Reference  : Bostick (1977), Weidelt (1972)

    .dat columns: Period(s)  Re(Z)  Im(Z)  Error   [Z in V/(m.T) SI units]
    """
    data = np.loadtxt(dat_path)
    T      = data[:, 0]                          # period  [s]
    Z_re   = data[:, 1]
    Z_im   = data[:, 2]

    Z_abs2 = Z_re**2 + Z_im**2
    omega  = 2 * np.pi / T
    rho_a  = Z_abs2 / (MU0 * omega)             # apparent resistivity [Ohm.m]
    phi    = np.degrees(np.arctan2(Z_im, Z_re)) # phase [degrees]

    # NB depth (same for both basic and Bostick)
    d_NB   = np.sqrt(rho_a * T / (np.pi * MU0)) / 1000  # [km]

    # Sort by period (ascending) before computing derivative
    order_T = np.argsort(T)
    T_s     = T[order_T];  rho_s = rho_a[order_T]

    # Log-log slope  n = d(log10 rho_a)/d(log10 T)  via central differences
    log_rho = np.log10(rho_s)
    log_T   = np.log10(T_s)
    n       = np.gradient(log_rho, log_T)
    n       = np.clip(n, -0.95, 0.95)           # keep (1±n) well-defined

    # Bostick (1977) corrected resistivity
    rho_bostick = rho_s * (1.0 + n) / (1.0 - n)
    rho_bostick = np.maximum(rho_bostick, 1e-4) # guard against non-positive values

    # Map Bostick values back to original (d_NB) order and sort by depth
    inv_order = np.argsort(order_T)
    rho_bostick_full = rho_bostick[inv_order]

    order  = np.argsort(d_NB)
    return dict(
        T=T[order], rho_a=rho_a[order], phi=phi[order],
        d_NB=d_NB[order], log_rho_a=np.log10(rho_a[order]),
        log_rho_bostick=np.log10(rho_bostick_full[order]),
    )

def load_bayesian(sta):
    path = os.path.join(RES, sta, "MT_TD_Chain_Stat_info.mat")
    with h5py.File(path, 'r') as f:
        S = f['S']
        PDF     = S['posteriorPDF'][:].T           # (nZbins, nRhobins)
        zPlot   = S['zPlot'][:].flatten() / 1000   # m → km
        rhoPlot = S['rhoPlot'][:].flatten()         # log10(Ohm.m)
        p5      = S['p5'][:].flatten()
        p95     = S['p95'][:].flatten()
        pmean   = S['pmean'][:].flatten()
    return dict(PDF=PDF, z=zPlot, rho=rhoPlot, p5=p5, p95=p95, pmean=pmean)

# ── pre-compute NB curves ──────────────────────────────────────────────────────
nb_data = {}
for sta in STATIONS:
    dat_path = os.path.join(OBS, f"{sta}.dat")
    try:
        nb_data[sta] = niblett_bostick(dat_path)
        nb = nb_data[sta]
        print(f"  {sta:12s}  depth range: {nb['d_NB'].min():.1f}–{nb['d_NB'].max():.1f} km  "
              f"rho_a range: {nb['rho_a'].min():.2f}–{nb['rho_a'].max():.2f} Ohm.m")
    except Exception as e:
        print(f"  ERROR {sta}: {e}")

# ── Figure A: Apparent resistivity sounding curves (all 23 stations) ───────────
NCOLS, NROWS = 5, 5
figA, axsA = plt.subplots(NROWS, NCOLS, figsize=(18, 16),
                           gridspec_kw=dict(hspace=0.60, wspace=0.45))

for idx, sta in enumerate(STATIONS):
    ax = axsA.flat[idx]
    is_top5 = sta in TOP5
    nb = nb_data.get(sta)
    if nb is None:
        ax.set_visible(False); continue

    ax2 = ax.twinx()
    ax.semilogx(nb['T'], np.log10(nb['rho_a']),
                color='steelblue', lw=1.4, marker='o', ms=2.5, label='log₁₀ρa')
    ax2.semilogx(nb['T'], nb['phi'],
                 color='darkorange', lw=1.2, linestyle='--', marker='s', ms=2,
                 label='Phase')
    ax2.axhline(45, color='grey', lw=0.7, linestyle=':')
    ax2.set_ylim(0, 90)
    ax2.tick_params(axis='y', labelsize=5, colors='darkorange')
    ax.set_xlabel('Period (s)', fontsize=6)
    ax.set_ylabel('log₁₀ρa', fontsize=6, color='steelblue')
    ax.tick_params(labelsize=5)

    title_col = '#CC0000' if is_top5 else '#222222'
    ax.set_title(sta.replace('_05', ''), fontsize=7.5,
                 fontweight='bold' if is_top5 else 'normal', color=title_col, pad=2)
    if is_top5:
        for sp in ax.spines.values():
            sp.set_edgecolor('#CC0000'); sp.set_linewidth(1.8)

for idx in range(len(STATIONS), NROWS * NCOLS):
    axsA.flat[idx].set_visible(False)

figA.suptitle('MT Sounding Curves — Apparent Resistivity & Phase (all 23 stations)\n'
              'Blue = log₁₀ρa  |  Orange dashed = Phase  |  Red border = Top-5',
              fontsize=11, fontweight='bold', y=0.995)
outA = os.path.join(OUT, "nb_apparent_resistivity.png")
figA.savefig(outA, dpi=170, bbox_inches='tight')
plt.close(figA)
print(f"\nSaved sounding curves → {outA}")

# ── Figure B: Bayesian vs Niblett-Bostick (all 23 stations) ───────────────────
figB, axsB = plt.subplots(NROWS, NCOLS, figsize=(18, 22),
                           gridspec_kw=dict(hspace=0.55, wspace=0.40))

for idx, sta in enumerate(STATIONS):
    ax = axsB.flat[idx]
    is_top5 = sta in TOP5
    nb = nb_data.get(sta)

    try:
        bay = load_bayesian(sta)
        # Bayesian uncertainty band
        ax.fill_betweenx(bay['z'], bay['p5'], bay['p95'],
                         color='steelblue', alpha=0.22, label='Bayes 90% CI')
        ax.plot(bay['pmean'], bay['z'],
                color='steelblue', lw=1.4, label='Bayes mean')
        # Basic Niblett-Bostick and Bostick (1977) phase-corrected version
        if nb is not None:
            ax.plot(nb['log_rho_a'], nb['d_NB'],
                    color='darkorange', lw=1.4, linestyle='-',
                    marker='o', ms=2, label='NB basic')
            ax.plot(nb['log_rho_bostick'], nb['d_NB'],
                    color='purple', lw=1.4, linestyle='--',
                    label='NB Bostick-corrected')
    except Exception as e:
        ax.text(0.5, 0.5, str(e), transform=ax.transAxes,
                ha='center', va='center', fontsize=5, color='red')

    # Dynamic x-limits: centre each panel on its actual data range
    try:
        x_vals = np.concatenate([
            bay['pmean'], bay['p5'], bay['p95'],
            nb['log_rho_a']        if nb is not None else [],
            nb['log_rho_bostick']  if nb is not None else [],
        ])
        x_vals = x_vals[np.isfinite(x_vals)]
        xlo = max(RHO_MIN, np.percentile(x_vals,  2) - 0.4)
        xhi = min(RHO_MAX, np.percentile(x_vals, 98) + 0.4)
        if xhi - xlo < 1.0:           # keep at least 1 log-unit visible
            mid = (xlo + xhi) / 2
            xlo, xhi = mid - 0.5, mid + 0.5
    except Exception:
        xlo, xhi = RHO_MIN, RHO_MAX
    ax.set_xlim(xlo, xhi)
    ax.set_ylim(0, DEPTH_MAX)
    ax.invert_yaxis()
    ax.tick_params(labelsize=6)
    ax.set_xlabel('log₁₀ρ (Ω·m)', fontsize=6.5)
    ax.set_ylabel('Depth (km)', fontsize=6.5)
    title_col = '#CC0000' if is_top5 else '#222222'
    ax.set_title(sta.replace('_05', ''), fontsize=8,
                 fontweight='bold' if is_top5 else 'normal', color=title_col, pad=3)
    if is_top5:
        for sp in ax.spines.values():
            sp.set_edgecolor('#CC0000'); sp.set_linewidth(2.0)

handles, labels = axsB.flat[0].get_legend_handles_labels()
figB.legend(handles, labels, loc='lower right', fontsize=9,
            framealpha=0.9, ncol=4, bbox_to_anchor=(0.99, 0.01))
for idx in range(len(STATIONS), NROWS * NCOLS):
    axsB.flat[idx].set_visible(False)

figB.suptitle(
    'Bayesian Inversion vs Niblett-Bostick Deterministic Transform\n'
    'All 23 stations  |  Orange = NB basic  |  Purple dashed = NB Bostick-corrected  '
    '|  Red border = Top-5',
    fontsize=12, fontweight='bold', y=0.995)
outB = os.path.join(OUT, "nb_comparison_all_stations.png")
figB.savefig(outB, dpi=180, bbox_inches='tight')
plt.close(figB)
print(f"Saved all-stations comparison → {outB}")

# ── Figure C: Top-5 detail (full posterior PDF + NB) ──────────────────────────
rank_labels = ['1st', '2nd', '3rd', '4th', '5th']
figC, axsC = plt.subplots(1, 5, figsize=(20, 10),
                           gridspec_kw=dict(wspace=0.35))

for col, (sta, rank) in enumerate(zip(TOP5, rank_labels)):
    ax = axsC[col]
    bay = load_bayesian(sta)
    nb  = nb_data[sta]

    # Full 2D posterior PDF
    PDF = bay['PDF'].copy().astype(float)
    PDF[PDF <= 0] = np.nan
    logPDF = np.log10(PDF)
    logPDF[logPDF < -2] = np.nan

    pcm = ax.pcolormesh(bay['rho'], bay['z'], logPDF,
                        cmap='inferno', vmin=-2, vmax=0.5, shading='auto')

    # Bayesian bounds
    ax.step(bay['p5'],   bay['z'], where='mid', color='white', lw=1.2,
            linestyle='--', alpha=0.85)
    ax.step(bay['p95'],  bay['z'], where='mid', color='white', lw=1.2,
            linestyle='--', alpha=0.85, label='Bayes 90% CI')
    ax.step(bay['pmean'], bay['z'], where='mid', color='cyan', lw=1.5,
            label='Bayes mean')

    # Basic NB and Bostick (1977) phase-corrected NB
    ax.plot(nb['log_rho_a'], nb['d_NB'],
            color='gold', lw=2.0, linestyle='-',
            marker='o', ms=3, label='NB basic', zorder=5)
    ax.plot(nb['log_rho_bostick'], nb['d_NB'],
            color='violet', lw=2.0, linestyle='--',
            marker='s', ms=2.5, label='NB Bostick-corrected', zorder=5)

    ax.set_xlim(RHO_MIN, RHO_MAX)
    ax.set_ylim(0, DEPTH_MAX)
    ax.invert_yaxis()
    ax.set_xlabel('log₁₀ρ (Ω·m)', fontsize=11)
    if col == 0:
        ax.set_ylabel('Depth (km)', fontsize=11)
    ax.set_title(f'({rank})  {sta.replace("_05","")}',
                 fontsize=12, fontweight='bold', color='#CC0000')
    ax.tick_params(labelsize=9)

    cb = plt.colorbar(pcm, ax=ax, shrink=0.70, pad=0.02)
    cb.set_label('log₁₀(PDF)', fontsize=8)
    cb.ax.tick_params(labelsize=7)

handles_leg = [
    plt.Line2D([0],[0], color='white',  lw=1.2, ls='--',
               label='Bayesian 90% CI (p5/p95)'),
    plt.Line2D([0],[0], color='cyan',   lw=1.5,
               label='Bayesian posterior mean'),
    plt.Line2D([0],[0], color='gold',   lw=2.0, marker='o', ms=5,
               label='NB basic  [ρ_NB = ρ_a]'),
    plt.Line2D([0],[0], color='violet', lw=2.0, ls='--', marker='s', ms=4,
               label='NB Bostick-corrected  [ρ_B = ρ_a·(1+n)/(1−n)]'),
]
figC.legend(handles=handles_leg, loc='lower center', ncol=4,
            fontsize=9, framealpha=0.9, bbox_to_anchor=(0.5, -0.03))
figC.suptitle(
    'Top-5 Stations: Bayesian Posterior vs Niblett-Bostick Transforms\n'
    'Basic NB uses ρ_a directly; Bostick-corrected adjusts for the log-log slope '
    'n = d(log ρ_a)/d(log T) — positive n (phase > 45°) raises ρ, negative n lowers it.',
    fontsize=12, fontweight='bold', y=1.03)

outC = os.path.join(OUT, "nb_comparison_top5_detail.png")
figC.savefig(outC, dpi=200, bbox_inches='tight')
plt.close(figC)
print(f"Saved top-5 detail → {outC}")
print("\nAll done.")
