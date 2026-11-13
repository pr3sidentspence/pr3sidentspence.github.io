#!/usr/bin/env python3
"""
verdicts.py — Mike's Planimetro review (2026-11-10) of ~/sandbox/review_1869_1880_1906.geojson (tools/review_ambiguous_1880.py),
as data. Ids are that file's `id`s (1–1544 McPhillips 1880 / Goad 1906 pieces of the ambiguous, base_addition and shrink match
groups; 1545–1568 Mike's Begg 1869 footprints). Run it to check them against the file:

    ~/.venvs/pfgis/bin/python tools/sources/review_2026_11_10/verdicts.py

Kinds:
  same     older ids → newer ids are one building (how: same / expanded / addition / merged / split / shrink / part)
  replaces newer ids replace the older ids they overlap ('all' = every older overlap; except = kept out of it)
  gone     ids gone before a year (1880 / 1906, or before another piece is born)
  new      newer ids not based on any older one (= replaces all)
  fix      geometry / name fixes, removals
  ask      open questions / research
Certainty: yes / likely / possibly / maybe, as Mike wrote it.
"""
V = [
    ('same', [624, 625], [626], 'merged', 'yes', ''),
    ('same', [613], [614], 'same', 'maybe', ''),
    ('same', [628], [629], 'expanded', 'likely', ''),
    ('new', [612], 'likely', 'replacing any 1880 overlaps'),
    ('gone', [1566], 1880, 'no evidence it survived into 1880'),
    ('gone', [597, 598, 599], 1906, 'no evidence they survived into 1906 (said twice)'),
    ('new', [601], 'likely', ''),
    ('replaces', [593, 594, 595, 596, 589], 'all', [], 'yes', 'Union Bank Tower and Leland Hotel: all 1880 overlaps demolished by 1906'),
    ('gone', [967, 968, 969], 1906, 'assume'),
    ('same', [925], [926], 'addition', 'yes', ''),
    ('same', [917], [918], 'same', 'likely', '"either same as or addition with 917"; later "917 -> 918"'),
    ('same', [909, 910], [911], 'merged', 'yes', 'said twice'),
    ('same', [912, 913, 914, 915], [916], 'merged', 'yes', 'settled 2026-11-10: -> 916 (not demolished)'),
    ('same', 'all', [907], 'merged', 'likely', 'settled 2026-11-10: a merging of all older overlaps'),
    ('replaces', [697], 'all', [], 'yes', ''),
    ('replaces', [888], 'all', [], 'yes', 'written 1568 (same footprint as 888); settled 2026-11-10: 888 replaces older'),
    ('ask', [1568], 'Begg #24, unnamed: maybe the 1880 pieces inside it as one; nothing to go on'),
    ('same', [688, 689, 690], [691], 'merged', 'maybe', ''),
    ('fix', [677], 'remove: a 1906 piece entirely inside 1906 678 (settled 2026-11-10: "677 just shouldn\'t exist")'),
    ('same', [676], [678], 'addition', 'yes', 'settled 2026-11-10: 676 + addition -> 678 (written 677)'),
    ('gone', [679], 1906, 'likely (settled 2026-11-10; the other reading was 679 + shrink -> 680-682)'),
    ('fix', [686], 'remove: a sliver on the property line'),
    ('same', [1010], [1011], 'expanded', 'likely', 'said twice'),
    ('same', [1544], [1541], 'same', 'maybe', 'which is older not checked'),
    ('same', [1539, 1540, 1542], [1543], 'merged', 'maybe', 'merging and expansion'),
    ('same', [1019], [1020, 1021], 'part', 'maybe', 'later "1019 + addition -> 1020"'),
    ('new', [1016], 'likely', 'said twice'),
    ('new', [1009], 'yes', 'said twice'),
    ('same', [999, 1000], [1001], 'addition', 'yes', '"999 -> 1001", later "999 + 1000 + addition -> 1001"'),
    ('same', [997], [998], 'same', 'yes', 'said twice'),
    ('same', [992], [996], 'shrink', 'likely', ''),
    ('same', [993], [995], 'addition', 'yes', ''),
    ('replaces', [989], 'all', [], 'yes', 'said twice'),
    ('same', [990], [991], 'addition', 'possibly', 'settled 2026-11-10: 990 + addition possibly -> 991'),
    ('replaces', [986], 'all', [], 'yes', 'said twice'),
    ('same', [1025], [1026], 'same', 'yes', ''),
    ('same', [1027], [1028], 'expanded', 'maybe', ''),
    ('replaces', [1031], [1029, 1030], [], 'yes', ''),
    ('same', [1022, 1023], [1024], 'merged', 'yes', ''),
    ('same', [1042], [1043], 'same', 'yes', ''),
    ('replaces', [1041], 'all', [], 'yes', ''),
    ('same', [1053, 1054], [1055], 'merged', 'likely', ''),
    ('same', [1056], [1059], 'same', 'likely', ''),
    ('same', [1057], [1058], 'same', 'possibly', ''),
    ('same', [1050], [1052], 'same', 'yes', 'or possibly both 1051 and 1052'),
    ('same', [1048], [1049], 'expanded', 'likely', '1048 likely the eastern rectangle of 1049'),
    ('same', [1044], [1045], 'same', 'yes', ''),
    ('same', [1046], [1047], 'same', 'yes', 'same, or 1047 has an addition'),
    ('fix', [1047], 'geometry: spike at the NW corner'),
    ('same', [1032], [1034], 'expanded', 'likely', '1032 likely the southern part of 1034'),
    ('gone', [1033], 1906, ''),
    ('same', [1314], [1315], 'expanded', 'yes', ''),
    ('same', [1311, 1312], [1313], 'merged', 'yes', ''),
    ('same', [630], [631, 632], 'same', 'possibly', '631 and/or 632'),
    ('same', [1556], [1537], 'same', 'likely', 'Begg → 1880'),
    ('same', [1537], [1538], 'same', 'possibly', ''),
    ('same', [1278], [1279], 'same', 'possibly', 'or 1278 AND 1281'),
    ('same', [1282], [1280], 'same', 'possibly', ''),
    ('replaces', [1290], 'all', [1281, 1282], 'likely', 'except possibly 1281 and 1282'),
    ('replaces', [1289], 'all', [], 'likely', ''),
    ('same', [1563], [633], 'same', 'likely', 'Drever\'s house, "now used as a convent" (Begg p2) -> 1880 Convent Chapel; Mike 2026-11-10: assume so, and 633\'s position is right (move the Begg piece there)'),
    ('same', [1450], [1451], 'same', 'yes', ''),
    ('replaces', [634], [633], [], 'yes', ''),
    ('ask', [1561], 'McDermott\'s house (Dawson Road overseers): earlier "possibly -> 633", but 633 is now Drever\'s house (1563)'),
    ('same', [1526], [1527, 1528], 'same', 'likely', '1527 and/or 1528'),
    ('same', [1522], [1523], 'same', 'yes', ''),
    ('same', [1524], [1525], 'same', 'yes', ''),
    ('replaces', [1521], 'all', [], 'yes', ''),
    ('same', [1533], [1534, 1532], 'same', 'likely', '"1534 is likely 1532 and/or 1533"'),
    ('same', [1230], [1231], 'same', 'yes', ''), ('same', [1228], [1229], 'same', 'yes', ''),
    ('same', [1226], [1227], 'same', 'yes', ''), ('same', [1224], [1225], 'same', 'yes', ''),
    ('same', [1220], [1221], 'same', 'yes', ''),
    ('same', [1222], [1223], 'part', 'possibly', 'south part of 1223'),
    ('same', [1214, 1216], [1219], 'merged', 'yes', ''),
    ('gone', [1215, 1217, 1218], 1906, 'likely'),
    ('gone', [1554], 1880, 'likely'),
    ('new', [1211], 'yes', ''),
    ('same', [1207, 1208, 1209], [1210], 'merged', 'possibly', 'merged and expanded; the storey difference makes Mike doubt it (and the 1880 storeys)'),
    ('same', [468, 469, 470], [471], 'merged', 'yes', ''),
    ('same', [1553], [449], 'same', 'likely', 'Post Office Block -> 1880 Commercial Hotel: Begg p15, Oct 1870 the post office moved from Bannatyne & Begg\'s store "into the building now occupied by the Commercial Hotel, on Post Office street" until 1876; MHS (Winnipeg\'s Post Offices): log, clapboarded, Lombard Ave east of the McArthur Block. Mike leaned -> 449 if the footprint is smaller'),
    ('same', [449], [451, 453], 'split', 'yes', ''),
    ('same', [1395], [1396], 'same', 'yes', ''),
    ('same', [466], [467], 'same', 'likely', ''),
    ('same', [456], [457], 'shrink', 'yes', 'shrunk, or the 1880 outline is inaccurate'),
    ('replaces', [452], [450], [], 'likely', ''),
    ('same', [1398], [1399], 'same', 'yes', ''),
    ('same', [1397], [1400], 'same', 'yes', 'written "1397 -> 400"; read as 1400 (same group)'),
    ('gone', [1552], '1873-12-03', 'Bannatyne\'s residence / Parliament Buildings: burned Wed 3 Dec 1873, "the first great fire in Winnipeg" (Begg p93)'),
    ('same', [473], [475], 'same', 'yes', ''), ('same', [472], [474], 'same', 'yes', ''),
    ('same', [1316], [1317, 1318], 'split', 'yes', ''),
    ('same', [518], [519], 'expanded', 'possibly', 'written 1519; settled 2026-11-10: 518 -> 519'),
    ('same', [1319], [1320], 'same', 'yes', ''), ('same', [1321], [1322], 'same', 'yes', ''),
    ('same', [1323], [1325], 'same', 'yes', ''), ('same', [1324], [1326], 'same', 'yes', ''),
    ('same', [528], [529, 530, 531], 'split', 'possibly', 'or drawn as one in 1880 inaccurately'),
    ('same', [532], [533], 'expanded', 'likely', ''),
    ('same', [525, 526], [527], 'merged', 'likely', ''),
    ('replaces', [541, 542], 'all', [], 'yes', ''),
    ('replaces', [1329], 'all', [], 'yes', ''),
    ('same', [1332], [1334], 'same', 'likely', ''),
    ('fix', [1332], "name: 'watces' → 'watches'"),
    ('gone', [1333], 1906, 'likely'),
    ('replaces', [1331], [1330], [], 'likely', ''),
    ('same', [1358, 1359], [1360, 1361], 'split', 'yes', 'settled 2026-11-10: hard to say which map is right, probably Goad; 1358 drawn too large by McPhillips, or shrank'),
    ('same', [1356], [1357], 'addition', 'yes', ''),
    ('replaces', [1355], 'all', [], 'likely', '"replaces older includes and 1352"'),
    ('same', [1345], [1347], 'shrink', 'yes', 'or a McPhillips error'),
    ('gone', [1346], 1906, ''),
    ('same', [1362], [1363], 'same', 'likely', ''),
    ('replaces', [1080, 1084, 1087], 'all', [], 'yes', ''),
    ('replaces', [1063, 1069, 1073], 'all', [], 'likely', ''),
    ('same', [1113], [1114], 'addition', 'yes', 'possible addition'),
    ('same', [1109], [1112], 'same', 'yes', ''),
    ('gone', [1110, 1111], '1112', 'likely gone before 1112 is born'),
    ('replaces', [1108], 'all', [], 'yes', ''),
    ('replaces', [1105], [1104], [], 'likely', ''),
    ('same', [1101, 1102], [1103], 'merged', 'yes', ''),
    ('same', [1099], [1100], 'addition', 'yes', 'possible addition'),
    ('same', [1093], [1095], 'same', 'likely', ''),
    ('same', [1094], [1096], 'addition', 'possibly', ''),
    ('same', [1097], [1098], 'same', 'yes', ''),
    ('same', [1088, 1089], [1090], 'merged', 'yes', ''),
    ('same', [1091], [1092], 'addition', 'likely', ''),
    ('same', [1372], [1373, 1374], 'addition', 'yes', 'the addition likely a mudroom / closed porch (or a greenhouse)'),
    ('fix', [1373], 'geometry: a spike'),
    ('replaces', [1388, 1389], 'all', [], 'yes', ''),
    ('replaces', [1391], 'all', [], 'yes', 'replaces an already replaced overlap'),
    ('replaces', [1343, 1344], 'all', [], 'yes', ''),
    ('replaces', [1371], 'all', [], 'yes', ''),
    ('same', [1140], [1141], 'same', 'yes', ''),
    ('same', 'all', [1146], 'addition', 'yes', 'older overlaps + additions'),
    ('replaces', [1150, 1156], 'all', [], 'yes', ''),
    ('replaces', [1171], 'all', [], 'yes', ''),
    ('same', [1162, 1163], [1164], 'addition', 'yes', ''),
    ('same', [1160], [1161], 'addition', 'likely', ''),
    ('same', [1165], [1166], 'addition', 'yes', ''),
    ('same', [1157, 1158], [1159], 'addition', 'yes', ''),
    ('same', [1115], [1116], 'addition', 'likely', ''),
    ('same', [1122], [1124], 'addition', 'yes', 'settled 2026-11-10: 1122 + addition -> 1124'),
    ('gone', [1123], 1906, 'demolished by, or not mapped in, 1906 (settled 2026-11-10)'),
    ('same', [1567], [1131, 1126, 1125, 1129], 'split', 'likely', 'most or all were part of Barber\'s store originally'),
    ('same', [1131], [1132], 'same', 'yes', ''), ('same', [1126], [1127], 'same', 'yes', ''),
    ('same', [1125], [1128], 'same', 'yes', ''), ('same', [1129], [1130], 'same', 'yes', ''),
    ('same', [1133], [1134], 'addition', 'yes', ''),
    ('replaces', [1139], 'all', [], 'yes', ''),
    ('same', [1117], [1119], 'same', 'yes', ''), ('same', [1120], [1121], 'same', 'yes', ''),
    ('same', [673], [675], 'same', 'possibly', ''),
    ('gone', [671], 1906, 'settled 2026-11-10: demolished before 1906 (written 1880; it is on the 1880 map)'),
    ('same', [672], [674], 'addition', 'possibly', ''),
    ('same', [1002], [1003], 'addition', 'yes', ''),
    ('same', [1017], [1018], 'addition', 'yes', ''),
    ('replaces', [877, 881, 897], 'all', [], 'yes', ''),
    ('same', [903], [908], 'same', 'possibly', ''),
    ('same', [923], [924], 'same', 'yes', ''),
    ('same', [920], [922], 'addition', 'yes', ''),
    ('gone', [921], 1906, 'probably not included (in 1906) and demolished before 1906'),
    ('replaces', [933], 'all', [], 'yes', ''),
    ('replaces', [942, 943], 'all', [], 'yes', ''),
    ('same', [944], [945], 'same', 'possibly', ''),
    ('fix', [945], 'geometry: a spike'),
    ('gone', [941], 1906, 'likely'),
    ('same', [951], [952], 'expanded', 'yes', 'possible expansion'),
    ('replaces', [950], 'all', [], 'maybe', 'Royal Oak Hotel; Mike: a coin flip, nothing found on the web — replaces 946-949 (stable, 3 DWGs)'),
    ('replaces', [957], [953, 954, 955, 956], [], 'yes', ''),
    ('same', [958], [959, 960, 961], 'split', 'likely', ''),
    ('replaces', [966], 'all', [], 'yes', ''),
    ('same', [869], [870], 'same', 'yes', ''),
    ('same', [863], [865], 'addition', 'yes', ''),
    ('replaces', [871], [864], [], 'yes', ''),
    ('same', [866, 867], [868], 'same', 'yes', '866 +/- 867'),
    ('replaces', [611], [605, 609, 610], [], 'yes', 'settled 2026-11-10: 611 replaces 605, 609, 610'),
    ('same', [602, 603, 604, 606, 607, 608], [612], 'merged', 'likely', 'Mike 2026-11-10: probably a merger of 602-608 excluding 605'),
    ('same', [615, 616], [617], 'expanded', 'yes', 'Ashdown: brick block Oct 1875, 3 storeys (Begg p126), expanded 1880, burned 12 Oct 1904 (McPhillips notes); MHS: rebuilt 2 storeys on the undamaged foundation, 4 more in 1905 = 6. McPhillips material wood is wrong (brick)'),
    ('same', [1565], [570], 'same', 'likely', 'W. H. Lyon\'s (Begg) -> 1880 W.H. Lyon\'s Wholesale Groceries; Mike 2026-11-10: 570\'s position is right (1565 sits mostly in Bannatyne Ave)'),
    ('same', [558, 559], [560], 'merged', 'possibly', ''),
    ('ask', [564], 'merge + addition of its 1880 pieces, or completely new; Mike 2026-11-10: "I don\'t think I can tell"'),
    ('replaces', [557], 'all', [], 'yes', ''),
    ('same', [543], [546, 547], 'addition', 'possibly', 'Mike 2026-11-10: 546 and 547 are 543 (Dufferin Hall) + addition'),
    ('gone', [544, 545], '547', 'demolished before 547 was built'),
    ('replaces', [579, 580, 583], 'all', [566, 568], 'yes', 'possibly excluding 566 and 568'),
    ('replaces', [569], 'all', [], 'likely', ''),
    ('replaces', [576], 'all', [], 'yes', ''),
    ('same', [570], [571, 572], 'split', 'likely', 'Mike 2026-11-10: 570 -> 571 + 572; 572 gained storeys'),
    ('same', [1546], [755, 765], 'same', 'likely', 'McKenny & Larsen\'s storehouse; White Saloon of McIntyre & McIvor from 1871 (Begg p50); Mike 2026-11-10: it is 755 (Stable) and 765 (Liquor store)'),
    ('replaces', ['McIvor'], 'all', [], 'yes', 'McIvor block replaces all older overlaps'),
    ('same', [1551], [458], 'same', 'likely', 'Begg -> 1880. Begg p8: the store "at present occupied by Stobart Eden & Co., China Hall, and H. L. Reynold\'s Liquor Store" (1879); Begg left the firm Nov 1871 (p45)'),
]

if __name__ == '__main__':
    import json, os
    HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', '..', '..', 'data')
    F = {f['properties']['id']: f['properties'] for f in json.load(open(os.path.expanduser('~/sandbox/review_1869_1880_1906.geojson')))['features']}
    real = {}   # pf_uid → the source's own material (the review file's material is the review colour)
    for f in json.load(open(os.path.join(DATA, 'mcphillips_1880.geojson')))['features']: real[f['properties'].get('pf_uid')] = f['properties'].get('material')
    H = json.load(open(os.path.join(DATA, 'building_history.json')))['buildings']
    for fn in ('goad_1906.geojson', 'pastforward_2026_assessment.geojson', 'pastforward_2026_additions.geojson', 'pastforward_2026_osm.geojson'):
        for f in json.load(open(os.path.join(DATA, fn)))['features']:
            p = f['properties']; u = p.get('pf_uid') or p.get('uid')
            real[u] = (H.get(u, {}).get('set') or {}).get('material', p.get('material'))
    for f in json.load(open(os.path.expanduser('~/sandbox/Ten_Years_in_Winnipeg.geojson')))['features']:
        import uuid; real[str(uuid.uuid5(uuid.NAMESPACE_URL, 'ten_years_in_winnipeg/%d' % f['properties']['id']))] = f['properties'].get('material')
    mat = lambda i: real.get(F[i]['pf_uid'])
    lab = lambda i: f"{i} {F[i]['_review_source']} {mat(i)} '{(F[i].get('name') or '—')[:38]}'"
    print('== same building, material changes ==')
    for v in V:
        if v[0] != 'same' or v[1] == 'all': continue
        a, b = v[1], v[2]
        ma, mb = {mat(i) for i in a}, {mat(i) for i in b}
        if ma != mb: print(f"  {' + '.join(lab(i) for i in a)}\n     -> {' + '.join(lab(i) for i in b)}   [{v[3]}, {v[4]}]")
    print('== odd ids ==')
    for v in V:
        if v[0] == 'same' and v[1] != 'all':
            for i in v[1]:
                for j in v[2]:
                    if F[i]['_review_source'] == F[j]['_review_source']: print('  same layer:', lab(i), '->', lab(j))
