#!/usr/bin/env python3
"""Parks and mown grass from OSM → data/green.png + data/green.json, a year-coded mask the terrain shader turns into lawn
(Mike, 2026-10-26: "can we get the greenspaces from OSM like we got the sidewalks and parking lots?").

Areas: leisure=park / dog_park / pitch / recreation_ground / common, landuse=grass / recreation_ground / village_green,
less any natural=water / wood, landuse=forest inside them (meadows are left to the prairie ground). Each area's year:
  - NAME_YEARS (hand, by OSM name);
  - pfviewer buildings that stood on it (>= COVER of their area) and have gone: the year after the last went;
  - else the median born year of the buildings within NEAR_M (pfviewer's own and the outer-city tiles) — a park comes
    with its neighbourhood, not before MIN_YEAR;
  - nothing near: FALLBACK_YEAR (a guess).
Raster: CELL m (coarser if the box would pass MAX_PX), byte = year - 1800 (0 = none); where areas overlap, the earliest.
The viewer (CONFIG.green, groundMat) blends it with a bilinear 4-texel test so edges don't step.

    ~/.venvs/pfgis/bin/python tools/osm_green.py [~/gisdata/osm/feat/wpg_features.json]
ODbL — © OpenStreetMap contributors."""
import sys, os, json, math, glob
from collections import Counter
import numpy as np
from shapely import STRtree
from shapely.geometry import shape, Polygon, MultiPolygon
from shapely.ops import unary_union
from shapely import transform as sh_transform
from rasterio.features import rasterize
from rasterio.transform import from_origin
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/gisdata/osm/feat/wpg_features.json')
C_LON, C_LAT = -97.135515, 49.895396
MLON = 111320*math.cos(math.radians(C_LAT)); MLAT = 111320
to_m = lambda g: sh_transform(g, lambda c: np.column_stack([(c[:, 0]-C_LON)*MLON, (c[:, 1]-C_LAT)*MLAT]))
CELL, MAX_PX, COVER, NEAR_M, MIN_YEAR, FALLBACK_YEAR, MIN_AREA = 5, 8192, 0.3, 200, 1880, 1960, 150
NAME_YEARS = {'Assiniboine Park': 1904, 'Kildonan Park': 1909}   # opened (from memory — check)
GREEN = {('leisure', 'park'), ('leisure', 'dog_park'), ('leisure', 'pitch'), ('leisure', 'recreation_ground'), ('leisure', 'common'),
         ('landuse', 'grass'), ('landuse', 'recreation_ground'), ('landuse', 'village_green')}
NOT = {('natural', 'water'), ('natural', 'wood'), ('landuse', 'forest'), ('landuse', 'basin')}
OLD_FILES = ['pastforward_2026_assessment.geojson', 'pastforward_2026_osm.geojson', 'pastforward_2026_mcphillips1910.geojson',
             'pastforward_2026_stb1880.geojson', 'pastforward_2026_legislature_osm.geojson', 'pastforward_2026_additions.geojson']

def geom(a):
    ps = []
    for poly in a['polys']:
        try: ps.append(Polygon(poly[0], poly[1:]))
        except Exception: pass
    return to_m(unary_union(ps).buffer(0)) if ps else None

# buildings: (geometry in m, born, died)
geoms, borns, dieds = [], [], []
hist = json.load(open(os.path.join(DATA, 'building_history.json'))).get('buildings', {})
for fn in OLD_FILES:
    p = os.path.join(DATA, fn)
    if not os.path.exists(p): continue
    for f in json.load(open(p))['features']:
        pr = f['properties']; g = f.get('geometry')
        if not g or g['type'] not in ('Polygon', 'MultiPolygon') or not pr.get('born'): continue
        s = (hist.get(pr.get('pf_uid')) or {}).get('set') or {}
        if (hist.get(pr.get('pf_uid')) or {}).get('remove'): continue
        died = s.get('died', pr.get('died'))
        try: gm = to_m(shape(g)).buffer(0)
        except Exception: continue
        if gm.is_empty: continue
        geoms.append(gm); borns.append(int(str(s.get('born') or pr['born'])[:4])); dieds.append(int(str(died)[:4]) if died else None)
T = os.path.join(DATA, 'tiles', 'b')
for fn in glob.glob(os.path.join(T, '*_*.json')):
    J = json.load(open(fn)); ox, oz = J['o']
    for b in J['b']:
        ring = [(ox + b[8+2*i]/10, -(oz + b[9+2*i]/10)) for i in range((len(b)-8)//2)]
        if len(ring) < 3: continue
        g = Polygon(ring).buffer(0)
        if not g.is_empty: geoms.append(g); borns.append(int(b[0])); dieds.append(int(b[1]) or None)
tree = STRtree(geoms)
print(len(geoms), 'buildings')

areas = json.load(open(SRC))['areas']
holes = [g for a in areas if any((k, a['t'].get(k)) in NOT for k in ('natural', 'landuse')) for g in [geom(a)] if g is not None and not g.is_empty]
htree = STRtree(holes)
out, stats = [], Counter()
for a in areas:
    t = a['t']
    if not any((k, t.get(k)) in GREEN for k in ('leisure', 'landuse')): continue
    g = geom(a)
    if g is None or g.is_empty or g.area < MIN_AREA: continue
    cut = [holes[i] for i in htree.query(g) if holes[i].intersects(g) and holes[i].area < g.area*0.999]
    if cut: g = g.difference(unary_union(cut)).buffer(0)
    if g.is_empty or g.area < MIN_AREA: continue
    name = t.get('name')
    if name in NAME_YEARS: y, basis = NAME_YEARS[name], 'name'
    else:
        gone, near = [], []
        for i in tree.query(g.buffer(NEAR_M)):
            b = geoms[i]
            if b.intersects(g) and b.intersection(g).area >= COVER*b.area:
                if dieds[i]: gone.append(dieds[i])
                continue
            if dieds[i] is None and b.distance(g) <= NEAR_M: near.append(borns[i])
        if near: y, basis = max(MIN_YEAR, int(np.median(near))), 'neighbours'
        else: y, basis = FALLBACK_YEAR, 'guess'
        if gone and max(gone) + 1 > y: y, basis = max(gone) + 1, 'after_demolition'
    stats[basis] += 1
    out.append((g, min(2050, y), name))
print(len(out), 'green areas', dict(stats), f'{sum(g.area for g, *_ in out)/1e6:.1f} km²')

x0, y0, x1, y1 = unary_union([g.envelope for g, *_ in out]).bounds
cell = max(CELL, (x1 - x0)/MAX_PX, (y1 - y0)/MAX_PX)
W, H = math.ceil((x1 - x0)/cell), math.ceil((y1 - y0)/cell)
out.sort(key=lambda o: -o[1])   # later burns over earlier: the earliest year wins where areas overlap
img = rasterize([(g, y - 1800) for g, y, _ in out], out_shape=(H, W), transform=from_origin(x0, y1, cell, cell), fill=0, dtype='uint8', all_touched=False)
Image.fromarray(img, mode='L').save(os.path.join(DATA, 'green.png'), optimize=True)
json.dump({'note': __doc__.split('\n\n')[0], 'attribution': '© OpenStreetMap contributors (ODbL)', 'image': 'green.png',
           'box': [round(x0, 2), round(-y1, 2), round(x0 + W*cell, 2), round(-y1 + H*cell, 2)], 'cell': cell, 'w': W, 'h': H,
           'years': dict(sorted(Counter(y for _, y, _ in out).items()))}, open(os.path.join(DATA, 'green.json'), 'w'), separators=(',', ':'))
print(f'{W}×{H} at {cell:.2f} m → data/green.png ({os.path.getsize(os.path.join(DATA, "green.png"))/1e6:.2f} MB), {int((img > 0).sum()*cell*cell/1e6*10)/10} km² painted')
