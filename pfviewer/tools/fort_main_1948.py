"""fort_main_1948.py — two lost buildings on the Fort / Main / Assiniboine / Broadway block, south of the Manitoba Club
and Upper Fort Garry's gate (Mike, 2026-11-05, from a 1950s–60s aerial postcard; footprints drawn by him on a Google
satellite view, "foot prints are estimates"):

  - Grain Exchange Curling Club (1948–2011): vaulted-roof rink on the west half of the block, its north wall just south
    of the gate, with room for a parking lot inside the south end of the lot. Light concrete ends, dark roofing over
    the top and down the east and west sides.
  - Imperial Oil Building, later the Metro Corporation Building, 100 Main Street (1948 – c. 2005): small two-storey,
    flat roof, dark tan brick, on the east side of the block.

    ~/.venvs/pfgis/bin/python tools/fort_main_1948.py

Mike's screenshot is rotated (Fort and Main run up the image); it is fitted to the street centrelines
(data/wpg_roads_streetcar.geojson) by a similarity transform through two intersections: Fort × Assiniboine at pixel
FA, Main × Assiniboine at pixel MA (pixel positions read by eye). Written into data/pastforward_2026_additions.geojson
(its own features replaced on a re-run)."""
import os, json, math, uuid
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
TAG = 'tools/fort_main_1948.py'
FA, FA_LL = (498, 588), (-97.1352019, 49.8865020)   # pixel (x right, y down), lon/lat
MA, MA_LL = (905, 518), (-97.1338736, 49.8870113)
K = 111320 * math.cos(math.radians(FA_LL[1]))
w = lambda ll: ((ll[0] - FA_LL[0]) * K, (ll[1] - FA_LL[1]) * 111320)             # metres east, north of FA
a = (MA[0] - FA[0], -(MA[1] - FA[1])); b = w(MA_LL)
s = math.hypot(*b) / math.hypot(*a); th = math.atan2(b[1], b[0]) - math.atan2(a[1], a[0])
def ll(px):
    u, v = px[0] - FA[0], -(px[1] - FA[1])
    x, y = s * (u * math.cos(th) - v * math.sin(th)), s * (u * math.sin(th) + v * math.cos(th))
    return [round(FA_LL[0] + x / K, 7), round(FA_LL[1] + y / 111320, 7)]
rect = lambda x0, y0, x1, y1: [ll(p) for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0))]
print(f'{s:.3f} m/px, image rotated {math.degrees(th):.1f}° (north is that far anticlockwise of up)')

PIECES = [   # key, props, pixel rectangle
    ('rink', {'name': 'Grain Exchange Curling Club', 'material': 'concrete', 'floors': 0.6, 'roof_type': 'barrel', 'roof_height': 8,
              'wall_color': '#CFCAC0', 'roof_color': '#3B3936', 'chimney': False, 'born': '1948-10-01', 'died': '2011-06-01',
              'notes': 'Vaulted curling rink: light concrete end walls, dark roofing over the vault; low side walls.'},
     (577, 198, 663, 330)),   # west wall moved in a quarter of the width (Mike, 2026-11-05: "narrower, extending less far to the west by about 25%")
    ('imperial_oil', {'name': 'Imperial Oil Building (Metro Corporation Building)', 'address': '100 Main Street', 'material': 'brick',
                      'floors': 2, 'roof_type': 'flat', 'wall_color': '#9C8466', 'born': '1948-06-01', 'died': '2005-06-01',
                      'notes': 'Two storeys, flat roof, dark tan brick. Died c. 2005 (Mike).'},
     (733, 198, 790, 337)),
]
NS = uuid.UUID('2c7d5e90-1a4b-4f63-8e2d-5b9a0c3f7e14')
path = os.path.join(DATA, 'pastforward_2026_additions.geojson'); add = json.load(open(path))
add['features'] = [f for f in add['features'] if f['properties'].get('source_file') != TAG]
for key, extra, r in PIECES:
    uid = str(uuid.uuid5(NS, key)); ring = rect(*r)
    props = {'uid': uid, 'pf_uid': uid, 'cohort': 'manual', 'source_file': TAG, 'born_basis': 'documented (Mike)', 'died_basis': 'documented (Mike)',
             'date_precision': {'born': 'year', 'died': 'year'}, 'footprint_source': "Mike's estimate on a satellite view, fitted to Fort St / Main St / Assiniboine Ave",
             **extra}
    add['features'].append({'type': 'Feature', 'properties': props, 'geometry': {'type': 'Polygon', 'coordinates': [ring]}})
    print(f"  {extra['name']}: {(r[2]-r[0])*s:.0f} × {(r[3]-r[1])*s:.0f} m")
json.dump(add, open(path, 'w'), ensure_ascii=False)
print(len(PIECES), 'pieces written to', path)
