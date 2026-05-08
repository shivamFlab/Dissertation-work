"""
Regenerate convergence plots for all stations — 2 panels only (nRMS + log-likelihood).
Overwrites the existing *_convergence.jpg files in output/results/<station>/.
"""

import os, glob, h5py, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BASE     = "/Users/shivamkanchole/Desktop/Dissertation_work/new_code_setup/dissertation_code"
INV_ROOT = os.path.join(BASE, "output", "inversions")
RES_ROOT = os.path.join(BASE, "output", "results")

STATIONS = sorted([d for d in os.listdir(INV_ROOT)
                   if os.path.isdir(os.path.join(INV_ROOT, d))])

def read_chain(chain_path):
    """Read nRMS and log-likelihood traces from one chain .mat file."""
    nrms_steps, like_steps = [], []
    with h5py.File(chain_path, 'r') as f:
        sc   = f['Samples_Chain']
        nref = sc['misfit'].shape[0]        # number of steps
        for i in range(nref):
            ref_m = sc['misfit'][i, 0]
            ref_l = sc['like'][i, 0]
            nrms_steps.append(f[ref_m][()].flatten())
            like_steps.append(f[ref_l][()].flatten())
    nrms = np.concatenate(nrms_steps)
    like = np.concatenate(like_steps)
    return nrms, like

for sta in STATIONS:
    inv_dir = os.path.join(INV_ROOT, sta)
    res_dir = os.path.join(RES_ROOT, sta)
    chain_files = sorted(glob.glob(os.path.join(inv_dir, "MT_TD_Chain_*.mat")))
    if not chain_files:
        print(f"  SKIP {sta}: no chain files")
        continue

    print(f"  {sta}: reading {len(chain_files)} chains ...", end=' ', flush=True)

    all_nrms, all_like = [], []
    for cf in chain_files:
        try:
            nrms, like = read_chain(cf)
            all_nrms.append(nrms)
            all_like.append(like)
        except Exception as e:
            print(f"\n    WARN {os.path.basename(cf)}: {e}")

    if not all_nrms:
        print("no data")
        continue

    # ── Plot ──────────────────────────────────────────────────────────────────
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6), sharex=False)
    fig.suptitle(sta, fontweight='bold', fontsize=13)

    m = len(all_nrms[0])   # samples per chain
    xs = np.arange(1, m + 1)

    for nrms in all_nrms:
        ax1.plot(xs, nrms, lw=0.6, alpha=0.8)
    ax1.axhline(1, color='purple', linestyle='--', lw=1.2)
    ax1.set_xscale('log')
    ax1.set_ylim(-10, 10)
    ax1.set_xlim(1, m)
    ax1.set_ylabel('nRMS', fontsize=11)
    ax1.set_xlabel('# samples', fontsize=10)
    ax1.tick_params(labelsize=9)

    for like in all_like:
        with np.errstate(divide='ignore', invalid='ignore'):
            loglike = np.log10(np.where(like > 0, like, np.nan))
        ax2.plot(xs, loglike, lw=0.6, alpha=0.8)
    ax2.set_xscale('log')
    ax2.set_xlim(1, m)
    ax2.set_ylabel('log (likelihood)', fontsize=11)
    ax2.set_xlabel('# samples', fontsize=10)
    ax2.tick_params(labelsize=9)

    plt.tight_layout()

    out_path = os.path.join(res_dir, f"{sta}_convergence.jpg")
    fig.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close(fig)
    print(f"saved")

print("\nAll convergence plots regenerated.")
