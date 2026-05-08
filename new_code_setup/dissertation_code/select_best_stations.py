"""
Station selection for thesis — map + profiles
=============================================
Produces two figures:

  output/station_selection_map.png
      — All 23 stations on a geological-province background map.
        Top-5 selected stations annotated with name + NRMS.

  output/station_selection_profiles.png
      — Side-by-side Bayesian posterior profiles for the 5 selected
        stations, annotated with the geological province and key
        resistivity features (sedimentary cover, crust, LAB).
"""

import os, h5py, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import warnings
warnings.filterwarnings('ignore')

BASE = "/Users/shivamkanchole/Desktop/Dissertation_work/new_code_setup/dissertation_code"
RES  = os.path.join(BASE, "output", "results")
OUT  = os.path.join(BASE, "output")

# ── station data ──────────────────────────────────────────────────────────────
ALL_STATIONS = {
    'CON27_05': (40.98, -102.55), 'GAX54_05': (33.79, -82.61),
    'IAJ39_05': (43.33, -91.65),  'IAL37_05': (42.01, -93.88),
    'IAN36_05': (40.79, -95.13),  'ILN43_05': (40.61, -89.02),
    'ILQ44_05': (38.71, -88.76),  'INQ46_05': (38.57, -87.05),
    'KSP29_05': (39.70, -101.04), 'KSS31_05': (37.79, -99.77),
    'MNE34_05': (46.66, -95.14),  'MOO38_05': (40.19, -93.48),
    'NDB26_05': (48.60, -102.27), 'NDF28_05': (46.04, -100.75),
    'NEO34_05': (40.24, -96.89),  'OKT29_05': (36.98, -101.46),
    'OKU32_05': (36.53, -99.13),  'SDG31_05': (45.37, -98.23),
    'TXA38_05': (32.59, -95.36),  'TXB30_05': (32.17, -101.24),
    'TXG39_05': (29.17, -95.32),  'TXY33_05': (33.75, -98.95),
    'TXZ34_05': (33.24, -98.13),
}

NRMS_BAY = {
    'CON27_05':2.603,'GAX54_05':0.981,'IAJ39_05':0.618,'IAL37_05':1.234,
    'IAN36_05':0.324,'ILN43_05':0.483,'ILQ44_05':0.273,'INQ46_05':1.386,
    'KSP29_05':3.731,'KSS31_05':4.867,'MNE34_05':2.264,'MOO38_05':1.844,
    'NDB26_05':3.054,'NDF28_05':2.614,'NEO34_05':3.093,'OKT29_05':0.790,
    'OKU32_05':4.284,'SDG31_05':2.846,'TXA38_05':2.463,'TXB30_05':1.977,
    'TXG39_05':2.591,'TXY33_05':2.674,'TXZ34_05':2.458,
}

# ── 5 selected stations ───────────────────────────────────────────────────────
SELECTED = {
    'IAL37_05': {
        'rank': 1,
        'province': 'Iowa Horst / MCR axis',
        'geo_story': 'Midcontinent Rift axis\n(1.1 Ga basalts, thick lithosphere)',
        'color': '#e31a1c',
    },
    'IAJ39_05': {
        'rank': 2,
        'province': 'MCR eastern flank\n(Iowa–Minnesota border)',
        'geo_story': 'MCR flank — lateral rift\ngeometry & lithosphere thinning',
        'color': '#ff7f00',
    },
    'ILQ44_05': {
        'rank': 3,
        'province': 'S. Illinois Basin /\nNew Madrid Seismic Zone',
        'geo_story': 'Thick Paleozoic basin +\nReelfoot Rift (Cambrian) conductor',
        'color': '#33a02c',
    },
    'GAX54_05': {
        'rank': 4,
        'province': 'Piedmont / Appalachian\nterrane (Georgia)',
        'geo_story': 'Laurentian–Gondwanan\nsuture; Appalachian orogen',
        'color': '#1f78b4',
    },
    'MNE34_05': {
        'rank': 5,
        'province': 'Superior Craton margin\n(NW Minnesota)',
        'geo_story': 'Archean lithosphere —\nthick, cold, resistive keel',
        'color': '#6a3d9a',
    },
}

# ── Figure 1: station location map ────────────────────────────────────────────
proj = ccrs.LambertConformal(central_longitude=-95, central_latitude=40)

fig1 = plt.figure(figsize=(14, 10))
ax  = fig1.add_subplot(1, 1, 1, projection=proj)
ax.set_extent([-110, -75, 25, 53], crs=ccrs.PlateCarree())

# Background features
ax.add_feature(cfeature.LAND,       facecolor='#f5f0e8', zorder=0)
ax.add_feature(cfeature.OCEAN,      facecolor='#d0e8f5', zorder=0)
ax.add_feature(cfeature.LAKES,      facecolor='#d0e8f5', zorder=1, alpha=0.7)
ax.add_feature(cfeature.RIVERS,     edgecolor='#a0c8e0', linewidth=0.5, zorder=1)
ax.add_feature(cfeature.STATES,     edgecolor='#888888', linewidth=0.6, zorder=2)
ax.add_feature(cfeature.BORDERS,    edgecolor='#555555', linewidth=1.2, zorder=2)
ax.add_feature(cfeature.COASTLINE,  edgecolor='#333333', linewidth=1.0, zorder=2)
ax.gridlines(draw_labels=True, linewidth=0.4, color='grey',
             alpha=0.5, linestyle='--')

# Draw approximate geological province boundaries (simplified polygons)
province_patches = [
    # Midcontinent Rift corridor (Iowa through Minnesota/Kansas)
    mpatches.FancyArrowPatch(
        (-95.5, 47.0), (-91.5, 43.5),
        arrowstyle='-', color='darkred', lw=2.5,
        transform=ccrs.PlateCarree(), zorder=3, alpha=0.5,
        linestyle='dashed'
    ),
]

# Label approximate province names on map
province_labels = [
    (-97.0, 48.5, 'WILLISTON\nBASIN',        '#8B7355'),
    (-91.5, 47.5, 'SUPERIOR\nCRATON',        '#6a3d9a'),
    (-93.5, 44.5, 'MIDCONTINENT\nRIFT (MCR)','#e31a1c'),
    (-89.5, 40.0, 'ILLINOIS\nBASIN',         '#33a02c'),
    (-100.5,38.5, 'GREAT\nPLAINS',           '#b8860b'),
    (-99.0, 35.5, 'ANADARKO\nBASIN',         '#8B4513'),
    (-97.0, 30.5, 'GULF COAST\nBASIN',       '#4682B4'),
    (-97.5, 33.0, 'PERMIAN\nBASIN',          '#708090'),
    (-82.5, 36.5, 'APPALACHIAN\nOROGEN',     '#1f78b4'),
]

for lon, lat, label, col in province_labels:
    ax.text(lon, lat, label, transform=ccrs.PlateCarree(),
            fontsize=6.5, color=col, ha='center', va='center',
            fontweight='bold', alpha=0.75,
            bbox=dict(fc='white', alpha=0.45, edgecolor='none', pad=1))

# Plot all non-selected stations (grey)
for sta, (lat, lon) in ALL_STATIONS.items():
    if sta not in SELECTED:
        nrms = NRMS_BAY[sta]
        ax.plot(lon, lat, 'o', color='grey', ms=6, transform=ccrs.PlateCarree(),
                zorder=4, alpha=0.7, mew=0.5, mec='white')

# Plot selected stations (coloured + labelled)
for sta, info in SELECTED.items():
    lat, lon = ALL_STATIONS[sta]
    nrms = NRMS_BAY[sta]
    col  = info['color']
    rank = info['rank']

    ax.plot(lon, lat, '*', color=col, ms=18, transform=ccrs.PlateCarree(),
            zorder=6, mew=0.8, mec='white')

    # Offset label to avoid overlap
    offsets = {'IAL37_05':(1.5, 0.8), 'IAJ39_05':(-3.5, 1.2),
               'ILQ44_05':(1.5,-1.5), 'GAX54_05':(1.8, 0.8),
               'MNE34_05':(-3.5, 0.5)}
    dx, dy = offsets.get(sta, (1.5, 0.8))

    short = sta.replace('_05','')
    ax.annotate(f'({rank}) {short}\nNRMS={nrms:.2f}',
                xy=(lon, lat), xytext=(lon + dx, lat + dy),
                transform=ccrs.PlateCarree(), fontsize=7.5,
                fontweight='bold', color=col, zorder=7,
                arrowprops=dict(arrowstyle='->', color=col, lw=0.9),
                bbox=dict(fc='white', alpha=0.85, edgecolor=col,
                          boxstyle='round,pad=0.3', lw=0.8))

# Legend
legend_handles = [
    mpatches.Patch(color='grey',     label='Other stations (not selected)'),
] + [
    plt.Line2D([0],[0], marker='*', color='w', markerfacecolor=info['color'],
               ms=12, label=f"({info['rank']}) {sta.replace('_05','')}: "
                            f"{info['province'].replace(chr(10),' ')}")
    for sta, info in SELECTED.items()
]
ax.legend(handles=legend_handles, loc='lower left', fontsize=7.5,
          framealpha=0.93, borderpad=0.8, title='Selected stations',
          title_fontsize=8.5)

ax.set_title(
    'Station Selection for Thesis — Eastern/Central North America\n'
    '23 total stations  |  ★ = Top-5 selected (data quality + geological diversity)',
    fontsize=12, fontweight='bold', pad=10)

out1 = os.path.join(OUT, "station_selection_map.png")
fig1.savefig(out1, dpi=200, bbox_inches='tight')
plt.close(fig1)
print(f"Saved → {out1}")

# ── Figure 2: Bayesian posterior profiles for the 5 selected stations ─────────
def load_bayesian(sta):
    path = os.path.join(RES, sta, "MT_TD_Chain_Stat_info.mat")
    with h5py.File(path, 'r') as f:
        S = f['S']
        PDF   = S['posteriorPDF'][:].T
        z     = S['zPlot'][:].flatten() / 1000
        rho   = S['rhoPlot'][:].flatten()
        p5    = S['p5'][:].flatten()
        p95   = S['p95'][:].flatten()
        pmean = S['pmean'][:].flatten()
    return dict(PDF=PDF, z=z, rho=rho, p5=p5, p95=p95, pmean=pmean)

DEPTH_MAX   = 300
RHO_MIN, RHO_MAX = -0.5, 3.2

fig2, axes = plt.subplots(1, 5, figsize=(20, 11),
                          gridspec_kw=dict(wspace=0.32))

geo_features = {
    'IAL37_05': [
        (0,  10, '#f4d9a0', 'Phanerozoic\nsediments'),
        (10, 45, '#e8c49a', 'Proterozoic crust\n(MCR basalts)'),
        (45,120, '#d4b8b0', 'Resistive\nlithosphere'),
        (120,280,'#b0c8e8', 'Asthenosphere\n(LAB zone)'),
    ],
    'IAJ39_05': [
        (0,  8,  '#f4d9a0', 'Sediments'),
        (8,  50, '#e8c49a', 'MCR flank\ncrust'),
        (50,130, '#d4b8b0', 'Resistive\nlithosphere'),
        (130,280,'#b0c8e8', 'Asthenosphere'),
    ],
    'ILQ44_05': [
        (0,  5,  '#a8d8a8', 'Illinois Basin\nsediments (~4 km)'),
        (5,  40, '#e8c49a', 'Crystalline\nbasement'),
        (40,100, '#d4b8b0', 'Resistive\nlithosphere'),
        (100,280,'#b0c8e8', 'Asthenosphere'),
    ],
    'GAX54_05': [
        (0,  5,  '#f4d9a0', 'Atlantic Coastal\nPlain / Piedmont'),
        (5,  40, '#e8c49a', 'Appalachian\ncrustal terranes'),
        (40,120, '#d4b8b0', 'Lithosphere\n(modified)'),
        (120,280,'#b0c8e8', 'Asthenosphere'),
    ],
    'MNE34_05': [
        (0,   5, '#f4d9a0', 'Thin Paleozoic\ncover'),
        (5,  45, '#f0e0c0', 'Archean / Penokean\ncrust'),
        (45,220, '#c8b8b8', 'Thick Archean\nlithospheric keel'),
        (220,280,'#b0c8e8', 'Asthenosphere'),
    ],
}

for col_idx, (sta, info) in enumerate(SELECTED.items()):
    ax   = axes[col_idx]
    rank = info['rank']
    col  = info['color']

    bay = load_bayesian(sta)

    # Pale geological layer shading (background)
    feats = geo_features.get(sta, [])
    for (z0, z1, fc, lbl) in feats:
        ax.axhspan(z0, z1, color=fc, alpha=0.35, zorder=0)
        ax.text(RHO_MAX - 0.05, (z0 + z1) / 2, lbl, fontsize=5.5,
                va='center', ha='right', color='#444444', zorder=1,
                style='italic')

    # Bayesian CI band
    ax.fill_betweenx(bay['z'], bay['p5'], bay['p95'],
                     color=col, alpha=0.22, zorder=2)
    # Bayesian mean
    ax.plot(bay['pmean'], bay['z'], color=col, lw=2.2, zorder=3)

    ax.set_xlim(RHO_MIN, RHO_MAX)
    ax.set_ylim(0, DEPTH_MAX)
    ax.invert_yaxis()
    ax.tick_params(labelsize=7.5)
    ax.set_xlabel('log₁₀ρ (Ω·m)', fontsize=8.5)
    if col_idx == 0:
        ax.set_ylabel('Depth (km)', fontsize=9)

    short = sta.replace('_05', '')
    nrms  = NRMS_BAY[sta]
    ax.set_title(f'({rank}) {short}\nNRMS={nrms:.3f}',
                 fontsize=10, fontweight='bold', color=col, pad=4)
    ax.text(0.03, 0.97, info['province'], transform=ax.transAxes,
            fontsize=6.5, va='top', ha='left', color=col,
            bbox=dict(fc='white', alpha=0.85, edgecolor=col,
                      boxstyle='round,pad=0.4', lw=0.7))

    # Reference lines
    ax.axvline(1.3, color='grey', lw=0.7, ls=':', alpha=0.7)   # conductor threshold
    ax.axhline(35, color='#888', lw=0.6, ls='--', alpha=0.5)   # ~Moho
    if col_idx == 4:
        ax.text(1.32, 37, 'Moho (~35 km)', fontsize=5, color='#666', va='top')

# Legend
handles_leg = [
    mpatches.Patch(color='grey', alpha=0.6, label='Geological layer (background)'),
    plt.Line2D([0],[0], color='grey', lw=2.5, label='Bayesian posterior mean (coloured by station)'),
    plt.Line2D([0],[0], color='grey', lw=7, alpha=0.3, label='Bayesian 90% CI band'),
    plt.Line2D([0],[0], color='#888', lw=0.8, ls='--', label='~Moho depth (35 km)'),
    plt.Line2D([0],[0], color='grey', lw=0.8, ls=':', label='Conductor threshold (log₁₀ρ = 1.3)'),
]
fig2.legend(handles=handles_leg, loc='lower center', ncol=5,
            fontsize=7.5, framealpha=0.92, bbox_to_anchor=(0.5, -0.04))

fig2.suptitle(
    'Top-5 Selected Stations — Bayesian 1-D Posterior Resistivity Profiles\n'
    'Shaded layers = inferred geological units  |  '
    'Coloured band = 90% posterior CI  |  Bold line = posterior mean',
    fontsize=11, fontweight='bold', y=1.01)

out2 = os.path.join(OUT, "station_selection_profiles.png")
fig2.savefig(out2, dpi=200, bbox_inches='tight')
plt.close(fig2)
print(f"Saved → {out2}")
print("Done.")
