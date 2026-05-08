"""
Synthetic Data Validation
=========================
Validates the 1D Bayesian MT inversion workflow by generating synthetic
datasets from three known earth models representative of Eastern North America
tectonic provinces, and producing publication-quality figures of:

  Figure 1 — True models + synthetic sounding curves (pre-inversion)
             Shows what the inversion will try to recover.

  Figure 2 — Synthetic data in Z-format (.dat files) ready for the
             MATLAB rj-MCMC inversion (Bayesian_1D_MTDC_J_looped.m).

Three canonical 1D earth models:
  A. Cratonic Interior  — resistive crust + thick resistive keel  (Iowa-type)
  B. Sedimentary Basin  — conductive near-surface + resistive basement (ILQ44-type)
  C. Passive Margin     — thin crust, warm + conductive mantle     (GAX54-type)

Noise: 3% Gaussian on |Z| → propagated to Re(Z), Im(Z), Error columns.
Periods: 30 log-spaced from 0.01 s to 10000 s (matches USArray dataset range).

Outputs (all saved to output/synthetic/)
-----------------------------------------
  synthetic_true_models.png      — 3-column figure: model | appres | phase
  synthetic_data_A_craton.dat    — Z-format for MATLAB inversion
  synthetic_data_B_basin.dat
  synthetic_data_C_margin.dat
"""

import os, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import warnings
warnings.filterwarnings('ignore')

# ── paths ──────────────────────────────────────────────────────────────────────
BASE = "/Users/shivamkanchole/Desktop/Dissertation_work/new_code_setup/dissertation_code"
OUT  = os.path.join(BASE, "output", "synthetic")
os.makedirs(OUT, exist_ok=True)

MU0  = 4 * np.pi * 1e-7
SEED = 42
rng  = np.random.default_rng(SEED)

# ── Three canonical earth models ───────────────────────────────────────────────
# Each model: dict with 'name', 'label', 'rho' (Ω·m), 'z_top' (km), 'color'
# Last layer is halfspace; thicknesses computed from z_top differences.

MODELS = [
    {
        'name'  : 'A_craton',
        'label' : 'A — Cratonic Interior\n(Iowa / Midcontinent Rift)',
        'color' : 'steelblue',
        'z_top' : np.array([0,    10,   150]),   # km
        'rho'   : np.array([500, 5000,  20]),     # Ω·m  (crust | litho-mantle | asthenosphere)
        'layer_labels': ['Resistive\nupper crust\n(500 Ω·m)',
                         'Resistive\ncraton keel\n(5000 Ω·m)',
                         'Conductive\nasthenosphere\n(20 Ω·m)'],
    },
    {
        'name'  : 'B_basin',
        'label' : 'B — Sedimentary Basin\n(Illinois Basin / NMSZ)',
        'color' : 'darkorange',
        'z_top' : np.array([0,   5,    40,   150]),
        'rho'   : np.array([10, 500,  3000,   20]),
        'layer_labels': ['Conductive\nbasin fill\n(10 Ω·m)',
                         'Resistive\nbasement\n(500 Ω·m)',
                         'Resistive\nlitho-mantle\n(3000 Ω·m)',
                         'Conductive\nasthenosphere\n(20 Ω·m)'],
    },
    {
        'name'  : 'C_margin',
        'label' : 'C — Atlantic Passive Margin\n(Georgia Coastal Plain)',
        'color' : 'crimson',
        'z_top' : np.array([0,   3,   35,  120]),
        'rho'   : np.array([5,  200,  100,  10]),
        'layer_labels': ['Coastal\nsediments\n(5 Ω·m)',
                         'Thinned\ncrust\n(200 Ω·m)',
                         'Modified\nmantle\n(100 Ω·m)',
                         'Conductive\nasthenosphere\n(10 Ω·m)'],
    },
]

# ── Periods ────────────────────────────────────────────────────────────────────
T = np.logspace(-2, 4, 30)   # 0.01 s → 10000 s, 30 periods

# ── Forward model ──────────────────────────────────────────────────────────────
def mt1dfw(rho_lin, h_m, periods):
    """1D MT forward model (Wait-Price recursion). Returns Z [V/m/T], appres, phase."""
    n     = len(rho_lin)
    omega = 2 * np.pi / np.asarray(periods, dtype=float)
    Z     = np.zeros(len(omega), dtype=complex)
    ra    = np.zeros(len(omega))
    ph    = np.zeros(len(omega))
    for ip, w in enumerate(omega):
        imp      = np.zeros(n, dtype=complex)
        imp[-1]  = np.sqrt(1j * w * MU0 * rho_lin[-1])
        for j in range(n - 2, -1, -1):
            dj     = np.sqrt(1j * w * MU0 / rho_lin[j])
            wj     = dj * rho_lin[j]
            ej     = np.exp(-2.0 * h_m[j] * dj)
            rj     = (wj - imp[j+1]) / (wj + imp[j+1])
            imp[j] = wj * (1.0 - rj*ej) / (1.0 + rj*ej)
        Z[ip]  = imp[0]
        ra[ip] = abs(imp[0])**2 / (MU0 * w)
        ph[ip] = np.degrees(np.arctan2(imp[0].imag, imp[0].real))
    return Z, ra, ph

def add_noise(Z, noise_pct=3.0):
    """Add Gaussian noise to Z at noise_pct % of |Z|."""
    noise  = rng.standard_normal(len(Z)) + 1j * rng.standard_normal(len(Z))
    err    = (noise_pct / 100.0) * np.abs(Z)
    Z_noisy = Z + err * noise / np.sqrt(2)
    return Z_noisy, (noise_pct / 100.0) * np.abs(Z_noisy)

def model_to_arrays(m):
    """Convert z_top (km) + rho (Ω·m) → h (m) for forward model."""
    z_km = m['z_top']
    rho  = m['rho']
    h_m  = np.diff(z_km) * 1000.0          # layer thicknesses in metres
    return rho, h_m

# ── Compute forward responses for all models ───────────────────────────────────
results = {}
for m in MODELS:
    rho, h_m = model_to_arrays(m)
    Z_true, ra_true, ph_true = mt1dfw(rho, h_m, T)
    Z_noisy, err_Z           = add_noise(Z_true, noise_pct=3.0)
    omega  = 2 * np.pi / T
    ra_obs = np.abs(Z_noisy)**2 / (MU0 * omega)
    ph_obs = np.degrees(np.arctan2(Z_noisy.imag, Z_noisy.real))
    # error propagation to appres and phase
    ra_err = 2 * np.abs(Z_noisy) * err_Z / (MU0 * omega)
    ph_err = np.degrees(err_Z / np.abs(Z_noisy))

    results[m['name']] = dict(
        T=T, Z_true=Z_true, Z_noisy=Z_noisy, err_Z=err_Z,
        ra_true=ra_true, ph_true=ph_true,
        ra_obs=ra_obs, ph_obs=ph_obs,
        ra_err=ra_err, ph_err=ph_err,
    )

# ── Figure 1: True model + synthetic sounding curves ──────────────────────────
DEPTH_MAX = 300   # km to plot

fig = plt.figure(figsize=(18, 14))
gs  = gridspec.GridSpec(3, 3, figure=fig, hspace=0.45, wspace=0.38)

for row, m in enumerate(MODELS):
    r    = results[m['name']]
    col  = m['color']
    z    = m['z_top']
    rho  = m['rho']

    # ── Col 0: True resistivity model (staircase) ──────────────────────────
    ax0 = fig.add_subplot(gs[row, 0])
    # build staircase
    z_plot   = [0]
    rho_plot = []
    for i in range(len(rho)):
        rho_plot += [np.log10(rho[i]), np.log10(rho[i])]
        bot = z[i+1] if i+1 < len(z) else z[i] + (z[-1] - z[-2] if len(z) > 1 else 50)
        z_plot += [z[i], bot]
    z_plot   = z_plot[:-1]   # trim last repeated bottom
    rho_plot = rho_plot

    # pair them correctly: staircase = alternating rho, depth pairs
    xs, ys = [], []
    for i in range(len(rho)):
        z_top = z[i]
        z_bot = z[i+1] if i+1 < len(z) else DEPTH_MAX
        xs += [np.log10(rho[i]), np.log10(rho[i])]
        ys += [z_top, z_bot]

    ax0.plot(xs, ys, color=col, lw=2.5)
    ax0.fill_betweenx(ys, xs, min(xs) - 0.5, color=col, alpha=0.15)
    ax0.set_xlim(-0.5, 4.5)
    ax0.set_ylim(0, DEPTH_MAX)
    ax0.invert_yaxis()
    ax0.set_xlabel('log₁₀ρ (Ω·m)', fontsize=9)
    if row == 0:
        ax0.set_title('True Earth Model', fontsize=10, fontweight='bold')
    ax0.set_ylabel('Depth (km)', fontsize=9)
    ax0.tick_params(labelsize=8)
    ax0.set_title(m['label'], fontsize=9.5, fontweight='bold', color=col, pad=4)

    # annotate layer resistivities
    for i in range(len(rho)):
        z_mid = (z[i] + (z[i+1] if i+1 < len(z) else DEPTH_MAX)) / 2
        if z_mid < DEPTH_MAX:
            ax0.text(np.log10(rho[i]) + 0.07, z_mid,
                     m['layer_labels'][i],
                     fontsize=6, va='center', color=col, alpha=0.85)

    # ── Col 1: Apparent resistivity ────────────────────────────────────────
    ax1 = fig.add_subplot(gs[row, 1])
    ax1.plot(r['T'], np.log10(r['ra_true']), color=col, lw=2.0,
             label='True (noise-free)', zorder=3)
    ax1.errorbar(r['T'], np.log10(r['ra_obs']),
                 yerr=0.4343 * r['ra_err'] / r['ra_obs'],
                 fmt='ko', ms=4, elinewidth=0.9, capsize=2.5,
                 label='Synthetic obs. (3% noise)', zorder=5)
    ax1.set_xscale('log')
    ax1.set_xlabel('Period (s)', fontsize=9)
    ax1.set_ylabel('log₁₀ρₐ (Ω·m)', fontsize=9)
    ax1.tick_params(labelsize=8)
    if row == 0:
        ax1.set_title('Apparent Resistivity', fontsize=10, fontweight='bold')
        ax1.legend(fontsize=7.5, framealpha=0.85)

    # ── Col 2: Phase ───────────────────────────────────────────────────────
    ax2 = fig.add_subplot(gs[row, 2])
    ax2.plot(r['T'], r['ph_true'], color=col, lw=2.0, zorder=3)
    ax2.errorbar(r['T'], r['ph_obs'], yerr=r['ph_err'],
                 fmt='ko', ms=4, elinewidth=0.9, capsize=2.5, zorder=5)
    ax2.axhline(45, color='grey', lw=0.8, ls=':', label='45° reference')
    ax2.set_xscale('log')
    ax2.set_ylim(0, 90)
    ax2.set_xlabel('Period (s)', fontsize=9)
    ax2.set_ylabel('Phase (°)', fontsize=9)
    ax2.tick_params(labelsize=8)
    if row == 0:
        ax2.set_title('Impedance Phase', fontsize=10, fontweight='bold')

fig.suptitle(
    "Synthetic MT Dataset — Three Canonical 1D Earth Models for Eastern North America\n"
    "Solid line = noise-free forward response  |  Black dots = synthetic observations (3% Gaussian noise)\n"
    "These datasets are used to validate the transdimensional Bayesian inversion before application to field data.",
    fontsize=10.5, fontweight='bold', y=1.02)

out1 = os.path.join(OUT, "synthetic_true_models.png")
fig.savefig(out1, dpi=200, bbox_inches='tight')
plt.close(fig)
print(f"Saved → {out1}")

# ── Save .dat files for MATLAB rj-MCMC inversion ──────────────────────────────
# Format: Period(s)  Re(Z)  Im(Z)  Error   (same as real station .dat files)
for m in MODELS:
    r    = results[m['name']]
    path = os.path.join(OUT, f"synthetic_data_{m['name']}.dat")
    with open(path, 'w') as fid:
        for i in range(len(r['T'])):
            fid.write(f"{r['T'][i]:12.5f}  "
                      f"{r['Z_noisy'][i].real:+14.6E}  "
                      f"{r['Z_noisy'][i].imag:+14.6E}  "
                      f"{r['err_Z'][i]:14.6E}\n")
    print(f"Saved → {path}")

print("\nDone. To invert these datasets:")
print("  1. Copy synthetic_data_*.dat to MT_DC_function/MT_data_Z.dat")
print("  2. Run Bayesian_1D_MTDC_J_looped.m (MATLAB) with the desired model")
print("  3. Post-process chains using Process_All_Chains/A_02_process_chains.m")
print("  4. Plot posterior vs. true model using synthetic_recovery_plot.py (TODO)")
