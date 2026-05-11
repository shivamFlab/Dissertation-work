"""
Analyse all station inversion results and select the best 5.
Metrics used for ranking (all Bayesian MT quality indicators):
  1. nRMS proximity to 1.0  -- |mean_nrms - 1| lower is better
  2. Mean log-likelihood    -- higher is better (chain has found a good fit)
  3. Mean KL divergence     -- higher means data are informative / model is constrained
  4. Posterior uncertainty  -- mean(p95-p5) in log10(rho) space; lower is better
  5. Effective sample count -- more retained samples after burn-in/thinning => more reliable stats
"""

import os, h5py, numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import FancyArrowPatch
from station_config import SELECTED_STATIONS

RESULTS_DIR = "/Users/shivamkanchole/Desktop/Dissertation_work/new_code_setup/dissertation_code/output/results"
OUTPUT_DIR  = "/Users/shivamkanchole/Desktop/Dissertation_work/new_code_setup/dissertation_code/output"

stations = sorted([d for d in os.listdir(RESULTS_DIR)
                   if os.path.isdir(os.path.join(RESULTS_DIR, d))
                   and not d.startswith('SYN')])
print(f"Found {len(stations)} stations: {stations}\n")

records = []
for sta in stations:
    proc_path = os.path.join(RESULTS_DIR, sta, "MT_TD_Chain_Processed.mat")
    stat_path = os.path.join(RESULTS_DIR, sta, "MT_TD_Chain_Stat_info.mat")
    if not (os.path.exists(proc_path) and os.path.exists(stat_path)):
        print(f"  SKIP {sta}: missing .mat files")
        continue
    try:
        with h5py.File(proc_path, 'r') as f:
            nrms   = f['nrms_all'][:].flatten()
            like   = f['like_all'][:].flatten()
            ngrid  = f['ngrid'][:].flatten()
            n_eff  = len(nrms)

        with h5py.File(stat_path, 'r') as f:
            S    = f['S']
            KLd  = S['KLd'][:].flatten()
            p5   = S['p5'][:].flatten()
            p95  = S['p95'][:].flatten()

        mean_nrms   = float(np.mean(nrms))
        mean_like   = float(np.mean(like))
        mean_KLd    = float(np.nanmean(KLd[1:]))   # skip depth=0 (always 0)
        mean_uncert = float(np.mean(p95 - p5))
        nrms_close1 = float(np.abs(mean_nrms - 1.0))  # lower = better
        modal_layers = int(np.bincount(ngrid.astype(int)).argmax())

        records.append(dict(
            station     = sta,
            mean_nrms   = round(mean_nrms,  4),
            mean_like   = round(mean_like,  4),
            mean_KLd    = round(mean_KLd,   4),
            mean_uncert = round(mean_uncert,4),
            nrms_close1 = round(nrms_close1,4),
            modal_layers= modal_layers,
            n_eff       = n_eff,
        ))
        print(f"  {sta:12s}  nRMS={mean_nrms:.3f}  like={mean_like:.2f}  "
              f"KLd={mean_KLd:.2f}  unc={mean_uncert:.3f}  n={n_eff}")
    except Exception as e:
        print(f"  ERROR {sta}: {e}")

df = pd.DataFrame(records)

# ---- Composite score --------------------------------------------------------
# Rank each metric (1=best) then average; lower composite = better overall.
# nrms_close1: lower better → rank ascending
# mean_like:   higher better → rank descending
# mean_KLd:    higher better → rank descending
# mean_uncert: lower better  → rank ascending
# n_eff:       higher better → rank descending

df['rank_nrms']   = df['nrms_close1'].rank(ascending=True)
df['rank_like']   = df['mean_like'].rank(ascending=False)
df['rank_KLd']    = df['mean_KLd'].rank(ascending=False)
df['rank_uncert'] = df['mean_uncert'].rank(ascending=True)
df['rank_neff']   = df['n_eff'].rank(ascending=False)

# Weights: nRMS closeness-to-1 is the primary quality gate,
# then likelihood (goodness of fit), then KL (information content),
# then uncertainty (resolution), then sample count.
weights = dict(rank_nrms=0.30, rank_like=0.25, rank_KLd=0.20,
               rank_uncert=0.15, rank_neff=0.10)
df['composite'] = sum(df[k]*v for k, v in weights.items())
df = df.sort_values('composite').reset_index(drop=True)
df['overall_rank'] = df.index + 1

print("\n--- All stations ranked ---")
print(df[['station','mean_nrms','mean_like','mean_KLd','mean_uncert',
          'n_eff','composite','overall_rank']].to_string(index=False))

top4 = df[df['station'].isin(SELECTED_STATIONS)].copy()
print("\n=== TOP 4 SELECTED STATIONS ===")
print(top4[['station','mean_nrms','mean_like','mean_KLd','mean_uncert','n_eff']].to_string(index=False))

# ---- Justification figure ---------------------------------------------------
fig = plt.figure(figsize=(20, 18))
gs  = gridspec.GridSpec(3, 2, hspace=0.55, wspace=0.32)

top4_names = SELECTED_STATIONS
colors_all = ['#b0b0b0'] * len(df)
for _, row in top4.iterrows():
    colors_all[row['overall_rank'] - 1] = '#E63946'

ax_meta = [
    ('mean_nrms',   'Mean nRMS (target ≈ 1)',        True,  gs[0, 0]),
    ('mean_like',   'Mean Log-Likelihood (↑ better)', False, gs[0, 1]),
    ('mean_KLd',    'Mean KL Divergence (↑ better)',  False, gs[1, 0]),
    ('mean_uncert', 'Posterior Uncertainty p95–p5\n(log₁₀ρ, ↓ better)', True,  gs[1, 1]),
    ('n_eff',       'Effective Sample Count (↑ better)', False, gs[2, 0]),
]

for metric, ylabel, ascending, gsloc in ax_meta:
    ax = fig.add_subplot(gsloc)
    df_sorted = df.sort_values(metric, ascending=ascending).reset_index(drop=True)
    cols = ['#E63946' if s in top4_names else '#b0b0b0'
            for s in df_sorted['station']]
    ax.bar(range(len(df_sorted)), df_sorted[metric], color=cols, edgecolor='white', linewidth=0.5)
    ax.set_xticks(range(len(df_sorted)))
    ax.set_xticklabels(df_sorted['station'], rotation=90, fontsize=10)
    ax.set_ylabel(ylabel, fontsize=12)
    ax.set_title(ylabel.split('\n')[0], fontsize=13, fontweight='bold')
    ax.tick_params(axis='y', labelsize=11)
    if metric == 'mean_nrms':
        ax.axhline(1.0, color='navy', linestyle='--', linewidth=1.2, label='nRMS = 1 (ideal)')
        ax.legend(fontsize=11)
    # mark top5 explicitly
    for i, row in df_sorted.iterrows():
        if row['station'] in top4_names:
            ax.annotate('★', xy=(i, row[metric]),
                        xytext=(0, 4), textcoords='offset points',
                        ha='center', va='bottom', fontsize=11, color='#E63946')

# Composite score panel
ax_comp = fig.add_subplot(gs[2, 1])
df_comp = df.sort_values('composite').reset_index(drop=True)
cols_comp = ['#E63946' if s in top4_names else '#b0b0b0' for s in df_comp['station']]
ax_comp.bar(range(len(df_comp)), df_comp['composite'], color=cols_comp, edgecolor='white', linewidth=0.5)
ax_comp.set_xticks(range(len(df_comp)))
ax_comp.set_xticklabels(df_comp['station'], rotation=90, fontsize=10)
ax_comp.set_ylabel('Composite Score (↓ better)', fontsize=12)
ax_comp.set_title('Composite Quality Score\n(weighted rank across all metrics)', fontsize=13, fontweight='bold')
ax_comp.tick_params(axis='y', labelsize=11)
for i, row in df_comp.iterrows():
    if row['station'] in top4_names:
        ax_comp.annotate('★', xy=(i, row['composite']),
                         xytext=(0, 4), textcoords='offset points',
                         ha='center', va='bottom', fontsize=11, color='#E63946')

fig.suptitle('Station Quality Assessment — Bayesian 1D MT Inversion\n'
             'Red bars (★) = Selected Top-4 Stations', fontsize=15, fontweight='bold', y=0.99)

legend_elems = [plt.Rectangle((0,0),1,1, facecolor='#E63946', label='Top-4 selected'),
                plt.Rectangle((0,0),1,1, facecolor='#b0b0b0', label='Other stations')]
fig.legend(handles=legend_elems, loc='upper right', fontsize=12, framealpha=0.9)

out_fig = os.path.join(OUTPUT_DIR, "station_quality_comparison.png")
plt.savefig(out_fig, dpi=180, bbox_inches='tight')
print(f"\nFigure saved → {out_fig}")

# ---- Save summary CSV -------------------------------------------------------
csv_path = os.path.join(OUTPUT_DIR, "station_ranking.csv")
df.to_csv(csv_path, index=False)
print(f"Ranking CSV → {csv_path}")

# ---- Return top-5 info for progress log ------------------------------------
print("\n" + "="*60)
print("TOP 4 STATIONS FOR THESIS")
print("="*60)
for i, (_, row) in enumerate(top4.iterrows(), 1):
    print(f"{i}. {row['station']}  |  nRMS={row['mean_nrms']:.3f}  |  "
          f"LogLike={row['mean_like']:.2f}  |  KLd={row['mean_KLd']:.2f}  |  "
          f"Uncert={row['mean_uncert']:.3f}  |  Samples={row['n_eff']}")
