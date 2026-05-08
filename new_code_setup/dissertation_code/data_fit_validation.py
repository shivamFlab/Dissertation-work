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

import os, h5py, scipy.io, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

# ── paths ─────────────────────────────────────────────────────────────────────
BASE = "/Users/shivamkanchole/Desktop/Dissertation_work/new_code_setup/dissertation_code"
OBS  = os.path.join(BASE, "data", "observed_data")
RES  = os.path.join(BASE, "output", "results")
M1D  = os.path.join(BASE, "data", "model_1D")
OUT  = os.path.join(BASE, "output")

TOP5     = ['IAL37_05', 'IAJ39_05', 'CON27_05', 'OKU32_05', 'GAX54_05']
STATIONS = sorted([d for d in os.listdir(RES) if os.path.isdir(os.path.join(RES, d))])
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

def load_mecmus_fwd(sta):
    """Load MECMUS-2025 model → linear rho, thicknesses in m."""
    path = os.path.join(M1D, f"{sta}_model_1D.mat")
    d    = scipy.io.loadmat(path)
    m    = d['model_1D'][0, 0]
    z    = m['z'].flatten()            # km
    rho  = m['rho'].flatten()          # log10(Ω·m)
    h    = np.diff(z) * 1000.0        # m
    return 10.0 ** rho, h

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

        rho_mec, h_mec = load_mecmus_fwd(sta)
        Z_mec, ra_mec, ph_mec = mt1dfw(rho_mec, h_mec, T)

        # Observed complex Z for NRMS
        data   = np.loadtxt(os.path.join(OBS, f"{sta}.dat"))
        Z_obs  = data[:, 1] + 1j * data[:, 2]
        err_Z  = data[:, 3]
        nrms_bay = compute_nrms(data[:,1], data[:,2], err_Z, Z_bay)
        nrms_mec = compute_nrms(data[:,1], data[:,2], err_Z, Z_mec)

        results[sta] = dict(
            T=T, rho_a_obs=rho_a_obs, phi_obs=phi_obs,
            rho_a_err=rho_a_err, phi_err=phi_err,
            ra_bay=ra_bay, ph_bay=ph_bay,
            ra_mec=ra_mec, ph_mec=ph_mec,
            nrms_bay=nrms_bay, nrms_mec=nrms_mec,
        )
        print(f"  {sta:12s}  Bay NRMS={nrms_bay:.3f}   MEC NRMS={nrms_mec:.3f}")
    except Exception as e:
        print(f"  ERROR {sta}: {e}")

# ── Figure 1: all 23 stations — apparent resistivity data fit ─────────────────
NCOLS, NROWS = 5, 5
fig1, axes1 = plt.subplots(NROWS, NCOLS, figsize=(18, 18),
                            gridspec_kw=dict(hspace=0.55, wspace=0.40))

for idx, sta in enumerate(STATIONS):
    ax  = axes1.flat[idx]
    res = results.get(sta)
    is_top5 = sta in TOP5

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
        ax.plot(T, np.log10(res['ra_mec']), 'r--', lw=1.3, label='MECMUS-2025')

        ax.set_xscale('log')
        ax.set_xlabel('Period (s)', fontsize=6)
        ax.set_ylabel('log₁₀ρa (Ω·m)', fontsize=6)
        ax.tick_params(labelsize=5.5)

        # Annotate NRMS
        ax.text(0.03, 0.97,
                f"Bay: {res['nrms_bay']:.2f}\nMEC: {res['nrms_mec']:.2f}",
                transform=ax.transAxes, fontsize=5.5, va='top',
                color='navy', bbox=dict(fc='white', alpha=0.7, pad=1.5,
                                        edgecolor='none'))

    title_col = '#CC0000' if is_top5 else '#222222'
    ax.set_title(sta.replace('_05', ''), fontsize=7.5,
                 fontweight='bold' if is_top5 else 'normal',
                 color=title_col, pad=2)
    if is_top5:
        for sp in ax.spines.values():
            sp.set_edgecolor('#CC0000')
            sp.set_linewidth(1.8)

# Legend once, shared
handles, labels = axes1.flat[0].get_legend_handles_labels()
fig1.legend(handles, labels, loc='lower right', fontsize=9,
            framealpha=0.9, ncol=3, bbox_to_anchor=(0.99, 0.01))
for idx in range(len(STATIONS), NROWS * NCOLS):
    axes1.flat[idx].set_visible(False)

fig1.suptitle(
    'Data-Fit Validation: Observed MT Apparent Resistivity vs Forward Predictions\n'
    'All 23 stations  |  NRMS annotations: Bay = Bayesian, MEC = MECMUS-2025  '
    '|  Red-bordered = Top-5',
    fontsize=11, fontweight='bold', y=0.998)

out1 = os.path.join(OUT, "data_fit_all_stations.png")
fig1.savefig(out1, dpi=180, bbox_inches='tight')
plt.close(fig1)
print(f"\nSaved → {out1}")

# ── Figure 2: top-5 detail — appres (row 1) + phase (row 2) ──────────────────
fig2, axes2 = plt.subplots(2, 5, figsize=(20, 10),
                            gridspec_kw=dict(hspace=0.38, wspace=0.35))

for col, sta in enumerate(TOP5):
    res = results.get(sta)
    if res is None:
        continue
    T = res['T']

    # ── row 0: apparent resistivity ──────────────────────────────────────────
    ax = axes2[0, col]
    ax.errorbar(T, np.log10(res['rho_a_obs']),
                yerr=0.4343 * res['rho_a_err'] / res['rho_a_obs'],
                fmt='ko', ms=4, elinewidth=1.0, capsize=3,
                label='Observed', zorder=5)
    ax.plot(T, np.log10(res['ra_bay']), 'b-',  lw=2.0, label='Bayesian mean')
    ax.plot(T, np.log10(res['ra_mec']), 'r--', lw=1.8, label='MECMUS-2025')
    ax.set_xscale('log')
    ax.set_ylabel('log₁₀ρa (Ω·m)', fontsize=10)
    ax.tick_params(labelsize=8)
    ax.set_title(f"{sta.replace('_05','')}\n"
                 f"Bay NRMS={res['nrms_bay']:.3f}  |  MEC NRMS={res['nrms_mec']:.3f}",
                 fontsize=10, fontweight='bold', color='#CC0000')
    ax.set_xlabel('')

    # ── row 1: phase ─────────────────────────────────────────────────────────
    ax2 = axes2[1, col]
    ax2.errorbar(T, res['phi_obs'], yerr=res['phi_err'],
                 fmt='ko', ms=4, elinewidth=1.0, capsize=3, zorder=5)
    ax2.plot(T, res['ph_bay'], 'b-',  lw=2.0)
    ax2.plot(T, res['ph_mec'], 'r--', lw=1.8)
    ax2.axhline(45, color='grey', lw=0.8, linestyle=':')
    ax2.set_xscale('log')
    ax2.set_xlabel('Period (s)', fontsize=10)
    ax2.set_ylabel('Phase (°)', fontsize=10)
    ax2.set_ylim(0, 90)
    ax2.tick_params(labelsize=8)

# Shared legend above the figure
handles_leg = [
    plt.Line2D([0],[0], color='black', marker='o', ms=5, linestyle='none',
               label='Observed'),
    plt.Line2D([0],[0], color='blue',  lw=2.0, label='Bayesian posterior mean'),
    plt.Line2D([0],[0], color='red',   lw=1.8, linestyle='--',
               label='MECMUS-2025 deterministic'),
]
fig2.legend(handles=handles_leg, loc='upper center', ncol=3, fontsize=10,
            framealpha=0.92, bbox_to_anchor=(0.5, 1.02))

fig2.suptitle(
    'Top-5 Stations — Data Fit: Observed MT Data vs Forward Predictions\n'
    'Lower NRMS = better fit.  Bayesian NRMS < MECMUS NRMS validates the '
    'Bayesian model as the superior local 1-D representation.',
    fontsize=11, fontweight='bold', y=1.06)

out2 = os.path.join(OUT, "data_fit_top5_detail.png")
fig2.savefig(out2, dpi=200, bbox_inches='tight')
plt.close(fig2)
print(f"Saved → {out2}")
print("\nDone.")
