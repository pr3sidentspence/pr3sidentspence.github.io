#!/usr/bin/env python3
"""osm_fences.py — OSM barrier=fence ways into the city fence tiles (data/tiles/f), for a trial area first.

    ~/.venvs/pfgis/bin/python tools/osm_fences.py [LON LAT RADIUS_M]      (default: Broadway & Maryland, 500 m)

Mike, 2026-11-20: "maybe just do a small portion to start to see how it is." OSM has ~6,200 fence ways in the Winnipeg area
(779 km) from ~/gisdata/osm/manitoba-latest.osm.pbf; 92% have no fence_type and none has a date.
  - type: chain_link / wire / unspecified → 'chainlink'; wood → 'wood'; metal / railing / bars / post_and_rail → 'chainlink'
    (the viewer has only those two looks). The unspecified → chain link choice is a GUESS.
  - born: BORN_YEAR for all (a GUESS — OSM has no dates); died 0 (standing).
  - each way is cut into segments (the viewer draws one strip per segment, draped on the ground).
  - written as an 8th element (1 = from OSM) on records in data/tiles/f/*.json, so a rerun replaces only its own pieces.
    tools/parcel_fences.py rewrites those tiles from scratch — rerun this after it.
Fences © OpenStreetMap contributors."""
import sys, os, json, math
from collections import defaultdict
import osmium
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'data', 'tiles', 'f')
PBF = os.path.expanduser('~/gisdata/osm/manitoba-latest.osm.pbf')
C_LON, C_LAT = -97.135515, 49.895396; MLON = 111320*math.cos(math.radians(C_LAT)); MLAT = 111320
TILE_M, BORN_YEAR, MIN_SEG_M = 1000, 1970, 0.8
lon0, lat0, R = (float(v) for v in sys.argv[1:4]) if len(sys.argv) > 3 else (-97.16068, 49.88583, 500.0)   # Broadway & Maryland (intersection in wpg_roads)
xz = lambda lo, la: ((lo-C_LON)*MLON, -(la-C_LAT)*MLAT)
cx, cz = xz(lon0, lat0)
TYPE = {'wood': 1}   # everything else chainlink (0)
tiles = defaultdict(list); stats = defaultdict(int)
class H(osmium.SimpleHandler):
    def way(self, w):
        t = w.tags
        if t.get('barrier') != 'fence' or t.get('building') or t.get('highway'): return
        try: pts = [xz(n.lon, n.lat) for n in w.nodes]
        except Exception: return
        if len(pts) < 2 or math.hypot(pts[0][0]-cx, pts[0][1]-cz) > R+200: return
        typ = TYPE.get(t.get('fence_type') or t.get('material'), 0); stats['ways'] += 1
        for a, b in zip(pts, pts[1:]):
            mx, mz = (a[0]+b[0])/2, (a[1]+b[1])/2
            if math.hypot(mx-cx, mz-cz) > R or math.hypot(b[0]-a[0], b[1]-a[1]) < MIN_SEG_M: continue
            tx, tz = math.floor(mx/TILE_M), math.floor(mz/TILE_M); ox, oz = tx*TILE_M, tz*TILE_M
            tiles[(tx, tz)].append([BORN_YEAR, typ, round((a[0]-ox)*10), round((a[1]-oz)*10), round((b[0]-ox)*10), round((b[1]-oz)*10), 0, 1])
            stats['segments'] += 1; stats['m_' + ('wood' if typ else 'chain')] += math.hypot(b[0]-a[0], b[1]-a[1])
H().apply_file(PBF, locations=True)
ip = os.path.join(OUT, 'index.json'); I = json.load(open(ip))
for key in set(I['tiles']) | {f'{tx},{tz}' for tx, tz in tiles}:
    tx, tz = map(int, key.split(',')); fp = os.path.join(OUT, f'{tx}_{tz}.json')
    J = json.load(open(fp)) if os.path.exists(fp) else {'o': [tx*TILE_M, tz*TILE_M], 'f': []}
    mine = tiles.get((tx, tz), [])
    if not mine and not any(len(r) > 7 for r in J['f']): continue
    J['f'] = [r for r in J['f'] if len(r) < 8] + mine
    json.dump(J, open(fp, 'w'), separators=(',', ':')); I['tiles'][key] = len(J['f'])
I['osm_fences'] = {'tool': 'tools/osm_fences.py', 'centre': [lon0, lat0], 'radiusM': R, 'bornYear': BORN_YEAR}
I['attribution'] = I['attribution'].split(';')[0] + '; houses and fences © OpenStreetMap contributors'
json.dump(I, open(ip, 'w'), separators=(',', ':'))
print({k: round(v) for k, v in stats.items()})
