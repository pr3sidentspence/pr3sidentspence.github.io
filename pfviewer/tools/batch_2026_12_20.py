#!/usr/bin/env python3
"""2026-12-20 (Mike):
  1. The 3-storey brick pair a6f361ca (one Goad polygon) is split into its two bays along the party wall: north = a6f361ca "Undertakers Rooms AND Offices" (uid kept, geometry via a
     one-part phase), south = new uid "Wholesale Fruit". Same halves as the two small buildings they replaced (tools/lot_fruit_undertaker_2026_12_20.py - run that first).
     Name photos for each bay by its own uid.
  2. Iroquois Hotel (4584eba5, bbb08fae): 1903 is when it ran as the Iroquois, not when it was built - construction dates stay, hover name 'Iroquois Hotel' from 1903, an
     'unknown earlier name' label before.
Run:  ~/.venvs/pfgis/bin/python tools/batch_2026_12_20.py"""
import json, os, uuid
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data'); TAG = 'tools/batch_2026_12_20.py'
LOT, N, S = 'a6f361ca-0480-4c9e-a012-6d07be73bd25', 'cc106eae-e34e-4699-96f9-b66e577d385c', '96736122-dc3c-4cb4-9dab-21f54a89415b'
SOUTH = str(uuid.uuid5(uuid.NAMESPACE_URL, 'pastforward:wholesale-fruit-main-st-south-bay-of-a6f361ca'))
hp = os.path.join(D, 'building_history.json'); HJ = json.load(open(hp)); H = HJ['buildings']
gN, gS = H[N]['phases'][1]['geometry'], H[S]['phases'][1]['geometry']          # the lot halves
H[LOT]['phases'] = [{'phase': "north bay: Undertakers' Rooms and Offices", 'name': 'Undertakers Rooms AND Offices', 'geometry': gN}]
n = 'Mike 2026-12-20: split along the party wall into two bays; the south bay is its own building (uid ' + SOUTH + ', Wholesale Fruit) so each takes its own facade photo (' + TAG + ').'
if n not in (H[LOT].get('notes') or ''): H[LOT]['notes'] = ((H[LOT].get('notes') or '') + ' ' + n).strip()
lot_set = H[LOT]['set']
ap = os.path.join(D, 'pastforward_2026_additions.geojson'); A = json.load(open(ap))
A['features'] = [f for f in A['features'] if f['properties'].get('source_file') != TAG]
A['features'].append({'type': 'Feature', 'geometry': gS, 'properties': {
    'uid': SOUTH, 'pf_uid': SOUTH, 'name': 'Wholesale Fruit', 'material': 'brick', 'floors': 3, 'cohort': 'manual', 'source_file': TAG,
    'born': lot_set['born'], 'born_basis': lot_set['born_basis'], 'date_precision': {'born': 'year'}, 'died': '1912-04-11', 'died_basis': 'replaced_by_later_building', 'replaced_by': '180 Market Avenue',
    'footprint_source': 'Goad 1906 lot a6f361ca split at the party line used for the two earlier buildings (Mike 2026-12-20)',
    'notes': 'South bay of the 3-storey pair (north bay = a6f361ca, Undertakers Rooms); the Goad 1906 sheet labels it Who. Fruit.'}})
json.dump(A, open(ap, 'w'), ensure_ascii=False)
IRO = {'4584eba5-52c1-4e69-8c8a-de8084560e67': 'Iroquois Hotel (2 floors)', 'bbb08fae-1d09-4be0-a5a7-142bf649252d': 'Iroquois Hotel (3 floors)'}
for u in IRO:
    e = H[u]; s = e.setdefault('set', {})
    s['names'] = [[None, 1903, 'Hotel (name before 1903 unknown)'], [1903, None, 'Iroquois Hotel']]
    n = "Mike 2026-12-20: ran as the Iroquois Hotel from 1903 (that is not the construction date, which is unchanged); the earlier name is unknown (" + TAG + ")."
    if n not in (e.get('notes') or ''): e['notes'] = ((e.get('notes') or '') + ' ' + n).strip()
json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False)
print('south bay', SOUTH, '; north bay', LOT[:8], '; Iroquois names set on', len(IRO))
