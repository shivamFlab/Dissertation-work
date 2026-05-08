"""
Compare Bayesian 1D MT inversion results (this thesis) against the
MECMUS-2025 deterministic reference model for all 23 stations.

Outputs:
  output/comparison_all_stations.png  -- 5×5 grid, all 23 stations, top-5 highlighted
  output/comparison_top5_detail.png   -- 1×5 detail panel, top-5 stations with full PDF
"""

import os, h5py, scipy.io, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.colors import LogNorm
import warnings
warnings.filterwarnings('ignore')

# ── paths ──────────────────────────────────────────────────────────────────────
BASE  = "/Users/shivamkanchole/Desktop/Dissertation_work/new_code_setup/dissertation_code"
RES   = os.path.join(BASE, "output", "results")
M1D   = os.path.join(BASE, "data", "model_1D")
OUT   = os.path.join(BASE, "output")

TOP5  = ['IAL37_05', 'IAJ39_05', 'CON27_05', 'OKU32_05', 'GAX54_05']
STATIONS = sorted([d for d in os.listdir(RES) if os.path.isdir(os.path.join(RES,d))])

# ── helpers ────────────────────────────────────────────────────────────────────
def load_bayesian(sta):
    """Load posterior statistics for one station."""
    path = os.path.join(RES, sta, "MT_TD_Chain_Stat_info.mat")
    with h5py.File(path, 'r') as f:
        S = f['S']
        # h5py transposes MATLAB arrays → PDF is (nRhobins, nZbins) in Python
        PDF     = S['posteriorPDF'][:].T          # → (nZbins, nRhobins)
        zPlot   = S['zPlot'][:].flatten() / 1000  # metres → km
        rhoPlot = S['rhoPlot'][:].flatten()        # log10(Ω·m)
        p5      = S['p5'][:].flatten()
        p95     = S['p95'][:].flatten()
        pmean   = S['pmean'][:].flatten()
    return dict(PDF=PDF, z=zPlot, rho=rhoPlot, p5=p5, p95=p95, pmean=pmean)

def load_deterministic(sta):
    """Load MECMUS-2025 1D model for one station."""
    path = os.path.join(M1D, f"{sta}_model_1D.mat")
    d = scipy.io.loadmat(path)
    m = d['model_1D'][0, 0]
    z   = m['z'].flatten()    # km
    rho = m['rho'].flatten()  # log10(Ω·m)
    return z, rho

def stairs_xy(z, rho):
    """Build staircase x/y vectors for a 1D model (horizontal steps, depth down)."""
    n = len(z)
    xs, ys = [], []
    for i in range(n):
        z_top = z[i]
        z_bot = z[i+1] if i+1 < n else z[i] + (z[i]-z[i-1] if i>0 else 10)
        xs += [rho[i], rho[i]]
        ys += [z_top, z_bot]
    return np.array(xs), np.array(ys)

DEPTH_MAX = 350   # km — match S.zMax
RHO_MIN, RHO_MAX = -0.5, 3.2

# ── Figure 1: all 23 stations on a 5×5 grid ───────────────────────────────────
NCOLS, NROWS = 5, 5
fig1, axes1 = plt.subplots(NROWS, NCOLS, figsize=(18, 22),
                           gridspec_kw=dict(hspace=0.55, wspace=0.40))

for idx, sta in enumerate(STATIONS):
    ax = axes1.flat[idx]
    is_top5 = sta in TOP5

    try:
        bay = load_bayesian(sta)
        det_z, det_rho = load_deterministic(sta)

        # Bayesian uncertainty band (p5 → p95)
        ax.fill_betweenx(bay['z'], bay['p5'], bay['p95'],
                         color='steelblue', alpha=0.25, label='Bayes 90% CI')
        # Bayesian mean
        ax.plot(bay['pmean'], bay['z'],
                color='steelblue', lw=1.4, label='Bayes mean')
        # MECMUS-2025 deterministic
        sx, sy = stairs_xy(det_z, det_rho)
        ax.plot(sx, sy, color='crimson', lw=1.4,
                linestyle='--', label='MECMUS-2025')

    except Exception as e:
        ax.text(0.5, 0.5, f"Error:\n{e}", transform=ax.transAxes,
                ha='center', va='center', fontsize=6, color='red')

    ax.set_xlim(RHO_MIN, RHO_MAX)
    ax.set_ylim(0, DEPTH_MAX)
    ax.invert_yaxis()
    ax.tick_params(labelsize=6)
    ax.set_xlabel('log₁₀ρ (Ω·m)', fontsize=6.5)
    ax.set_ylabel('Depth (km)', fontsize=6.5)

    # Title: red + bold border for top-5
    title_col = '#CC0000' if is_top5 else '#222222'
    ax.set_title(sta.replace('_05',''), fontsize=8, fontweight='bold' if is_top5 else 'normal',
                 color=title_col, pad=3)
    if is_top5:
        for spine in ax.spines.values():
            spine.set_edgecolor('#CC0000')
            spine.set_linewidth(2.0)

# Add legend once
handles, labels = axes1.flat[0].get_legend_handles_labels()
fig1.legend(handles, labels, loc='lower right', fontsize=9,
            framealpha=0.9, ncol=3, bbox_to_anchor=(0.99, 0.01))

# Hide unused subplots
for idx in range(len(STATIONS), NROWS*NCOLS):
    axes1.flat[idx].set_visible(False)

fig1.suptitle('Bayesian Inversion vs MECMUS-2025 Deterministic Model\n'
              'All 23 stations  |  Red-bordered = Top-5 selected for thesis',
              fontsize=13, fontweight='bold', y=0.995)

out1 = os.path.join(OUT, "comparison_all_stations.png")
fig1.savefig(out1, dpi=180, bbox_inches='tight')
plt.close(fig1)
print(f"Saved → {out1}")

# ── Figure 2: Top-5 detailed (full posterior PDF + deterministic) ──────────────
fig2, axes2 = plt.subplots(1, 5, figsize=(20, 10),
                           gridspec_kw=dict(wspace=0.35))

rank_labels = ['1st', '2nd', '3rd', '4th', '5th']

for col, (sta, rank) in enumerate(zip(TOP5, rank_labels)):
    ax = axes2[col]

    bay = load_bayesian(sta)
    det_z, det_rho = load_deterministic(sta)

    # Mask very low PDF values (log10(PDF) < -2) as in original MATLAB code
    PDF = bay['PDF'].copy().astype(float)
    PDF[PDF <= 0] = np.nan
    with np.errstate(divide='ignore'):
        logPDF = np.log10(PDF)
    logPDF[logPDF < -2] = np.nan

    # 2D posterior PDF colourmap
    pcm = ax.pcolormesh(bay['rho'], bay['z'], logPDF,
                        cmap='inferno', vmin=-2, vmax=0.5,
                        shading='auto')

    # Bayesian p5 / p95 bounds
    ax.step(bay['p5'],  bay['z'], where='mid', color='white', lw=1.2,
            linestyle='--', alpha=0.85, label='p5/p95')
    ax.step(bay['p95'], bay['z'], where='mid', color='white', lw=1.2,
            linestyle='--', alpha=0.85)
    # Bayesian mean
    ax.step(bay['pmean'], bay['z'], where='mid', color='cyan', lw=1.5,
            label='Bayes mean')
    # MECMUS-2025
    sx, sy = stairs_xy(det_z, det_rho)
    ax.plot(sx, sy, color='lime', lw=2.0, linestyle='-',
            label='MECMUS-2025')

    ax.set_xlim(RHO_MIN, RHO_MAX)
    ax.set_ylim(0, DEPTH_MAX)
    ax.invert_yaxis()
    ax.set_xlabel('log₁₀ρ (Ω·m)', fontsize=11)
    if col == 0:
        ax.set_ylabel('Depth (km)', fontsize=11)
    ax.set_title(f'({rank})  {sta.replace("_05","")}', fontsize=12,
                 fontweight='bold', color='#CC0000')
    ax.tick_params(labelsize=9)

    # Colourbar on each panel
    cb = plt.colorbar(pcm, ax=ax, shrink=0.70, pad=0.02)
    cb.set_label('log₁₀(PDF)', fontsize=8)
    cb.ax.tick_params(labelsize=7)

# Shared legend under the figure
handles2 = [
    plt.Line2D([0],[0], color='white',  lw=1.2, linestyle='--', label='Bayesian 90% CI (p5/p95)'),
    plt.Line2D([0],[0], color='cyan',   lw=1.5, label='Bayesian mean'),
    plt.Line2D([0],[0], color='lime',   lw=2.0, label='MECMUS-2025 (deterministic)'),
]
fig2.legend(handles=handles2, loc='lower center', ncol=3, fontsize=10,
            framealpha=0.9, bbox_to_anchor=(0.5, -0.02))

fig2.suptitle('Top-5 Station Results: Bayesian Posterior vs MECMUS-2025 Deterministic Model',
              fontsize=14, fontweight='bold', y=1.01)

out2 = os.path.join(OUT, "comparison_top5_detail.png")
fig2.savefig(out2, dpi=200, bbox_inches='tight')
plt.close(fig2)
print(f"Saved → {out2}")

print("\nDone. Both figures generated successfully.")
