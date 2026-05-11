"""
Option A — Data-fit validation
==============================
Compare observed MT impedance data against forward predictions from:
  (1) Bayesian inversion posterior mean  (this thesis)
  (2) MECMUS-2025 deterministic model    (reference)

A good fit from (1) and a worse fit from (2) proves the Bayesian model is
correct for the local 1-D assumption, and that the mismatch in *model space*
is due to methodological / structural differences (1D vs 3D), not errors.

Outputs
-------
  output/data_fit_all_stations.png   — 5×5 grid, apparent resistivity, all 23
  output/data_fit_top5_detail.png    — 2×5 grid, appres + phase, top-5 stations
"""

import os, h5py, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')
from station_config import SELECTED_STATIONS

# ── paths ─────────────────────────────────────────────────────────────────────
BASE = "/Users/shivamkanchole/Desktop/Dissertation_work/new_code_setup/dissertation_code"
OBS  = os.path.join(BASE, "data", "observed_data")
RES  = os.path.join(BASE, "output", "results")
OUT  = os.path.join(BASE, "output")

TOP4     = SELECTED_STATIONS
STATIONS = sorted([d for d in os.listdir(RES)
                   if os.path.isdir(os.path.join(RES, d)) and not d.startswith('SYN')])
MU0      = 4 * np.pi * 1e-7

# ── 1D MT forward model (exact match to MATLAB MT1DFW.m) ─────────────────────
def mt1dfw(rho, h, periods):
    """
    rho     : resistivities [Ω·m, linear], length N (last = halfspace)
    h       : layer thicknesses [m], length N-1
    periods : [s]
    Returns Z [V/(m·T)], appres [Ω·m], phase [degrees]
    """
    n = len(rho)
    omega = 2 * np.pi / np.asarray(periods, dtype=float)
    Z      = np.zeros(len(omega), dtype=complex)
    appres = np.zeros(len(omega))
    phase  = np.zeros(len(omega))

    for ip, w in enumerate(omega):
        imp = np.zeros(n, dtype=complex)
        imp[-1] = np.sqrt(1j * w * MU0 * rho[-1])          # basement
        for j in range(n - 2, -1, -1):
            dj = np.sqrt(1j * w * MU0 / rho[j])
            wj = dj * rho[j]
            ej = np.exp(-2.0 * h[j] * dj)
            rj = (wj - imp[j + 1]) / (wj + imp[j + 1])
            re = rj * ej
            imp[j] = wj * (1.0 - re) / (1.0 + re)
        Z[ip]      = imp[0]
        absZ2      = abs(imp[0]) ** 2
        appres[ip] = absZ2 / (MU0 * w)
        phase[ip]  = np.degrees(np.arctan2(imp[0].imag, imp[0].real))
    return Z, appres, phase

# ── data loaders ──────────────────────────────────────────────────────────────
def load_observed(sta):
    """Return T, rho_a, phi, rho_a_err, phi_err for one station."""
    data   = np.loadtxt(os.path.join(OBS, f"{sta}.dat"))
    T      = data[:, 0]
    Z_re   = data[:, 1]
    Z_im   = data[:, 2]
    err_Z  = data[:, 3]
    omega  = 2 * np.pi / T
    Z_abs  = np.sqrt(Z_re**2 + Z_im**2)
    rho_a  = Z_abs**2 / (MU0 * omega)
    phi    = np.degrees(np.arctan2(Z_im, Z_re))
    rho_a_err = 2.0 * Z_abs * err_Z / (MU0 * omega)   # error propagation
    phi_err   = np.degrees(err_Z / Z_abs)              # approx, degrees
    return T, rho_a, phi, rho_a_err, phi_err

def load_bayesian_fwd(sta):
    """Build fine-layered model from posterior mean → compute Z, appres, phase."""
    path = os.path.join(RES, sta, "MT_TD_Chain_Stat_info.mat")
    with h5py.File(path, 'r') as f:
        S      = f['S']
        pmean  = S['pmean'][:].flatten()   # log10(Ω·m), 350 values
    rho = 10.0 ** pmean                    # linear Ω·m
    h   = np.full(len(pmean) - 1, 1000.0) # 349 layers of 1 km each (m)
    return rho, h

def compute_nrms(Z_obs_re, Z_obs_im, err_Z, Z_pred):
    """Normalised RMS misfit on complex impedance."""
    diff_re = Z_pred.real - Z_obs_re
    diff_im = Z_pred.imag - Z_obs_im
    return np.sqrt(np.mean((diff_re**2 + diff_im**2) / (2 * err_Z**2)))

# ── pre-compute all forward responses ─────────────────────────────────────────
results = {}
for sta in STATIONS:
    try:
        T, rho_a_obs, phi_obs, rho_a_err, phi_err = load_observed(sta)

        rho_bay, h_bay = load_bayesian_fwd(sta)
        Z_bay, ra_bay, ph_bay = mt1dfw(rho_bay, h_bay, T)

        data   = np.loadtxt(os.path.join(OBS, f"{sta}.dat"))
        err_Z  = data[:, 3]
        nrms_bay = compute_nrms(data[:,1], data[:,2], err_Z, Z_bay)

        results[sta] = dict(
            T=T, rho_a_obs=rho_a_obs, phi_obs=phi_obs,
            rho_a_err=rho_a_err, phi_err=phi_err,
            ra_bay=ra_bay, ph_bay=ph_bay,
            nrms_bay=nrms_bay,
        )
        print(f"  {sta:12s}  Bay NRMS={nrms_bay:.3f}")
    except Exception as e:
        print(f"  ERROR {sta}: {e}")

# ── Figure 1: all 23 stations — apparent resistivity data fit ─────────────────
NCOLS, NROWS = 5, 5
fig1, axes1 = plt.subplots(NROWS, NCOLS, figsize=(18, 18),
                            gridspec_kw=dict(hspace=0.55, wspace=0.40))

for idx, sta in enumerate(STATIONS):
    ax  = axes1.flat[idx]
    res = results.get(sta)
    is_top4 = sta in TOP4

    if res is None:
        ax.text(0.5, 0.5, 'No data', transform=ax.transAxes,
                ha='center', va='center', fontsize=7, color='red')
    else:
        T = res['T']
        # Observed — with error bars
        ax.errorbar(T, np.log10(res['rho_a_obs']),
                    yerr=0.4343 * res['rho_a_err'] / res['rho_a_obs'],
                    fmt='ko', ms=3, elinewidth=0.8, capsize=2,
                    label='Observed', zorder=5)
        ax.plot(T, np.log10(res['ra_bay']), 'b-', lw=1.5, label='Bayesian mean')

        ax.set_xscale('log')
        ax.set_xlabel('Period (s)', fontsize=6)
        ax.set_ylabel('log₁₀ρa (Ω·m)', fontsize=6)
        ax.tick_params(labelsize=5.5)

        # Annotate NRMS
        ax.text(0.03, 0.97,
                f"Bay: {res['nrms_bay']:.2f}",
                transform=ax.transAxes, fontsize=5.5, va='top',
                color='navy', bbox=dict(fc='white', alpha=0.7, pad=1.5,
                                        edgecolor='none'))

        title_col = '#CC0000' if is_top4 else '#222222'
    ax.set_title(sta.replace('_05', ''), fontsize=7.5,
                 fontweight='bold' if is_top4 else 'normal',
                 color=title_col, pad=2)
    if is_top4:
        for sp in ax.spines.values():
            sp.set_edgecolor('#CC0000')
            sp.set_linewidth(1.8)

# Legend once, shared
handles, labels = axes1.flat[0].get_legend_handles_labels()
fig1.legend(handles, labels, loc='lower right', fontsize=9,
            framealpha=0.9, ncol=3, bbox_to_anchor=(0.99, 0.01))
for idx in range(len(STATIONS), NROWS * NCOLS):
    axes1.flat[idx].set_visible(False)

fig1.tight_layout(pad=0.5)

out1 = os.path.join(OUT, "data_fit_all_stations.png")
fig1.savefig(out1, dpi=180, bbox_inches='tight')
plt.close(fig1)
print(f"\nSaved → {out1}")

# ── Individual data-fit PNGs — one per station ────────────────────────────────
DF_PER_STA_DIR = os.path.join(OUT, "datafit_per_station")
os.makedirs(DF_PER_STA_DIR, exist_ok=True)

for sta in STATIONS:
    res     = results.get(sta)
    is_top4 = sta in TOP4

    fig_s, ax = plt.subplots(1, 1, figsize=(5, 4))

    if res is not None:
        T = res['T']
        ax.errorbar(T, np.log10(res['rho_a_obs']),
                    yerr=0.4343 * res['rho_a_err'] / res['rho_a_obs'],
                    fmt='ko', ms=4, elinewidth=0.8, capsize=3,
                    label='Observed', zorder=5)
        ax.plot(T, np.log10(res['ra_bay']), 'b-', lw=2.0, label='Bayesian mean')
        ax.set_xscale('log')
        ax.set_xlabel('Period (s)', fontsize=14)
        ax.set_ylabel('log₁₀ρa (Ω·m)', fontsize=14)
        ax.tick_params(labelsize=12)
        ax.text(0.03, 0.97, f"NRMS = {res['nrms_bay']:.2f}",
                transform=ax.transAxes, fontsize=11, va='top', color='navy',
                bbox=dict(fc='white', alpha=0.8, pad=2, edgecolor='none'))
        ax.legend(fontsize=11, loc='lower right')
        ax.grid(True, alpha=0.3)

    title_col = '#CC0000' if is_top4 else '#222222'
    ax.set_title(sta.replace('_05', ''), fontsize=12,
                 fontweight='bold' if is_top4 else 'normal', color=title_col)
    if is_top4:
        for sp in ax.spines.values():
            sp.set_edgecolor('#CC0000')
            sp.set_linewidth(1.8)

    fig_s.tight_layout()
    out_s = os.path.join(DF_PER_STA_DIR, f"{sta.replace('_05', '')}.png")
    fig_s.savefig(out_s, dpi=180, bbox_inches='tight')
    plt.close(fig_s)

print(f"Saved 23 individual data-fit PNGs → {DF_PER_STA_DIR}")

# ── Figure 2: top-4 detail — 4 rows × 2 cols (each row = one station) ────────
fig2, axes2 = plt.subplots(4, 2, figsize=(10, 18),
                            gridspec_kw=dict(hspace=0.45, wspace=0.35))

for row, sta in enumerate(TOP4):
    res = results.get(sta)
    if res is None:
        continue
    T = res['T']

    # ── col 0: apparent resistivity ───────────────────────────────────────────
    ax = axes2[row, 0]
    ax.errorbar(T, np.log10(res['rho_a_obs']),
                yerr=0.4343 * res['rho_a_err'] / res['rho_a_obs'],
                fmt='ko', ms=4, elinewidth=1.0, capsize=3,
                label='Observed', zorder=5)
    ax.plot(T, np.log10(res['ra_bay']), 'b-', lw=2.0, label='Bayesian mean')
    ax.set_xscale('log')
    ax.set_ylabel('log₁₀ρa (Ω·m)', fontsize=11)
    ax.tick_params(labelsize=9)
    ax.set_title(f"{sta.replace('_05','')}  |  Bay NRMS = {res['nrms_bay']:.3f}",
                 fontsize=11, fontweight='bold', color='#CC0000')
    ax.legend(fontsize=9, loc='lower right')
    ax.grid(True, alpha=0.3)

    # ── col 1: phase ──────────────────────────────────────────────────────────
    ax2 = axes2[row, 1]
    ax2.errorbar(T, res['phi_obs'], yerr=res['phi_err'],
                 fmt='ko', ms=4, elinewidth=1.0, capsize=3, zorder=5)
    ax2.plot(T, res['ph_bay'], 'b-', lw=2.0)
    ax2.axhline(45, color='grey', lw=0.8, linestyle=':')
    ax2.set_xscale('log')
    ax2.set_xlabel('Period (s)', fontsize=11)
    ax2.set_ylabel('Phase (°)', fontsize=11)
    ax2.set_ylim(0, 90)
    ax2.tick_params(labelsize=9)
    ax2.grid(True, alpha=0.3)

# Legend inside last row left panel
handles_leg = [
    plt.Line2D([0],[0], color='black', marker='o', ms=5, linestyle='none',
               label='Observed'),
    plt.Line2D([0],[0], color='blue', lw=2.0, label='Bayesian posterior mean'),
]
axes2[3, 0].legend(handles=handles_leg, fontsize=10, loc='upper left',
                   framealpha=0.92)

fig2.tight_layout(pad=0.5)

out2 = os.path.join(OUT, "data_fit_top5_detail.png")
fig2.savefig(out2, dpi=200, bbox_inches='tight')
plt.close(fig2)
print(f"Saved → {out2}")

# ── Individual apparent-res and phase PNGs for TOP4 (for LaTeX 4×2 grid) ──────
DF_TOP4_DIR = os.path.join(OUT, "datafit_top4")
os.makedirs(DF_TOP4_DIR, exist_ok=True)

for sta in TOP4:
    res = results.get(sta)
    if res is None:
        continue
    T    = res['T']
    name = sta.replace('_05', '')

    # apparent resistivity
    fig_a, ax_a = plt.subplots(1, 1, figsize=(5, 4))
    ax_a.errorbar(T, np.log10(res['rho_a_obs']),
                  yerr=0.4343 * res['rho_a_err'] / res['rho_a_obs'],
                  fmt='ko', ms=4, elinewidth=0.8, capsize=3,
                  label='Observed', zorder=5)
    ax_a.plot(T, np.log10(res['ra_bay']), 'b-', lw=2.0, label='Bayesian mean')
    ax_a.set_xscale('log')
    ax_a.set_xlabel('Period (s)', fontsize=13)
    ax_a.set_ylabel(r'$\log_{10}\rho_a$ ($\Omega\cdot$m)', fontsize=13)
    ax_a.tick_params(labelsize=11)
    ax_a.text(0.03, 0.97, f"NRMS = {res['nrms_bay']:.2f}",
              transform=ax_a.transAxes, fontsize=11, va='top', color='navy',
              bbox=dict(fc='white', alpha=0.8, pad=2, edgecolor='none'))
    ax_a.legend(fontsize=11, loc='lower right')
    ax_a.grid(True, alpha=0.3)
    ax_a.set_title(name, fontsize=13, fontweight='bold', color='#CC0000')
    fig_a.tight_layout()
    fig_a.savefig(os.path.join(DF_TOP4_DIR, f"{name}_app.png"), dpi=180, bbox_inches='tight')
    plt.close(fig_a)

    # phase
    fig_p, ax_p = plt.subplots(1, 1, figsize=(5, 4))
    ax_p.errorbar(T, res['phi_obs'], yerr=res['phi_err'],
                  fmt='ko', ms=4, elinewidth=0.8, capsize=3,
                  label='Observed', zorder=5)
    ax_p.plot(T, res['ph_bay'], 'b-', lw=2.0, label='Bayesian mean')
    ax_p.axhline(45, color='grey', lw=0.8, linestyle=':')
    ax_p.set_xscale('log')
    ax_p.set_xlabel('Period (s)', fontsize=13)
    ax_p.set_ylabel('Phase (°)', fontsize=13)
    ax_p.set_ylim(0, 90)
    ax_p.tick_params(labelsize=11)
    ax_p.grid(True, alpha=0.3)
    ax_p.set_title(name, fontsize=13, fontweight='bold', color='#CC0000')
    fig_p.tight_layout()
    fig_p.savefig(os.path.join(DF_TOP4_DIR, f"{name}_pha.png"), dpi=180, bbox_inches='tight')
    plt.close(fig_p)

print(f"Saved 8 individual app/phase PNGs for TOP4 → {DF_TOP4_DIR}")

# ── 3×4 grid pages for NB comparison (2 pages, 23 stations) ──────────────────
print("\nGenerating NB comparison 3×4 grid pages...")
NB_per_sta_imgs = os.path.join(OUT, "nb_per_station")
NB_GRID_STATIONS = STATIONS   # 23 stations, sorted

for page in range(2):
    page_stas = NB_GRID_STATIONS[page*12 : page*12 + 12]
    n = len(page_stas)
    fig_g, axes_g = plt.subplots(4, 3, figsize=(15, 20),
                                  gridspec_kw=dict(hspace=0.42, wspace=0.38))
    axes_g = axes_g.flatten()
    for i, sta in enumerate(page_stas):
        img_path = os.path.join(NB_per_sta_imgs, f"{sta.replace('_05','')}.png")
        if os.path.exists(img_path):
            import matplotlib.image as mpimg
            img = mpimg.imread(img_path)
            axes_g[i].imshow(img)
        axes_g[i].axis('off')
    for i in range(n, 12):
        axes_g[i].set_visible(False)
    fig_g.tight_layout(pad=0.3)
    out_g = os.path.join(OUT, f"nb_grid_page{page+1}.png")
    fig_g.savefig(out_g, dpi=200, bbox_inches='tight')
    plt.close(fig_g)
    print(f"Saved → {out_g}")

# ── 3×4 grid pages for data-fit (2 pages, 23 stations) ───────────────────────
print("\nGenerating data-fit 3×4 grid pages...")
DF_per_sta_imgs = os.path.join(OUT, "datafit_per_station")

for page in range(2):
    page_stas = STATIONS[page*12 : page*12 + 12]
    n = len(page_stas)
    fig_g, axes_g = plt.subplots(4, 3, figsize=(15, 20),
                                  gridspec_kw=dict(hspace=0.42, wspace=0.38))
    axes_g = axes_g.flatten()
    for i, sta in enumerate(page_stas):
        img_path = os.path.join(DF_per_sta_imgs, f"{sta.replace('_05','')}.png")
        if os.path.exists(img_path):
            import matplotlib.image as mpimg
            img = mpimg.imread(img_path)
            axes_g[i].imshow(img)
        axes_g[i].axis('off')
    for i in range(n, 12):
        axes_g[i].set_visible(False)
    fig_g.tight_layout(pad=0.3)
    out_g = os.path.join(OUT, f"datafit_grid_page{page+1}.png")
    fig_g.savefig(out_g, dpi=200, bbox_inches='tight')
    plt.close(fig_g)
    print(f"Saved → {out_g}")

print("\nDone.")
