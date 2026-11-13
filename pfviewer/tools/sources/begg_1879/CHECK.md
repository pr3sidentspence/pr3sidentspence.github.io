# pfviewer vs. Begg & Nursey, *Ten Years in Winnipeg* (1879)

Checked 2026-11-09 against pfviewer's drawn buildings (assessment / additions / OSM / bridges, with building_history.json
applied) and config.js. Page numbers are Begg's printed pages; full facts in `facts.json` / `timeline.md`.
Nothing below has been changed in pfviewer yet.

The 1869 map (p1–2) is **relational, not to scale** — directions and distances don't map to reality, and the PDF's copy is a re-drawing of the original (Mike). Use it only for order and neighbours, not position.

## Conflicts — pfviewer says something Begg contradicts

| pfviewer | Begg | Suggested |
|---|---|---|
| **No. 4 Warehouse** (efd3cd88) built 1870 (Mike's guess; on an 1871 map) | Listed among 1872 building: "the large steamboat warehouse, near Fort Garry, by the Hudson's Bay Co." (p67) | Mike's maps beat a list of works; but 1872 may be the date. Decide. |
| No. 4 Warehouse moved **1878-06-01** (placeholder) | Placed with the **March 1878** events; "massive log structure 100 feet by 60", on "the brink of the river banks", feared spring floods; contractor J. B. Clarke (p182) | Move date → March 1878 (before break-up). Size 100×60 ft ≈ 30×18 m vs the digitized ~27×22 m. |
| **Red River Hall / McDermot's Row** (d9129c28) born **1869-01-01** | Red River Hall (in McDermott's row) held the services *before* Holy Trinity (1868) was built; Begg leased it after arriving in 1867 (pp7–9). Row "since burned" — the McDermott's Block fire, **early Jan 1875** (p109) ✓ died 1875-01-11 | Born ≤ 1867–68. |
| Red River Hall placed at lat 49.89682 | "immediately south of where the Merchant's Bank is today" (p7); the Merchants' Bank (1875) was at the "corner Post Office and Main" (p75); (the relational 1869 map also has it by the Main / Post Office Rd corner, east side) | pfviewer's Red River Hall is ~70 m **north** of the Merchants' Bank piece (5d40d22a, 49.89619). One of them is misplaced. |
| **Gable Hotel** (17caf3be) born 1880-08 ("present by 1880") | The Gable Hotel *is* the old **Red Saloon** (p204), on the 1869 map (#4, relational) and a ward-boundary landmark in 1873 | Born ≤ 1869. |
| **Golden Hotel** (5 pieces) born 1880-08 | "converted the old **Chinese laundry** on Portage Avenue into the 'Golden Hotel'" in 1879 (p218); Chinese laundries started ~Feb 1878 (p180) | Building ≤ 1878 (probably older — Mike thinks so too); named Golden Hotel from 1879. |
| **Holy Trinity, first church** addition born 1870-06-01 | Addition opened unfinished **17 Dec 1870**, completed by 1 Jan 1871 (pp19–20) | Born 1870-12-17. |
| Old Holy Trinity named "V.R. Warehouse" from 1875 | Abandoned 1875; converted to a **theatre** 1876–77, **"re-christened Dufferin Hall"** 4 Jan 1877 (pp138, 153) | names: church → (1876) theatre → (1877) Dufferin Hall → V.R. Warehouse (by 1880, McPhillips). |
| **Holy Trinity, second church** born 1875-06-01 | Contract let June 1875; **dedicated 12 Nov 1875**; 80×40 ft, 22 ft ceiling, chancel on the north side 36×18, vestry 18×9 (pp117, 129–130) | Born 1875-11-12 (born = finished). |
| **Fort Garry Grist Mill (HBC)** born 1880-08 | The HBC's "mammoth mill" (leased by McLane) **finished Oct 1876**: 57×37 ft, 60 ft to the peak; engine house 38×44 (p137) | Born 1876-10 for the original mill pieces. |
| **Post Office** (bd2f1560) born 1880-08 | New Post Office on Main St (on Bannatyne's gift lot) **occupied Aug 1876** (p149) | Born 1876-08. |
| **Dominion Lands Office / Customs** born 1880-08 | Custom House and Lands Office built **1874** (p105); customs moved in **Apr 1876** (p144) | Born 1874–76. |
| **Grand Central Hotel** born 1880-08 | Built about **1874** (p100) | Born ~1874. |
| **Knox Church at Donald/Ellice** (8 pieces) born 1888–1904, notes say "3rd Knox opened 1884" | Corner stone of "the present magnificent Presbyterian Church" **8 Aug 1878**, ~$21,200; its opening is among 1879 events (pp193, 225) | Born 1879; the 1884 in our notes looks wrong. |
| **Government House / Governor's Residence** (6bf3748b) 2 storeys throughout | "the Government added the **third story** to the Government House, Fort Garry" — summer **1873** (p85) | Phase: 3 storeys from 1873. |
| **Upper Fort Garry walls** all stand until 1881 | **28 May 1871** "a large portion of the wall ... just in front of where the present store is, tumbled over"; not rebuilt — the HBC store was re-fronted directly onto Main St (p32) | The wall section in front of the HBC store dies 1871-05-28. |
| **Assiniboine ferry** ends 1874-05-01 | "In 1876 the Red River **and Assiniboine ferries** were running on the 11th of November" (p140); Easter 1879 "the ferries prepared" on the Assiniboine (p215) | Extend (or a second Assiniboine ferry). |
| **St Boniface ferry** (scow) at the foot of Notre Dame 1860–1878 | Spring 1873: the Red River ferry was **at the mouth of the Assiniboine**, moved to the **foot of Notre Dame** later in 1873 (pp83, 89); a **steam ferry** (J. W. McLane) from summer **1875** (p117) | Position before 1873 at the Forks; steam ferry 1875–78 before the Adelaide (Adelaide June 1878 ✓). |

## Missing from pfviewer (Begg gives a date and enough place to draw it)

- **Point Douglas ferry**, established 27 June 1872 (p66).
- **Brown's Bridge** and the **creek across Main Street**: a rickety bridge "nearly opposite Arch. Wright's" in 1872, replaced by Brown's Bridge (1872), removed and the gully filled ~1875 (pp60, 69, 130). The City Hall (1875–76) was built in that creek bed just north of Wright's block, and the outlet sewer ran "down the gully past Brown & Rutherford's mill" (pp121, 142). pfviewer's Logan's Creek stops ~500 m east of Main — the western reach to and across Main is missing. Filling it caused the **April 1877 inundation** behind the city (p157).
- **Merchants' Bank** (Oct 1875, white brick faced with red stone, corner Post Office & Main) — pfviewer has a 7-storey later bank there from 1880; the McPhillips "Merchants Bank and DWG" piece is undrawn.
- **Hotel du Canada** (1875, Post Office St; Monchamp's hostelry on the same spot by 1870) — McPhillips pieces undrawn.
- **Court House** (1873, oak logs sided with pine, ~$40,000) and its wooden wing (1871) — not found by name.
- **Davis House** (Emmerling Hotel by 1869; enlarged 1872, 1874 "Blue Store" addition) — not found by name.
- **Stobart, Eden & Co. block** (Nov 1877, 100×33 ft white brick, 3 storeys front), **Temperance Hall** (Sept 1877, 32×72 ft, white brick veneer), **Fire Hall** (Jan 1878, white brick, 69 ft tower), **Victoria Rink** (Nov 1875), **City Hall market** (May 1877, 70×51 ft), **McMillan's Winnipeg City Mills** (1876, foot of Post Office St, 30×50×32 ft), **No. 6 warehouse** (1875, 125×35 ft, foot of Post Office St — a "[V.R.?] Warehouse [No. 6?]" piece exists at -97.13254, 49.89455 dated 1880), **Radiger & Erb distillery** (July 1878, Point Douglas river bank), **Manitoba College / Fonseca's building** (1872, Point Douglas).
- **Ashdown's 1871 store** (20×40 ft, 2 storeys, flat tin roof, Main St; moved north on its lot Jan 1875; his 1875 brick block 72×28 ft, 3 storeys).

## Agrees

- Knox (first) 1869 → moved to the rear 1879 ✓ (Begg: being built 1870, "lately abandoned and now used as a stable or storehouse"; it was also lengthened 18 ft in late 1872 — not modelled).
- Grace Church dedicated 17 Sept 1871 ✓ (enlarged 1877 — not modelled).
- City Hall 1876 ✓ (corner stone 17 Aug 1875).
- McDermott's Block fire Jan 1875 ✓ (Red River Hall died 1875-01-11).
- Adelaide steam ferry from June 1878 ✓.
- Holy Trinity first church 1868 ✓ (Begg: the only church in 1869–70).

## Steamboats / river (config, not buildings)

- Landings: Selkirk landed at the **foot of Post Office St** from 29 Apr 1871 (Bannatyne & Begg's levee and warehouse); in **1872 all boats landed at Fort Garry** (Kittson line); No. 6 warehouse at the foot of Post Office St from 1875.
- First-boat dates 1871–1878 (p184) and fleet lists (1872: Selkirk, International, Dakota; 1876: International, Minnesota, Dakota, Manitoba, Selkirk, Alpha, Cheyenne; 11 Canadian boats by 1878).
- The Assiniboine became steamboat-navigable: Prince Rupert regular trips 1877, Alpha to Portage May 1878, Marquette to Fort Ellice May 1879.

## Applied 2026-11-09 (Mike: "whenever 10 years predates a building compared to pfviewer trust 10 years")

- tools/begg_1879_dates.py: Red River Hall 1867; Gable Hotel 1869 (named Red Saloon until 1879); Golden Hotel pieces 1878
  (Chinese laundry until 1879); HBC grist mill pieces Oct 1876; Post Office Aug 1876; Lands Office 1874; Custom House (guessed
  piece e22a4b83) Apr 1876; Grand Central 1874; Knox Church (Donald St site) 1879; angled fence pieces 28 May 1871.
- tools/ufg_walls.py: Original NE wall falls 28 May 1871 (died_by collapse — gone in a day); the angled fence from then.
- tools/hbc_warehouse4.py + config steamboats.dockBefore: No. 4 Warehouse move 15 March 1878 (month from Begg p182).
- tools/portage_garry_1880.py: Holy Trinity addition 17 Dec 1870; second church 12 Nov 1875; old church names
  church → empty → theatre (1876) → Dufferin Hall (1877) → V.R. Warehouse (1879.5, a guess).
- Not applied (Begg later than pfviewer, or a choice): No. 4 Warehouse built 1872 vs 1870; Government House third storey 1873;
  Red River Hall position vs the Merchants' Bank; ferries; Brown's Creek crossing of Main (pfviewer to 1895 with an automatic
  bridge; Begg: Brown's Bridge 1872, gully filled ~1875, City Hall built in the creek bed 1875).
- 2026-11-09 (later): No. 4 Warehouse born 1872 (Begg p67; Mike: the 1871 map was likely aspirational); Steamboat Landing
  from 1 May 1872 (p64: all boats landed at Fort Garry from 10 May 1872). Ferries (config.js): the St Boniface scow at the
  mouth of the Assiniboine until Aug 1873, then the foot of Notre Dame; McLane's steam ferry Jul 1875 – Jun 1878; Point Douglas
  ferry 27 Jun 1872 – 1881 (on the Louise Bridge line); the Assiniboine ferry runs on to 1881 beside the pontoon bridge.
  Positions of the two new crossings are guesses. Government House third storey (p85) and Red River Hall position: waiting on Mike.
- 2026-11-10: Mike's Planimetro review of the 1869/1880/1906 match groups applied (tools/review_2026_11_10.py, verdicts in
  tools/sources/review_2026_11_10/verdicts.py): yes/likely verdicts only. 358 1880 / Begg pieces now drawn on their own,
  151 1906 pieces re-dated into 1880–1906 (procedural, after the survey). Begg links: Post Office Block → Commercial Hotel
  (449; Begg p15, MHS), Drever's house → Convent Chapel (633), W. H. Lyon's → 570, Barber's store → 1125/1126/1129/1131,
  Bannatyne & Begg's → 458, McKenny & Larsen's storehouse → 755/765, McDermott's Mill → 1537. Ashdown 617: Oct 1875,
  3 storeys before the 1904 fire (Begg p126, MHS). Left: 564, 950 (coin flip), 1561, 1568 and the possibly/maybe verdicts.
