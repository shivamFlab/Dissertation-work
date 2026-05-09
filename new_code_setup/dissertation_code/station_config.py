"""
╔══════════════════════════════════════════════════════════════════════════════╗
║               THESIS STATION CONFIGURATION — SINGLE POINT OF TRUTH          ║
║  Edit SELECTED_STATIONS, then run:  python run_pipeline.py                   ║
║  Every figure, map, and comparison plot updates automatically.               ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

# ── THE ONLY LINE YOU NEED TO CHANGE ─────────────────────────────────────────
SELECTED_STATIONS = ['IAL37_05', 'IAJ39_05', 'ILQ44_05', 'GAX54_05']
# ─────────────────────────────────────────────────────────────────────────────

# Colors assigned by rank position (1st selected gets [0], 2nd gets [1], etc.)
RANK_COLORS = ['#e31a1c', '#ff7f00', '#33a02c', '#1f78b4', '#6a3d9a', '#b15928']

def get_selected_color(rank_idx):
    return RANK_COLORS[rank_idx % len(RANK_COLORS)]

# ── All 23 station coordinates (lat, lon) ────────────────────────────────────
ALL_STATIONS = {
    'CON27_05': (40.98, -102.55),
    'GAX54_05': (33.79, -82.61),
    'IAJ39_05': (43.33, -91.65),
    'IAL37_05': (42.01, -93.88),
    'IAN36_05': (40.79, -95.13),
    'ILN43_05': (40.61, -89.02),
    'ILQ44_05': (38.71, -88.76),
    'INQ46_05': (38.57, -87.05),
    'KSP29_05': (39.70, -101.04),
    'KSS31_05': (37.79, -99.77),
    'MNE34_05': (46.66, -95.14),
    'MOO38_05': (40.19, -93.48),
    'NDB26_05': (48.60, -102.27),
    'NDF28_05': (46.04, -100.75),
    'NEO34_05': (40.24, -96.89),
    'OKT29_05': (36.98, -101.46),
    'OKU32_05': (36.53, -99.13),
    'SDG31_05': (45.37, -98.23),
    'TXA38_05': (32.59, -95.36),
    'TXB30_05': (32.17, -101.24),
    'TXG39_05': (29.17, -95.32),
    'TXY33_05': (33.75, -98.95),
    'TXZ34_05': (33.24, -98.13),
}

# ── Per-station geological metadata ──────────────────────────────────────────
# province     : short tectonic province string for map label
# geo_story    : multi-line description for profile panel
# label_offset : (dx_deg, dy_deg) map annotation offset from station point
# geo_features : [(z0_km, z1_km, fill_color, label), ...] for profile shading
#                Set to [] to use the generic default (sediments/crust/litho/astheno)
STATION_META = {
    'IAL37_05': {
        'province': 'Iowa Horst / MCR axis',
        'geo_story': 'Midcontinent Rift axis\n(1.1 Ga basalts, thick lithosphere)',
        'label_offset': (1.5, 0.8),
        'geo_features': [
            (0,   10, '#f4d9a0', 'Phanerozoic\nsediments'),
            (10,  45, '#e8c49a', 'Proterozoic crust\n(MCR basalts)'),
            (45, 120, '#d4b8b0', 'Resistive\nlithosphere'),
            (120,280, '#b0c8e8', 'Asthenosphere\n(LAB zone)'),
        ],
    },
    'IAJ39_05': {
        'province': 'MCR eastern flank\n(Iowa–Minnesota border)',
        'geo_story': 'MCR flank — lateral rift\ngeometry & lithosphere thinning',
        'label_offset': (-3.5, 1.2),
        'geo_features': [
            (0,   8,  '#f4d9a0', 'Sediments'),
            (8,  50,  '#e8c49a', 'MCR flank\ncrust'),
            (50, 130, '#d4b8b0', 'Resistive\nlithosphere'),
            (130,280, '#b0c8e8', 'Asthenosphere'),
        ],
    },
    'ILQ44_05': {
        'province': 'S. Illinois Basin /\nNew Madrid Seismic Zone',
        'geo_story': 'Thick Paleozoic basin +\nReelfoot Rift (Cambrian) conductor',
        'label_offset': (1.5, -1.5),
        'geo_features': [
            (0,   5,  '#a8d8a8', 'Illinois Basin\nsediments (~4 km)'),
            (5,  40,  '#e8c49a', 'Crystalline\nbasement'),
            (40, 100, '#d4b8b0', 'Resistive\nlithosphere'),
            (100,280, '#b0c8e8', 'Asthenosphere'),
        ],
    },
    'GAX54_05': {
        'province': 'Piedmont / Appalachian\nterrane (Georgia)',
        'geo_story': 'Laurentian–Gondwanan\nsuture; Appalachian orogen',
        'label_offset': (1.8, 0.8),
        'geo_features': [
            (0,   5,  '#f4d9a0', 'Atlantic Coastal\nPlain / Piedmont'),
            (5,  40,  '#e8c49a', 'Appalachian\ncrustal terranes'),
            (40, 120, '#d4b8b0', 'Lithosphere\n(modified)'),
            (120,280, '#b0c8e8', 'Asthenosphere'),
        ],
    },
    'MNE34_05': {
        'province': 'Superior Craton margin\n(NW Minnesota)',
        'geo_story': 'Archean lithosphere —\nthick, cold, resistive keel',
        'label_offset': (-3.5, 0.5),
        'geo_features': [
            (0,   5,  '#f4d9a0', 'Thin Paleozoic\ncover'),
            (5,  45,  '#f0e0c0', 'Archean / Penokean\ncrust'),
            (45, 220, '#c8b8b8', 'Thick Archean\nlithospheric keel'),
            (220,280, '#b0c8e8', 'Asthenosphere'),
        ],
    },
    'CON27_05': {
        'province': 'Great Plains /\nColorado Plateau margin',
        'geo_story': 'Western Great Plains —\nthin crust, active tectonics',
        'label_offset': (-3.5, 0.5),
        'geo_features': [],
    },
    'OKU32_05': {
        'province': 'Anadarko Basin /\nSouthern Oklahoma',
        'geo_story': 'Southern Oklahoma Aulacogen —\nfailed rift, thick sediment fill',
        'label_offset': (1.5, -1.5),
        'geo_features': [],
    },
    'IAN36_05': {
        'province': 'Iowa / Nebraska border',
        'geo_story': 'Midcontinent platform —\nPaleozoic sedimentary cover',
        'label_offset': (1.5, -1.5),
        'geo_features': [],
    },
    'ILN43_05': {
        'province': 'Central Illinois',
        'geo_story': 'Illinois Basin margin —\nPaleozoic platform',
        'label_offset': (1.5, 0.8),
        'geo_features': [],
    },
    'INQ46_05': {
        'province': 'Indiana / Illinois border',
        'geo_story': 'Illinois Basin eastern flank',
        'label_offset': (1.5, 0.8),
        'geo_features': [],
    },
    'KSP29_05': {
        'province': 'Kansas / Nebraska',
        'geo_story': 'Great Plains — shallow\nPalaeozoic sediment cover',
        'label_offset': (-3.5, 0.5),
        'geo_features': [],
    },
    'KSS31_05': {
        'province': 'Central Kansas',
        'geo_story': 'Hugoton Embayment —\nPermian evaporites over Precambrian',
        'label_offset': (1.5, -1.5),
        'geo_features': [],
    },
    'MOO38_05': {
        'province': 'Missouri / Iowa border',
        'geo_story': 'Ozark Dome flank —\nOrdovician carbonate platform',
        'label_offset': (1.5, 0.8),
        'geo_features': [],
    },
    'NDB26_05': {
        'province': 'North Dakota',
        'geo_story': 'Williston Basin margin —\nthick Palaeozoic sediment',
        'label_offset': (1.5, 0.8),
        'geo_features': [],
    },
    'NDF28_05': {
        'province': 'North Dakota / South Dakota',
        'geo_story': 'Northern Great Plains —\nWilliston Basin periphery',
        'label_offset': (1.5, -1.5),
        'geo_features': [],
    },
    'NEO34_05': {
        'province': 'Nebraska',
        'geo_story': 'Great Plains — thin Phanerozoic\nover Trans-Hudson basement',
        'label_offset': (-3.5, 0.5),
        'geo_features': [],
    },
    'OKT29_05': {
        'province': 'Texas / Oklahoma Panhandle',
        'geo_story': 'Anadarko Basin periphery —\nPermian red beds over basement',
        'label_offset': (-3.5, 0.5),
        'geo_features': [],
    },
    'SDG31_05': {
        'province': 'South Dakota',
        'geo_story': 'Black Hills foreland —\nthin sediment over Archean craton',
        'label_offset': (1.5, 0.8),
        'geo_features': [],
    },
    'TXA38_05': {
        'province': 'East Texas Basin',
        'geo_story': 'Gulf Coast passive margin —\nMesozoic sediments over rifted crust',
        'label_offset': (1.5, 0.8),
        'geo_features': [],
    },
    'TXB30_05': {
        'province': 'West Texas / Permian Basin',
        'geo_story': 'Permian Basin — thick Permian\ncarbonates over Precambrian',
        'label_offset': (1.5, -1.5),
        'geo_features': [],
    },
    'TXG39_05': {
        'province': 'Gulf Coast / Houston Embayment',
        'geo_story': 'Gulf of Mexico passive margin —\nthick Cenozoic deltaic sediments',
        'label_offset': (1.5, 0.8),
        'geo_features': [],
    },
    'TXY33_05': {
        'province': 'North-Central Texas',
        'geo_story': 'Bend Arch-Fort Worth Basin —\nPalaeozoic platform',
        'label_offset': (-3.5, 0.5),
        'geo_features': [],
    },
    'TXZ34_05': {
        'province': 'North Texas',
        'geo_story': 'Wichita Uplift flank —\nPermian red beds and limestone',
        'label_offset': (1.5, 0.8),
        'geo_features': [],
    },
}

# ── Default geo_features used for any station not explicitly configured ───────
DEFAULT_GEO_FEATURES = [
    (0,   5,  '#f4d9a0', 'Sedimentary\ncover'),
    (5,  40,  '#e8c49a', 'Crystalline\ncrust'),
    (40, 130, '#d4b8b0', 'Lithospheric\nmantle'),
    (130,280, '#b0c8e8', 'Asthenosphere'),
]

def get_geo_features(station):
    meta = STATION_META.get(station, {})
    feats = meta.get('geo_features', [])
    return feats if feats else DEFAULT_GEO_FEATURES

def get_province(station):
    return STATION_META.get(station, {}).get('province', station.replace('_05', ''))

def get_geo_story(station):
    return STATION_META.get(station, {}).get('geo_story', 'No geological description\navailable')

def get_label_offset(station):
    return STATION_META.get(station, {}).get('label_offset', (1.5, 0.8))

def get_selected_dict():
    """Return ordered dict of selected stations with rank, color, and metadata."""
    return {
        sta: {
            'rank': i + 1,
            'province': get_province(sta),
            'geo_story': get_geo_story(sta),
            'color': get_selected_color(i),
        }
        for i, sta in enumerate(SELECTED_STATIONS)
    }
