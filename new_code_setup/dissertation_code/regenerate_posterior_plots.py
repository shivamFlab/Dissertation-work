"""
Regenerate *_posterior.jpg and *_logposterior.jpg for all stations.
Fixes the colorbar / y-axis label overlap by using constrained_layout.
Overwrites existing JPEGs in output/results/<station>/.
"""

import os, h5py, scipy.io, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

BASE     = "/Users/shivamkanchole/Desktop/Dissertation_work/new_code_setup/dissertation_code"
RES_ROOT = os.path.join(BASE, "output", "results")
M1D_DIR  = os.path.join(BASE, "data", "model_1D")
STATIONS = sorted([d for d in os.listdir(RES_ROOT)
                   if os.path.isdir(os.path.join(RES_ROOT, d))])

def stairs_xy(z, rho):
    """Staircase vectors for a 1D model (for MECMUS overlay)."""
    xs, ys = [], []
    for i in range(len(rho)):
        z_top = z[i]
        z_bot = z[i+1] if i+1 < len(z) else z[i]*2
        xs += [rho[i], rho[i]]; ys += [z_top, z_bot]
    return np.array(xs), np.array(ys)

def load_m1d(sta):
    path = os.path.join(M1D_DIR, f"{sta}_model_1D.mat")
    if not os.path.exists(path):
        return None, None
    d = scipy.io.loadmat(path)
    m = d['model_1D'][0, 0]
    return m['z'].flatten(), m['rho'].flatten()   # km, log10(Ohm.m)

def plot_posterior(stat_path, m1d_z, m1d_rho, sta, logdepth=False):
    """
    Build the 3-panel posterior figure.
    logdepth=False  →  linear depth axis (posterior)
    logdepth=True   →  log-spaced depth axis (logposterior)
    """
    with h5py.File(stat_path, 'r') as f:
        S        = f['S']
        PDF      = S['posteriorPDF'][:].T.astype(float)   # (nZbins, nRhobins)
        zPlot    = S['zPlot'][:].flatten() / 1000          # metres → km
        rhoPlot  = S['rhoPlot'][:].flatten()               # log10(Ohm.m)
        p5       = S['p5'][:].flatten()
        p95      = S['p95'][:].flatten()
        kSamp    = S['kSamples'][:].T                      # (nZbins-1, nSamples)
        dz       = float(S['dz'][()])
        ngrid    = f['ngrid'][:].flatten().astype(int)

    # Mask low-probability cells
    PDF[PDF <= 0] = np.nan
    logPDF = np.log10(PDF)
    logPDF[logPDF < -2] = np.nan

    # Interface probability curve
    n_samp  = kSamp.shape[1]
    kPDF    = np.nansum(kSamp, axis=1) / (np.nansum(kSamp) * dz / 1000)
    kPrior  = np.nanmean(kPDF)
    kPDF[0] = 0

    fig, axes = plt.subplots(1, 3, figsize=(14, 7), constrained_layout=True)
    fig.suptitle(sta, fontweight='bold', fontsize=13)

    ax1, ax2, ax3 = axes

    # ── Panel 1: Posterior PDF ────────────────────────────────────────────────
    pcm = ax1.pcolormesh(rhoPlot, zPlot, logPDF,
                         cmap='jet', vmin=-2, vmax=1.5, shading='auto')
    ax1.step(p5,  zPlot, where='mid', color='red', linewidth=1.2)
    ax1.step(p95, zPlot, where='mid', color='red', linewidth=1.2)

    if m1d_z is not None:
        sx, sy = stairs_xy(m1d_z, m1d_rho)
        ax1.plot(sx, sy, '--k', linewidth=2)

    ax1.set_xlim(-1, 5)
    ax1.set_ylim(zPlot[0], zPlot[-2])
    ax1.invert_yaxis()
    ax1.set_xlabel('log(ρ) (ohm-m)', fontsize=11)
    depth_label = 'log10 Depth (Km)' if logdepth else 'Depth (Km)'
    ax1.set_ylabel(depth_label, fontsize=11)
    ax1.tick_params(labelsize=9)
    cb = fig.colorbar(pcm, ax=ax1, shrink=0.8, pad=0.02)
    cb.set_label('log10 (PDF)', fontsize=9)
    cb.ax.tick_params(labelsize=8)

    # ── Panel 2: Interface probability ───────────────────────────────────────
    ax2.plot(kPDF, zPlot[:len(kPDF)], linewidth=2, color='steelblue')
    ax2.axvline(kPrior, color='black', linestyle='--', linewidth=1)
    ax2.set_ylim(zPlot[0], zPlot[-2])
    ax2.invert_yaxis()
    ax2.set_ylabel(depth_label, fontsize=11)
    ax2.set_xlabel('probability density', fontsize=11)
    ax2.tick_params(labelsize=9)

    # ── Panel 3: Number-of-layers histogram ───────────────────────────────────
    ax3.hist(ngrid, bins=np.arange(ngrid.min()-0.5, ngrid.max()+1.5),
             density=True, color='steelblue', edgecolor='white')
    ax3.set_xlabel('# of subsurface layers', fontsize=11)
    ax3.set_ylabel('probability density', fontsize=11)
    ax3.tick_params(labelsize=9)

    return fig

# ── Regenerate for all stations ───────────────────────────────────────────────
for sta in STATIONS:
    res_dir   = os.path.join(RES_ROOT, sta)
    stat_path = os.path.join(res_dir, "MT_TD_Chain_Stat_info.mat")
    log_path  = os.path.join(res_dir, "MT_TD_Chain_LogStat.mat")

    m1d_z, m1d_rho = load_m1d(sta)
    print(f"  {sta} ...", end=' ', flush=True)

    # ── Posterior (linear depth) ──────────────────────────────────────────────
    if os.path.exists(stat_path):
        try:
            fig = plot_posterior(stat_path, m1d_z, m1d_rho, sta, logdepth=False)
            out = os.path.join(res_dir, f"{sta}_posterior.jpg")
            fig.savefig(out, dpi=300, bbox_inches='tight')
            plt.close(fig)
            print("posterior ✓", end=' ', flush=True)
        except Exception as e:
            print(f"posterior ERR:{e}", end=' ', flush=True)

    # ── Log-posterior (log-spaced depth) ─────────────────────────────────────
    if os.path.exists(log_path):
        try:
            fig = plot_posterior(log_path, m1d_z, m1d_rho, sta, logdepth=True)
            out = os.path.join(res_dir, f"{sta}_logposterior.jpg")
            fig.savefig(out, dpi=300, bbox_inches='tight')
            plt.close(fig)
            print("logposterior ✓", end=' ', flush=True)
        except Exception as e:
            print(f"logposterior ERR:{e}", end=' ', flush=True)

    print()

print("\nAll posterior plots regenerated.")
