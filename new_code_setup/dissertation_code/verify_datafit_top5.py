"""
Data-fit verification for the top-5 stations.

For each station, we:
  1. Extract the Bayesian posterior mean model (pmean vs depth from Stat_info)
  2. Run the 1D MT forward model to get predicted rho_a and phase
  3. Plot predicted vs observed apparent resistivity and phase

If the predicted curves fall within the observed data error bars, the inversion
results are correct — the model reproduces the data.

Output: output/datafit_verification_top5.png
"""

import os, h5py, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import warnings
warnings.filterwarnings('ignore')
from station_config import SELECTED_STATIONS

MU0  = 4 * np.pi * 1e-7
BASE = "/Users/shivamkanchole/Desktop/Dissertation_work/new_code_setup/dissertation_code"
OBS  = os.path.join(BASE, "data", "observed_data")
RES  = os.path.join(BASE, "output", "results")
OUT  = os.path.join(BASE, "output")

TOP4 = SELECTED_STATIONS

# ── 1D MT forward model ────────────────────────────────────────────────────────
def mt_forward_1d(rho_layers, thk_m, periods):
    """
    Standard recursive 1D MT forward model (Wait 1954 / Cagniard formula).

    rho_layers : [N]   resistivities in Ohm.m  (last entry = half-space)
    thk_m      : [N-1] layer thicknesses in m
    periods    : [M]   periods in s
    Returns    : rho_a [Ohm.m], phi [degrees]
    """
    N      = len(rho_layers)
    rho_a  = np.zeros(len(periods))
    phi    = np.zeros(len(periods))

    for ip, T in enumerate(periods):
        omega = 2.0 * np.pi / T
        # Half-space at bottom
        Z = np.sqrt(1j * omega * MU0 * rho_layers[-1])
        # Propagate upward layer by layer
        for k in range(N - 2, -1, -1):
            rk   = rho_layers[k]
            hk   = thk_m[k]
            Zk   = np.sqrt(1j * omega * MU0 * rk)   # layer impedance
            kk   = np.sqrt(1j * omega * MU0 / rk)   # layer wave number
            th   = np.tanh(kk * hk)
            Z    = Zk * (Z + Zk * th) / (Zk + Z * th)

        rho_a[ip] = abs(Z)**2 / (MU0 * omega)
        phi[ip]   = np.degrees(np.arctan2(Z.imag, Z.real))

    return rho_a, phi

# ── load data and Bayesian mean model ─────────────────────────────────────────
def load_observed(sta):
    data  = np.loadtxt(os.path.join(OBS, f"{sta}.dat"))
    T     = data[:, 0]
    Z_re  = data[:, 1]
    Z_im  = data[:, 2]
    Z_err = data[:, 3]
    Z_abs = np.sqrt(Z_re**2 + Z_im**2)
    rho_a = Z_abs**2 / (MU0 * 2 * np.pi / T)
    phi   = np.degrees(np.arctan2(Z_im, Z_re))
    # Propagate error to rho_a: drho_a/d|Z| = 2|Z|/(mu0*omega)
    rho_a_err = 2 * Z_abs * Z_err / (MU0 * 2 * np.pi / T)
    return T, rho_a, phi, rho_a_err

def load_bayesian_mean(sta):
    path = os.path.join(RES, sta, "MT_TD_Chain_Stat_info.mat")
    with h5py.File(path, 'r') as f:
        S     = f['S']
        zPlot = S['zPlot'][:].flatten()       # metres (midpoints)
        pmean = S['pmean'][:].flatten()        # log10(Ohm.m)
        p5    = S['p5'][:].flatten()
        p95   = S['p95'][:].flatten()
        dz    = float(S['dz'][()])             # bin size in metres
    rho_mean = 10**pmean
    thk  = np.full(len(rho_mean) - 1, dz)     # all layers same thickness; last = half-space
    return zPlot / 1000, rho_mean, thk, p5, p95

# ── build the figure ──────────────────────────────────────────────────────────
# Layout per station: [posterior PDF | rho_a fit | phase fit]
# 5 stations × 3 panels

fig = plt.figure(figsize=(22, 15))
outer = gridspec.GridSpec(4, 3, figure=fig, hspace=0.55, wspace=0.40,
                          left=0.06, right=0.97, top=0.93, bottom=0.05)

rank_labels = ['1st', '2nd', '3rd', '4th']
DEPTH_MAX = 350

for row, (sta, rank) in enumerate(zip(TOP4, rank_labels)):
    T_obs, rho_obs, phi_obs, rho_err = load_observed(sta)
    z_km, rho_mean, thk_m, p5, p95   = load_bayesian_mean(sta)

    # ── Forward model from posterior mean ─────────────────────────────────────
    rho_pred, phi_pred = mt_forward_1d(rho_mean, thk_m, T_obs)

    # Forward model from p5 and p95 bounds (to show uncertainty envelope in data space)
    rho_lo,  phi_lo  = mt_forward_1d(10**p5,  thk_m, T_obs)
    rho_hi,  phi_hi  = mt_forward_1d(10**p95, thk_m, T_obs)

    # ── Panel 1: Posterior PDF ─────────────────────────────────────────────────
    ax1 = fig.add_subplot(outer[row, 0])
    path_stat = os.path.join(RES, sta, "MT_TD_Chain_Stat_info.mat")
    with h5py.File(path_stat, 'r') as f:
        S       = f['S']
        PDF     = S['posteriorPDF'][:].T.astype(float)
        rhoPlot = S['rhoPlot'][:].flatten()
        zPlot_km = S['zPlot'][:].flatten() / 1000
    PDF[PDF <= 0] = np.nan
    logPDF = np.log10(PDF)
    logPDF[logPDF < -2] = np.nan
    ax1.pcolormesh(rhoPlot, zPlot_km, logPDF, cmap='inferno', vmin=-2, vmax=0.5,
                   shading='auto')
    ax1.step(p5,           z_km, where='mid', color='white', lw=1.0, ls='--', alpha=0.8)
    ax1.step(p95,          z_km, where='mid', color='white', lw=1.0, ls='--', alpha=0.8)
    ax1.step(np.log10(rho_mean), z_km, where='mid', color='cyan', lw=1.5)
    ax1.set_xlim(-0.5, 3.2); ax1.set_ylim(0, DEPTH_MAX); ax1.invert_yaxis()
    ax1.set_xlabel('log₁₀ρ (Ω·m)', fontsize=9)
    ax1.set_ylabel('Depth (km)', fontsize=9)
    ax1.set_title(f'({rank}) {sta.replace("_05","")} — Posterior', fontsize=10,
                  fontweight='bold', color='#CC0000')
    ax1.tick_params(labelsize=8)

    # ── Panel 2: Apparent resistivity fit ─────────────────────────────────────
    ax2 = fig.add_subplot(outer[row, 1])
    ax2.errorbar(T_obs, np.log10(rho_obs), yerr=rho_err / (rho_obs * np.log(10)),
                 fmt='ko', ms=4, capsize=3, elinewidth=0.8, label='Observed', zorder=5)
    ax2.fill_between(T_obs, np.log10(rho_lo), np.log10(rho_hi),
                     color='steelblue', alpha=0.25, label='Predicted 90% CI')
    ax2.plot(T_obs, np.log10(rho_pred), color='steelblue', lw=2.0,
             label='Predicted (mean)', zorder=4)
    ax2.set_xscale('log')
    ax2.set_xlabel('Period (s)', fontsize=9)
    ax2.set_ylabel('log₁₀ρa (Ω·m)', fontsize=9)
    ax2.set_title(f'({rank}) {sta.replace("_05","")} — ρa Data Fit', fontsize=10,
                  fontweight='bold', color='#CC0000')
    ax2.legend(fontsize=7.5, loc='best')
    ax2.tick_params(labelsize=8)
    ax2.grid(True, alpha=0.3)

    # ── Panel 3: Phase fit ─────────────────────────────────────────────────────
    ax3 = fig.add_subplot(outer[row, 2])
    ax3.semilogx(T_obs, phi_obs, 'ko', ms=4, label='Observed', zorder=5)
    ax3.fill_between(T_obs, phi_lo, phi_hi,
                     color='darkorange', alpha=0.25, label='Predicted 90% CI')
    ax3.semilogx(T_obs, phi_pred, color='darkorange', lw=2.0,
                 label='Predicted (mean)', zorder=4)
    ax3.axhline(45, color='grey', lw=0.8, ls=':', label='45° (half-space)')
    ax3.set_xlabel('Period (s)', fontsize=9)
    ax3.set_ylabel('Phase (°)', fontsize=9)
    ax3.set_title(f'({rank}) {sta.replace("_05","")} — Phase Data Fit', fontsize=10,
                  fontweight='bold', color='#CC0000')
    ax3.set_ylim(0, 90)
    ax3.legend(fontsize=7.5, loc='best')
    ax3.tick_params(labelsize=8)
    ax3.grid(True, alpha=0.3)

    # Compute nRMS for this station as a text annotation
    residuals = (np.log(rho_pred) - np.log(rho_obs)) / (rho_err / rho_obs)
    nrms_fwd = float(np.sqrt(np.mean(residuals**2)))
    ax2.text(0.97, 0.04, f'nRMS = {nrms_fwd:.2f}', transform=ax2.transAxes,
             ha='right', va='bottom', fontsize=8,
             bbox=dict(boxstyle='round,pad=0.3', facecolor='lightyellow', alpha=0.8))

fig.suptitle('Data-Fit Verification — Top-4 Selected Stations\n'
             'Posterior mean model forward response vs observed MT data\n'
             'If predicted (blue/orange) matches observed (black dots) → results are correct',
             fontsize=12, fontweight='bold')

out_path = os.path.join(OUT, "datafit_verification_top5.png")
fig.savefig(out_path, dpi=180, bbox_inches='tight')
plt.close(fig)
print(f"Saved → {out_path}")
