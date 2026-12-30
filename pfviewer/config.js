// ═══════════════════════════════════════════════════════════════════════
// PastForward 3D — CONFIG
//
// Every value a non-coder is likely to want to tweak lives in this file.
// index.html imports this as `CONFIG` and reads from it at startup — you
// do NOT need to touch index.html to change a colour, a sound volume, a
// fog density, how many streetcars run, etc. Just edit a number or a hex
// colour below, save, and reload the page in your browser.
//
// Colours are written as 0xRRGGBB (hex). If you're not familiar with hex
// colour codes, any "colour picker" website (search "hex color picker")
// will let you click a colour and copy the code — just keep the 0x prefix
// already on each line and replace the 6 digits after it.
//
// This file must be served over a local web server (the same way you
// already run index.html) — opening it directly as a file:// URL will not
// work, the same restriction that already applies to index.html.
// ═══════════════════════════════════════════════════════════════════════

// Sound-hook presets for CONFIG.audio.sfx: distance behaviour by kind of sound (from the sound wiring map).
// _sfx(preset, 'file-name', {overrides}) → { path, refDistance, rolloffPower, maxDistance, …overrides }
const _SFX_CLASS = {
  vehicle: { refDistance: 16, rolloffPower: 1.7, maxDistance: 450 },    // engines, wheels, hooves
  foley:   { refDistance: 8,  rolloffPower: 2.5, maxDistance: 180 },    // hammers, splashes, domestic
  signal:  { refDistance: 45, rolloffPower: 1.3, maxDistance: 2500 },   // whistles, bells, sirens, thunder
  crowd:   { refDistance: 30, rolloffPower: 1.7, maxDistance: 750 },    // bands, crowds, fires
  insect:  { refDistance: 3,  rolloffPower: 3,   maxDistance: 40 },
  step:    { refDistance: 4,  rolloffPower: 3,   maxDistance: 40 },     // the walker's own footsteps
  bed:     {},                                                          // non-positional ambience
};
const _sfx = (cls, file, o = {}) => ({ path: `./sounds/${file}.mp3`, ..._SFX_CLASS[cls], ...o });

export const CONFIG = {
  dataVersion: '2026-12-28b',   // cache-buster for data files; bump when anything in data/ changes (or add ?fresh to the URL)

  // ── Data files ──────────────────────────────────────────────────────
  // GeoJSON layers loaded automatically on startup. Add/remove/rename
  // entries to change what loads — paths are relative to index.html.
  dataFiles: {
    autoload: [
      './data/pastforward_2026_assessment.geojson',  // growth master + assessment/heritage dates (matching/merge_assessment.py) — no OSM data
      './data/pastforward_2026_osm.geojson',         // new pre-1907 buildings with OSM footprints — ODbL, kept as a separate database
      './data/pastforward_2026_ufg_walls.geojson',        // Upper Fort Garry: the NE-wall gap + the angled fence that replaced it (tools/ufg_walls.py)
      './data/pastforward_2026_fort_douglas.geojson',    // Fort Douglas (1813-1826/52): PLACEHOLDER footprints (tools/fort_douglas.py)
      './data/pastforward_2026_mcphillips1910.geojson',   // 1910 McPhillips map outside the Goad sheets (Mike's digitization; tools/mcphillips1910_ingest.py)
      './data/pastforward_2026_stb1880.geojson',          // St Boniface buildings from the 1880 bird's-eye view (tools/stb1880_ingest.py; deduped against the master)
      './data/pastforward_2026_stockyards.geojson',       // Union Stockyards (1913–1988) + packing plants, reconstructed (tools/stockyards.py)
      './data/pastforward_2026_ogilvie_stack.geojson',    // Ogilvie Flour Mill smoke stack 1897–2005 (Mike's digitization; demolished by implosion — fire animation, fire_days)
      './data/pastforward_2026_bridges.geojson',          // generated bridge succession per crossing (City chronology + MHS)
      './data/pastforward_2026_seine_bridges.geojson',    // timber bridges over the Seine at Provencher, the railway and Marion (tools/seine_bridges.py)
      './data/pastforward_2026_legislature_osm.geojson',   // Legislative Building + dome, Government House, outbuildings, drives/paths — OSM (ODbL)
      './data/pastforward_2026_additions.geojson',        // later additions drawn from Mike's site sketches (Holy Trinity's 1960s/70s wings)
      // './data/pastforward_2026.geojson',  // dated growth master without assessment data (no OSM) — swap back by un-commenting
      './data/early_creeks.geojson',                 // creeks of 1874 traced from Graham (1984) Fig. 1 — tools/early_creeks.py
      './data/wpg_rivers.geojson',
      './data/wpg_roads_streetcar.geojson',
      './data/wpg_rails_1906.geojson',
    ],
    // Snapshot layers NOT loaded at start (memory — phones lose the WebGL
    // context). Offered as "+ 1880" / "+ 1906" in the advanced (Ctrl+A) layer bar.
    optionalLayers: [
      { label: '1880', file: './data/mcphillips_1880.geojson' },   // ground-truth "as digitized" 1880 view
      { label: '1906', file: './data/goad_1906.geojson' },         // ground-truth "as digitized" 1906 view
    ],
    facadeConfig: './data/facades.json',
    // Per-building phase overrides (storey additions, fires…) keyed by uid — see applyBuildingHistory
    buildingHistory: './data/building_history.json',
    // Born/died per rail feature (tools/date_rails.py) — rails and trains appear when their line was built
    railHistory: './data/rail_history.json',
    facadeImageDir: './images/',
    // Building-material stems that get an auto-loaded bump/texture map
    // (looked for at `./data/bump_<stem>.png`).
    bumpFallbackDir: './images',   // wall bump maps are also looked for here (null = only ./data/)
    bumpMapStems: ['brick', 'roofpeak', 'roofgravel', 'wood', 'stone', 'log', 'iron', 'concrete', 'lumber'],
  },

  // ── Start behaviour ─────────────────────────────────────────────────
  start: {
    // Time of day at load, 0..1 spans 04:00–22:00 (0.42 ≈ 11:34am).
    timeOfDay: 0.42,
    // Start in winter (snow) mode?
    winterMode: false,
    layer: 'pastforward',   // layer shown on load: 'pastforward' | '1906' | '1880' | 'all' | 'combined' (falls back if not loaded)
    // Initial camera position and look-at target, in world metres.
    // (World X=east, Y=up, Z=south — see coordinate-system note in index.html.)
    // Default: over St Boniface, looking northwest across the Forks
    // (Red–Assiniboine confluence ≈ world 453, 1038) toward downtown.
    cameraPosition: { x: 830, y: 330, z: 1415 },
    cameraLookAt:   { x: 453, y: 0,   z: 1038 },
  },

  // ── Building material colours ──────────────────────────────────────
  // Base colour + specular "shininess" (0=matte, 100=very glossy) per
  // material type. `label` is what's shown in the on-screen legend.
  materials: {
    brick:           { color: 0xC0604A, label: 'Brick',            shininess: 20 },
    brick_veneer:    { color: 0xC07858, label: 'Brick Veneer',     shininess: 18 },
    wood:            { color: 0xCFA840, label: 'Wood / Frame',     shininess: 6  },
    wood_industrial: { color: 0x687888, label: 'Wood / Industrial',shininess: 8  },
    iron:            { color: 0x687888, label: 'Iron / Metal',     shininess: 45 },
    stone:           { color: 0xE8DFC8, label: 'Stone',            shininess: 55 },
    blue:            { color: 0x3A6898, label: 'Railway Siding',   shininess: 35 },
    concrete:        { color: 0x989890, label: 'Concrete',         shininess: 18 },
    unknown:         { color: 0x808078, label: 'Unknown',          shininess: 5  },
    log:             { color: 0x807040, label: 'Log',              shininess: 4  },
    lumber:          { color: 0xC0A040, label: 'Stacked Lumber',   shininess: 6  },
  },

  // Per-material colour *palettes* — small random variation pools so not
  // every brick building is the exact same red. Each entry is [base, alt]
  // or a [min,max] range depending on material; see index.html comments
  // near "BRICK_PALETTES" etc. if you want to understand how these are
  // consumed. Safe to add/remove/edit entries.
  palettes: {
    // Named wall colours a building can be given by hand with a `wall_color`
    // property (in data/building_history.json → `set`). A building's
    // wall_color may also be a hex string like "#A0452E".
    named: {
      darkRed:   0xA03828,
      red:       0xB84A34,
      orangeRed: 0xC86444,
      buff:      0xCCA848,   // yellow/buff brick
      cream:     0xD8C890,   // pale cream brick
      tyndall:   0xD2C49A,   // Tyndall limestone
      sandstone: 0x9C5A40,   // red sandstone
      grey:      0x8C8880,   // grey stone / painted brick
      slate:     0x4A5058,   // slate roofing (default for dome/bell/conical roofs)
      copper:    0x5E9C86,   // weathered (verdigris) copper
      newCopper: 0xB0683C,   // fresh copper
    },
    // Each [lo,hi] pair is a colour range a building of this material is
    // randomly lerped within. `weights` are cumulative percentages (must
    // end at 100) controlling how common each pair is — e.g. brick's first
    // entry (dark red) is picked for the first 35% of buildings.
    brick: {
      pairs: [
        [0x9A3020, 0xC05838],  // dark red
        [0xB84030, 0xCC5840],  // mid red
        [0xC86040, 0xD87050],  // orange-red
        [0xC8A030, 0xD8B850],  // yellow/buff brick
        [0xD4C070, 0xE0CF90],  // pale limestone-yellow
      ],
      weights: [35, 60, 70, 90, 100],
    },
    woodComm: {
      pairs: [
        [0xC49A30, 0xD4AA40],  // ochre (most common Victorian exterior)
        [0x6A7A50, 0x7A8A60],  // sage green
        [0xCDC0A0, 0xDDD0B0],  // cream/buff
        [0x8B3020, 0xA04030],  // barn red
        [0x3A5A30, 0x4A6A40],  // dark green
        [0x8090A0, 0x909AB0],  // French grey (later fashion)
        [0xA89070, 0xBEA888],  // raw/weathered wood (small buildings)
      ],
      weights: [20, 35, 50, 60, 72, 82, 100],
    },
    ironIndustrial: {
      pairs: [
        [0x707870, 0x909890], [0x806858, 0x907060], [0xA07050, 0x985840], [0xD0D4D0, 0xE0E4E0],
      ],
      weights: [40, 65, 85, 100],
    },
    stone:    { min: 0xDDD0B0, max: 0xF0E8D0 },
    log:      { min: 0x80603A, max: 0x987858 },
    lumber:   { fresh: 0xC8A840, aged: 0xA09070 },
    concrete: { min: 0x888880, max: 0xA0A098 },
    unknown:  { min: 0x787068, max: 0x908880 },
  },

  // ── Sky / scene colours & atmosphere ───────────────────────────────
  scene: {
    // Registration offset for building/road data relative to river GeoJSON + LiDAR DEM.
    // Positive offsetX = shift buildings east (metres); positive offsetZ = shift south.
    // Set to 0 to establish baseline — adjust once misalignment is measured.
    buildingOffsetX:   0,
    buildingOffsetZ:   0,
    // DEM terrain offset — shifts the terrain mesh in world space (no reprocessing needed).
    // Positive terrainOffsetZ = shift terrain south; negative = shift north.
    terrainOffsetX:   -29.0,   // −29.0 E / +19.6 S = 35 m along bearing 236° from the old (0, −5): terrain was 35 m too far WSW of the map data
    terrainOffsetZ:   14.6,
    // DEM terrain rotation — rotates the terrain mesh around a geographic pivot.
    // terrainRotationDeg: clockwise-positive degrees around world Y axis.  0 = no rotation.
    // Pivot is the tip of land at The Forks (west of the Red, south of the Assiniboine).
    // Adjust lon/lat to move the fixed point; adjust deg to dial in alignment.
    terrainRotationDeg:         1.5,
    terrainRotationPivotLon:   -97.1283,
    terrainRotationPivotLat:    49.8843,
    backgroundColor: 0x8AB8D0,
    fog: {
      color: 0x8AB8D0,
      // Exponential fog density — higher = haze sets in closer to camera.
      // Try 0.0001 (very clear, see for miles) to 0.0008 (thick haze).
      density: 0.00032,
    },
    ground: {
      summerColor: 0x2D4A1A,
      winterColor: 0xF5F6FA,
      // Summer moisture (data/moisture.json — season-to-date rainfall vs
      // normal, + flood years): the summer colour leans toward these.
      droughtColor: 0x6A6436,   // parched, straw-olive
      lushColor:    0x2A5E1E,   // wet-year green
    },
    // Reference grid lines drawn over the ground.
    grid: {
      colorCenterLine: 0x3A5A22, colorGrid: 0x324A1C,
      summerTint: 0x3A5A22, summerOpacity: 0.18,
      winterTint: 0xC8C8D8, winterOpacity: 0.12,
    },
    // Road vertex-colour gradient: edge = dry/snowy shoulder, centre = wet/mud
    // wheel-rut tracks. Each is an [r,g,b] byte triple (0-255).
    roadFade: [4500, 8000],  // metres from camera: roads full → gone (was 1800–3200; Mike wanted them further out — watch for aliasing / z-fighting far off)
    roadColors: {
      summerEdge: [18, 17, 15], summerCentre: [5, 5, 4],
      winterEdge: [245, 246, 250], winterCentre: [32, 28, 24],
      freshSnow: [236, 239, 244],   // a blizzard's unploughed snow, edge to edge (storms.snowpack.streetHalfDays)
    },
  },

  // Time-of-day keyframes the sky/fog/sun smoothly blend between.
  // Each entry: [day phase (0..1: sunrise ≈ 0.10, sunset ≈ 0.90 — stretched to
  //              the date's real sunrise/sunset, see lighting.solarNoonClock),
  //              skyColor, fogColor, sunColor, sunIntensity, ambientIntensity]
  skyKeyframes: [
    [0.00, 0x0A0510, 0x0A0510, 0xFF6020, 0.00, 0.04], // pre-dawn
    [0.10, 0xFF7030, 0xE85010, 0xFF9040, 0.50, 0.08], // early sunrise
    [0.18, 0xF0A060, 0xD08040, 0xFFD080, 1.00, 0.14], // sunrise
    [0.28, 0x88C0E8, 0x88C0E8, 0xFFF0D0, 1.35, 0.18], // early morning
    [0.42, 0x7AB8E0, 0x7AB8E0, 0xFFF4DC, 1.45, 0.20], // mid-morning
    [0.52, 0x6AAED8, 0x6AAED8, 0xFFFAF0, 1.50, 0.22], // late morning / noon
    [0.70, 0x88B0D8, 0x88B0D8, 0xFFF0C0, 1.30, 0.18], // afternoon
    [0.82, 0xF08030, 0xD06020, 0xFF8030, 0.90, 0.12], // sunset
    [0.90, 0xC04020, 0x902010, 0xFF5010, 0.40, 0.06], // late sunset
    [1.00, 0x080310, 0x080310, 0xFF3000, 0.00, 0.03], // night
  ],

  lighting: {
    // Sun follows the real clock: solar noon in local standard time (CST) at
    // Winnipeg's longitude, 97.14°W → 12:00 + 7.14°×4 min ≈ 12:29. Sky
    // keyframes above are stretched to each date's actual sunrise→sunset,
    // with twilightHours of dusk/dawn either side.
    solarNoonClock: 12.48,
    twilightHours: 1.5,
    hemisphere: { skyColor: 0x88C0E8, groundColor: 0x3A5A20, intensity: 0.55 },
    ambient:    { color: 0xffffff, intensity: 0.12 },
    sun: {
      color: 0xFFF4DC,
      intensity: 1.3,
      shadowMapSize: 2048,     // higher = sharper shadows, slower to render
      shadowNear: 10, shadowFar: 2200,
      shadowBounds: { left: -900, right: 900, top: 900, bottom: -900 },
      // the shadow camera follows the view: half-width = distance to the look point × k, within [minHalf, maxHalf] m
      // (2048 texels: 0.25 m at 250, 1.4 m at 1400); walking: fpsHalf m, centred fpsAheadM ahead
      shadowFollow: { k: 1.1, minHalf: 250, maxHalf: 1600, fpsHalf: 300, fpsAheadM: 150 },
      shadowBias: -0.0003,
    },
  },

  camera: {
    fov: 68,
    fovBlendS: 0.8,   // walk ⇄ orbit: ease between their two FoVs over this many seconds (0 = jump)
    near: 0.5,
    far: 30000,
    pixelRatioCap: 2,    // caps device pixel ratio for perf on hi-DPI screens
    homeAltitude: 1500,  // metres above ground for H key top-down overview
  },

  // ── Altitude ────────────────────────────────────────────────────────
  // maxM: the ceiling (default = the orbit's maxDistance). Haze (city smoke haze + distance fog) is full below
  // hazeFadeFromM and gone at hazeGoneFrac × maxM. Flying (walk mode, E/Q) speeds up with height: ×flySpeedAtMax at maxM.
  // G key (Google Maps 3D): Google's camera came out a little ahead of pfviewer's, so the link's position steps back
  // along the heading by backPerHeight × height above ground + backM metres. Tuned by eye; a guess until checked.
  // OSM parks and mown grass (tools/osm_green.py → data/green.png/json), lawn-coloured on the terrain from each area's year
  // (neighbourhood median mostly — a guess). amount: how far toward colour. ?off=green.
  green: { file: './data/green.json', colour: 0x5A8434, amount: 0.65 },

  googleMaps: { backPerHeight: 0.4, backM: 0 },

  altitude: { maxM: 6000, hazeFadeFromM: 150, hazeGoneFrac: 0.4, fadePower: 2, fogToo: true, flySpeedAtMax: 5, flySpeedCurve: 0.6, flySpeedScale: 3 },   // flySpeedScale: every flying speed × this once 10 m up (Mike, 2026-10-26: "triple flying speeds"); walking unchanged
    // fly speed ×(1+4·(alt/max)^curve): ×2 at 300 m, ×3 at 1 km, ×5 at the ceiling (curve 1 would be linear: only ×1.4 at 300 m)   // hazeGoneFrac 0.4 of 6000 keeps haze gone by 2400 m as before; fog ×(1−t)² with t = 0 at 150 m, 1 at 2400 m: ~40% left at 1 km, ~15% at 1.5 km

  orbitControls: {
    dampingFactor: 0.07,
    maxPolarAngle: 0.98,   // × Math.PI — 1.0 would let you flip under the ground
    minDistance: 2,
    maxDistance: 12000,    // generous: the ceiling is on ALTITUDE (CONFIG.altitude.maxM = 6000) — a distance cap alone stopped oblique views at ~half that height
    dollyIn: 0.94,         // zoom-in factor per scroll/tap
  },

  // ── Window/glass "shader" look ─────────────────────────────────────
  // The window-glass material — this is the closest thing to a shader
  // effect in this renderer (a tinted, glossy, semi-transparent surface).
  glass: {
    color: 0x283038,   // opaque now (was 0x1A2530 at 72% opacity over the wall) — a touch lighter to compensate
    shininess: 90,
    specular: 0x4868A0,
    tileMetres: 400,      // windows are grouped in map tiles of this size…
    maxDistance: 1800,    // …and tiles farther than this (3D) from the camera are hidden, nearest first…
    maxPanes: 150000,     // …up to this many real panes at once (the painted windows take over beyond); 0-cost cap on close-up work
    tilesPerFrame: 2,     // new tiles switched on per frame (spreads GPU uploads)
    // Fake recess (shader): shadowed jambs + lintel, lit sill, optional sash bars. depth = share of the pane edge; shadow = darkest edge shade (0..1).
    reveal: { depth: 0.11, shadow: 0.3, sillLight: 0.35, bars: true, barW: 0.018, barColor: [0.42, 0.4, 0.35],
              grid: [3, 4] },   // props.window_grid: small panes, across × up (No. 4 Warehouse, 1874 photo)
    // Warm amber glow added to glass at night, scaled by darkness (0..1).
    nightGlowColor: { r: 0.47, g: 0.19, b: 0.02 },
  },

  // ── Procedural window dimensions/density ───────────────────────────
  windows: {
    church: { spacing: 4, width: 1.0, sill: 1.6, heightShare: 0.6,   // lancet windows on churches (false = none)
      // towers: church pieces of minFloors+ storeys under maxAreaM2, sides < maxSideM and squarish (or props.church_tower
      // true/false) get a short lancet every other storey per face (ground storey plain), a belfry opening belfryW × belfryH in
      // the top storey and, unless roof_type is set, a pyramid spire (roof_height or 0.6 × the walls, ≤ 25 m)
      tower: { minFloors: 3, maxAreaM2: 120, maxSideM: 13, belfryW: 1.6, belfryH: 3.0 } },
    width: 1.00,           // standard window width (m)
    height: 1.75,          // standard window height (m)
    sillHeight: 0.90,      // sill height above floor (m)
    gap: 0.90,             // horizontal gap between windows (m) — smaller = denser
    margin: 0.70,          // margin kept clear at wall ends (m)
    inset: 0.06,           // how far glass sits back from the wall face (m)
    mullionColor: 0x5F3D3B,       // accent frame / mullion colour for buildings with window_mullions (sandstone)
    groundFloorWidth: 1.50,       // wider ground-floor "shopfront" windows
    groundFloorHeightFrac: 0.78,  // ground floor window height, as a fraction of floor height
    // A half-floor fraction at/above this is treated as a full floor of
    // windows (e.g. floors=2.93 gets windows like floors=3). Below this,
    // the partial floor gets dormers (or nothing) instead of overrun windows.
    halfFloorRoundUpThreshold: 0.9,
    // Street fronts (Mike, 2026-11-16: anything fronting a non-alley street gets windows on that side — sheds and narrow fronts
    // too, one window where the usual margins leave no room). A wall fronts a street when a line straight out from it crosses a
    // street centreline within maxM. Lanes/paths in skipTypes (st_type) don't count. Party walls still get none.
    streetFront: { enabled: true, maxM: 32, skipTypes: ['LANE', 'PATH', 'WALK', 'TRAIL'] },
  },

  // ── Dormers (added to peaked-roof buildings with a half-storey) ────
  dormers: {
    width: 1.5,        // dormer footprint width along the wall (m)
    depth: 0.55,        // dormer footprint depth, front-to-back (m)
    wallHeight: 1.15,   // dormer wall height below its own little roof (m)
    roofHeight: 0.55,   // dormer roof peak height above its wall (m)
    embed: 0.15,        // how far the dormer sits back into the main wall/roof mass
    windowWidth: 0.80,
    windowHeight: 0.85,
    windowSill: 0.15,
    maxPerBuilding: 3,         // cap on dormers per qualifying wall
    spacingMetres: 6,          // ~1 dormer per this many metres of wall
    minFloorsForDormer: 0,     // floors must be > this to qualify
    maxFloorsForDormer: 2.5,   // floors must be <= this to qualify (low-rise only)
  },

  // ── Building heights & roads ───────────────────────────────────────
  building: {
    tileMetres: 1000,      // building meshes are merged per map tile (culling; shadow pass only draws nearby tiles)
    deferSliceMs: 6,       // while a deferred chunk builds, yield to the frame loop every this many ms (lower = smoother, slower to appear)
    deferOverdueSliceMs: 40,   // same, when the clock has already passed the chunk's start (date jumps): finish sooner, accept a few hitches
    deferFuture: true,     // PastForward buildings are built only once the clock nears their construction start (false = all at launch)
    detailDistance: 1500,  // parapets, roof caps, chimneys hidden beyond this (m)
    // Feature properties kept in memory after load (everything else in the
    // data files is dropped at load — add a name here if new code needs it)
    keepProps: ['id','uid','pf_uid','chimney','name','address','material','floors','type','roof_type','dormer_sides','area_m2',
                'born','died','born_basis','died_basis','died_by','died_cause','cause_of_death','fire_days','taper_top','smoke_stack','replaced_by','fires',
                'base_floors','parapet','construction_months','no_windows','source_file','group','cohort',
                'heritage_name','heritage_date','heritage_url','footprint_source','osm_id',
                'st_name','st_type','streetcar_start','rail_class','wall_color','wall_stripes','window_arch','window_mullions','window_sides','window_grid','doors','floor_above_water_m','gate',
                'assess_use','roof_height','roof_color','shed_down_bearing','portico','rose_window','church','names','bridge_style','bridge_fit','fence_style','fence_height','fence_gap','fence_width','fence_thickness','fence_color','false_front','signs','floor_height','raise_m','no_facade','ridge_bearing','dormers','church_tower','roof_parts','roof_pitch','chimneys_at','chimney_w','chimney_d','flagpoles','flagpole_m','flag_color','front_color','front_face'],
    cribColor: 0x5A4A38,   // props.floor_above_water_m: the timber crib / fill a raised building stands on
    doorColor: 0x2E241A,   // props.doors: big plank doorways (No. 4 Warehouse)
    floorHeight: 4.2,    // metres per floor (Victorian commercial average)
    // Storey height by material (Mike, 2026-11-15: in the 1878 Main St photo the two-storey frame shops reach only about half way
    // up Stobart, Eden & Co.'s three-storey brick block). Frame houses/shops ~3.0–3.3 m floor to floor; log ~2.7; frame mills and
    // warehouses taller. Anything not listed uses floorHeight. A building's own props.floor_height (m, building_history `set`) wins.
    floorHeightByMaterial: { wood: 3.2, wood_residential: 3.2, log: 2.8, wood_industrial: 3.8 },
    // Roofs over complex outlines (> 14 points, or roof_type 'wings'): one ridge per convex wing,
    // ridge height = pitch × half the wing's short side, capped at maxRidgeM
    bastionRoofScale: 0.67,   // Upper Fort Garry's bastion cones were too tall: 2/3 of the generic conical height
    roofOverhangM: 0.45,   // pitched roofs project this far past the walls on all sides (eaves and gable-end rakes); capped at 20% of the short side. 0 = off. Not applied to wing/mansard/elevated roofs.
    wingRoof: { auto: true, pitch: 0.6, maxRidgeM: 9, solver: 'skeleton', skeletonConcave: true },   // auto: false = complex outlines stay flat unless roof_type 'wings'. solver 'skeleton': one hipped roof from the outline's straight skeleton (flat on top past maxRidgeM), 'wings': the old ridge per convex piece. skeletonConcave: L/T-shaped simple outlines get it too
    // Lean-to roofs (Mike, 2026-11-05): a wood building with no roof_type that shares a wall with a bigger neighbour
    // (a mudroom on the back of a house) gets a shed roof, high along the shared wall, falling away from it. Bigger =
    // ≥ areaRatio × its area (and no fewer floors), or ≥ moreFloors more floors (and no smaller). The shared wall needs
    // minContactM of touching length (walls within maxGapM, facing; lifespans overlap). rise: the drop from the high side to the low side, in floors.
    // Matching paint and roofing: a wood piece touching a bigger wood piece (walls within autoShed.maxGapM, at least
    // minContactM of them) is painted and roofed like it — up to the biggest of the group. Own wall_color wins.
    matchPaint: { enabled: true, materials: ['wood', 'wood_residential', 'wood_industrial'], hostMaterials: ['wood', 'wood_residential'], minContactM: 1.5 },   // materials: pieces that match; hostMaterials: what they take it from
    autoShed: { enabled: true, materials: ['wood', 'wood_industrial', 'log'], areaRatio: 1.5, moreFloors: 0.5, minContactM: 1.5, maxGapM: 1.6, rise: 0.4 },
    platformHeight: 0.6, // low platform/loading-dock structures
    minHeight: 2.0,
    walkwayLiftM: 0.12,    // walkways (type walkway): draped, each corner this far over the ground (over water: over normal river level)
    eyeHeight: 1.75,     // walk-mode eye level
    parapet: { width: 0.38, height: 0.50, stoneWidth: 0.55, stoneHeight: 0.80 },
    // Specular highlight colour for wall materials (how glossy/shiny under
    // direct light) — most walls use `default`, iron-clad walls are shinier.
    wallSpecular: { default: 0x1a1a1a, iron: 0x303838 },
    roofSpecular: 0x080808,
    roofSunContrast: 1.1,   // roofs: 1 + k·(n·sun − up·sun) — sun side brighter, lee side darker, flat roofs unchanged (live: window._roofSunK.value)
    // Flat tar-paper roof caps (most common roof type) and stone parapet caps.
    roofCap: {
      tarPaperColor: 0x38342E, tarPaperWinterColor: 0xF5F6FA,
      stoneColor: 0x505050,
      bigAreaM2: 400,      // roofs this big (m², inside the parapet ring) count as "big"…
      bigDistance: 5000,   // …and their gravel caps stay visible this far (others: detailDistance)
    },
    // Specular for the upright parapet wall above brick/stone buildings.
    parapetSpecular: { brick: 0x1a1a1a, stone: 0xC8B890 },
    // Shared specular for fence meshes and exposed-lumber stacked-wood walls.
    fenceSpecular: 0x111111,
    // UV tiling repeat [u,v] for wall bump/texture maps, per material —
    // how many times the bump image tiles per metre of wall.
    // Bump strength = scale × height change per screen pixel (three r160), so it needs to be several units, not ~0.5.
    // If a wall looks plain at street level, raise its number; if it looks like sandpaper, lower it.
    bumpScale: { default: 5, lumber: 6, iron: 4, roofpeak: -6, roofgravel: 6 },
    bumpRepeat: {   // repeats per metre = 1 / (size in metres one bump_*.png tile covers) — [along the wall, up]
      brick: [0.57, 1.0],      // ~1.75 m × 1.0 m: 13 courses of 7.5 cm, bricks ~22 cm
      brick_veneer: [0.57, 1.0],
      stone: [0.4, 0.4],       // 2.5 m tile, 8 courses ≈ 30 cm
      wood: [0.67, 0.67],      // 1.5 m tile, 10 clapboards ≈ 15 cm
      log: [0.5, 0.5],         // 2 m tile, 8 logs ≈ 25 cm
      iron: [0.8, 0.8],        // 1.25 m tile, 16 ribs ≈ 8 cm
      concrete: [0.5, 0.5], unknown: [0.5, 0.5], lumber: [0.67, 0.67],
      roofpeak: [1, 1], roofgravel: [1, 1],   // roofs: 1 m tiles (peaked roofs do their own UVs in the shader)   // lumber: 30 boards ≈ 5 cm
    },
  },

  // ── Building-front facade images (photo overlays + bump maps) ───────
  facade: {
    panelSpecular: 0x222222,   // specular on the photo-textured facade panel
    // photo facades by building uid (images/<uid>-….jpg, data/facade_images.json — see tools/build_facade_manifest.py)
    uidOffsetM: 0.18,          // how far the photo panel stands off the wall (clears the window glass and wall signs)
    uidHeightClamp: [1, 1],     // panel body height = the model's wall (+mansard) height times these (lo, hi) around the image's natural height for the wall width; [1,1] = always the model's height (Mike 2026-12-18: front too low, side too high on 55396b5b) — the photo is stretched to the wall, chimneys/peaks above the body line keep the same scale; old default [0.8, 1.35]
    uidBgTolerance: 30,        // how close to white (per channel) a border-connected pixel must be to count as background
    uidMaxTexPx: 2048,         // longest side of the texture
    tintFromPhoto: true,       // a building with facade photos gets its photo's mean colour on the walls the photo doesn't cover (unless it has its own wall_color); data/facade_colours.json, rebuilt by tools/build_facade_manifest.py
    photoSpanYears: 8,         // several images for one wall: a dated one is used within this many years of the view date, else the undated one
    bumpSpecular: 0x444444,    // specular once a normal/bump map is applied
  },
  roadWidths: { // metres, by street-type suffix
    BLVD: 18, HWY: 16, AVE: 12, ST: 10, RD: 10, DR: 10,
    CRES: 9, WAY: 9, ROW: 8, LANE: 6, PL: 9, BAY: 9, PATH: 5, TRAIL: 5,
  },

  // ── Fences ──────────────────────────────────────────────────────────
  fences: {
    // White picket — used for wood fences and the (residential) unknown-material
    // ones. Gap between pickets = width * gapRatio. Height is fixed (the
    // feature's floors value is ignored) — these are ~1 m garden fences.
    picket: {
      color: 0xEEEEE0, width: 0.09, gapRatio: 0.5, thickness: 0.022, height: 1.0,
      postSpacing: 2.4, postSize: 0.1, railHeights: [0.22, 0.72], railSize: [0.04, 0.08],
      whitenessJitter: 0.06,   // per-fence brightness variation (weathered paint)
    },
    iron:   { postColor: 0x554433, railColor: 0x665544 },
    log:    { postColor: 0x7A5C3A, railColor: 0x8A6845, postSpacing: 2.0, leanRadians: 0.30 },
    // Lot-line fences (fence_style 'card', tools/lot_fences_1880.py — Mike, 2026-11-13: in the old photos every stretch of
    // property line without a building on it had a low fence): one textured card instead of modelled pickets. repeatM: the
    // texture's length (m), with `pickets` pickets in it; stepM: the card follows the ground in pieces this long.
    card: { height: 1.0, repeatM: 2.4, pickets: 16, gapRatio: 0.5, stepM: 4 },
  },

  // ── Chimneys & building smoke ────────────────────────────────────
  // Procedural brick/iron chimney stacks with animated coal-smoke puffs.
  // All distances in world metres (Up≠N: X=east, Y=up, Z=south).
  chimneys: {
    // Per-material chimney stack geometry.
    // count: [min,max] shafts placed (max used only for large/tall buildings).
    // radius: [bottomR, topR] in metres.
    // height: [minH, maxH] shaft height in metres (scales with building floors).
    // color: shaft vertex colour.
    // type: 'light'=coal/wood smoke (grey-white), 'dark'=heavy industrial (dark grey).
    materials: {
      brick:           { count:[1,2], radius:[0.22,0.30], height:[1.8,3.5], color:0x3A1A0A, type:'light' },
      brick_veneer:    { count:[1,2], radius:[0.20,0.28], height:[1.5,3.0], color:0x3A1A0A, type:'light' },
      stone:           { count:[1,2], radius:[0.28,0.38], height:[2.0,4.5], color:0x504030, type:'light' },
      wood:            { count:[1,1], radius:[0.15,0.22], height:[1.0,2.0], color:0x3A2010, type:'light' },
      iron:            { count:[1,2], radius:[0.40,0.55], height:[3.5,7.0], color:0x1C1C1C, type:'dark'  },
      wood_industrial: { count:[1,2], radius:[0.30,0.45], height:[2.5,5.5], color:0x252018, type:'dark'  },
      concrete:        { count:[0,1], radius:[0.25,0.35], height:[2.0,4.0], color:0x383830, type:'light' },
      unknown:         { count:[0,1], radius:[0.18,0.25], height:[1.2,2.5], color:0x302820, type:'light' },
      log:             { count:[1,1], radius:[0.14,0.18], height:[0.8,1.5], color:0x382810, type:'light' },
    },
    // Stack styles: footprint under pipeMaxArea (huts, log cabins) keeps the plain stovepipe; heavy-industry buildings over tubeMinAreaDark m², or
    // multi-storey ones (tubeMinFloors, tubeMinArea) get a round tapering brick tube whose height/radius grow with floors and footprint; everything else
    // a rectangular brick stack (width = rectW0 + rectWPerSqrtArea·√area, depth = width·rectAspect) rising rectExtraH above the roof clearance.
    brick: { pipeMaxArea: 30, tubeMinAreaDark: 300, tubeMinFloors: 99, tubeMinArea: 500,   // tubeMinFloors 99: multi-storey commercial/warehouse blocks get the small rectangular stack, round tubes only for dark/industrial works
      colors: [0x8E4A36, 0x9A5240, 0x7C3F2E, 0x6E3A2C, 0x84503C],
      rectW0: 0.35, rectWPerSqrtArea: 0.02, rectMaxW: 0.8, rectAspect: 0.7, rectExtraH: 0.5,
      tubeBaseH: 3.5, tubePerFloor: 0.75, tubePerSqrtArea: 0.075, tubeMaxH: 12, tubeR0: 0.5, tubeRPerSqrtArea: 0.04, tubeMinR: 0.7, tubeMaxR: 2.0, tubeTopRatio: 0.7 },
    // Minimum floors before a chimney is placed.
    minFloors: 0.5,
    minAreaM2: 4,            // no stack on a footprint smaller than this (Upper Fort Garry's flag pole); props.chimney false also stops it
    // Offset chimneys from building centroid by up to this fraction of √(area_m2).
    placementRadius: 0.22,
    // Shared sprite pool — hard cap on simultaneous smoke sprites city-wide.
    smokePoolSize: 360,
    // Smoke behaviour per type. Ranges are [min,max]; values are randomised per puff.
    // rateBase: seconds between puffs — lower = faster, more overlap, less cartoon-puff look.
    // scaleStart close to scaleEnd means puffs are born large and blend into the column.
    smoke: {
      light: { opacityRange:[0.14,0.28], scaleStart:2.2, scaleEnd:5.5, life:[3.5,6.5], riseSpeed:[1.6,2.8], drift:0.40, rateBase:[0.30,0.65] },
      dark:  { opacityRange:[0.28,0.48], scaleStart:2.8, scaleEnd:7.5, life:[4.0,8.0], riseSpeed:[1.0,2.0], drift:0.50, rateBase:[0.18,0.40] },
    },
    // Time-of-day activity curve — multiplier on smoke emission rate.
    // [hour_24h, multiplier] pairs linearly interpolated.
    todCurve: [
      [4,  0.35],  // pre-dawn: fires banked overnight
      [6,  1.40],  // morning stoke: coal shovelled, stoves lit
      [9,  0.95],  // daytime: steady industrial + commercial
      [17, 1.20],  // evening: suppers cooking, domestic heating
      [20, 0.40],  // late evening: fires banked
      [22, 0.25],  // night
    ],
    // Electrification / gas: residential & commercial stacks stop smoking in summer, each at its own year between yearFrom
    // and yearTo; afterwards they only run in the heating season (heatOn: Oct 1→15 ramps in, heatOff: May 1→31 ramps out,
    // day of year) and emit pale vapour (tint, opacity). domesticShare = how much of the city haze is domestic.
    vapor: { yearFrom: 1915, yearTo: 1950, heatOn: [274, 288], heatOff: [121, 151], tint: 0xDDE0E2, opacity: 0.8, domesticShare: 0.75 },
    winterMultiplier: 1.80,   // heating load roughly doubles smoke in winter
    summerMultiplier: 0.30,   // hot months — industrial/cooking only (was 0.70; Mike 2026-11-16: too much summer smoke)
    // LOD. Per-chimney puffs come from the nearest in-view chimneys within
    // farDist (3D metres from the camera); the count tapers from
    // maxNearEmitters as the camera climbs from nearDist to farDist above
    // the ground. The city haze layers cover everything beyond.
    nearDist: 150,
    farDist:  900,
    maxNearEmitters: 50,
    // City-wide coal/wood smoke haze — a few stacked horizontal shader layers
    // over the whole city (see buildCityHaze in index.html). Intensity comes
    // from a source map: building footprint coverage within `radius`, per
    // year from born dates (so no smoke before the city exists), plus rail
    // sidings (yards) from rail.minVisibleYear. Each fragment looks `reach`
    // metres upwind, so smoke streams downwind of dense areas; wind-advected
    // noise breaks it into drifting wisps. Scaled by the chimney
    // time-of-day × heating multiplier. Fades out near the camera.
    cityHaze: {
      wind: [1, 0],          // direction smoke travels, world XZ (+X = east): west → east
      windSpeed: 14,         // m/s the wisps drift (faster than real so it reads as motion)
      evolve: 0.025,         // how fast wisps change shape as they travel
      radius: 100,           // metres — neighbourhood for source coverage
      thresholds: [0.03, 0.08, 0.16, 0.30],   // coverage fractions → 4 intensity steps
      yardWeight: 45,        // m² of "building" per metre of siding track (locomotive smoke)
      texelMetres: 20,
      layers: [              // height (m), opacity scale, upwind reach (m)
        { y: 16, opacity: 1.0,  reach: 350, speed: 0.8 },   // speed: × windSpeed — upper layers faster (parallax)
        { y: 30, opacity: 0.75, reach: 600, speed: 1.1 },
        { y: 48, opacity: 0.5,  reach: 950, speed: 1.5 },
      ],
      strength: 3,         // overall opacity at full density & multiplier 1
      maxAlpha: 0.65,
      color: 0x57534B,       // sooty warm grey — the shaded underside, seen from below against the sky
      colorAbove: 0x8A7F6C,  // seen from above over bare ground: brownish coal smoke, lighter than the dark roofs
      colorAboveSnow: 0x3E3830,   // seen from above over snow: dark soot (blended by the season's snow cover)
      aboveBoost: 0.15,       // opacity multiplier when seen from above (<1: looking down through all layers stacks up fast)
      fadeYears: 3,          // a source ramps up over this many years after its buildings appear
      nearFade: [40, 220],   // metres from camera: transparent → full
    },
  },

  // ── Terrain ─────────────────────────────────────────────────────────
  // Subdivided ground mesh with gentle prairie noise + river channel deformation.
  // After water GeoJSON loads, terrain vertices near river paths are depressed
  // so the flood plane (water) becomes visible in the channel at low water levels.
  terrain: {
    segments: 600,          // mesh subdivisions (20 m grid; the 1201² DEM is resampled) — was 1200, ~2.2M triangles more
    // DEM smoothing at load: removes modern street/lot relief (the "waffle" the
    // dirt line traced) while keeping riverbanks — see smoothDEM in index.html
    smooth: { radiusM: 30, keepBelowM: 0.5, keepAboveM: 1.5,
      // then: everything away from the riverbanks (slope > bankSlope, +bufferM)
      // pulled toward a wide average of that ground — bumps halve, banks
      // untouched, regional rise kept (strength 0 = off; see flattenDEM)
      flatten: { radiusM: 300, strength: 0.85, bankSlope: 0.08, bufferM: 40, featherM: 20,
                 minAboveWater: 1, maxMoveM: 2.5 } },   // minAboveWater: below startY+this = river channel (St Boniface ground sits ~2 m above normal water)
    // Embankments, bridge approaches and overpass ramps are in the LiDAR long before they were built: within halfWidthM
    // (+featherM; railHalfWidthM for rails — yards and bridge fills are wide) of a rail, road or bridge, raised strips narrower than ~2·openM are lowered until that feature's born
    // year (see buildRailGrade). nearWaterM: that close to the river only rails and bridges count (keeps natural bank
    // crests); approachM: roads this far past a bridge in bridgesFile take its first bridge's year. roadBorn overrides
    // road_born by street name. Changes under minMoveM ignored, capped at maxMoveM.
    embankments: { openM: 120, halfWidthM: 40, railHalfWidthM: 110, featherM: 30, nearWaterM: 60, approachM: 250, minMoveM: 0.2, maxMoveM: 15,
                   bridgesFile: './data/pastforward_2026_bridges.geojson',
                   catchRailM: 400, otherBorn: 1950, otherMinM: 1.0,   // raised strips (≥otherMinM) outside every corridor: a rail's year within catchRailM, else otherBorn (a guess: dikes, modern fill)
                   extraRailsFile: './data/osm_rails_extra.json',   // OSM lines the rail data lacks (tools/osm_rails.py; all born 1910, a guess)
                   roadBorn: { 'Disraeli Fwy': 1960, 'Disraeli Bridge': 1960 },
                   keepNearBuildingM: 8 },   // no grading under (or this near the box of) a building older than the embankment — it stands on today's ground; −1 turns it off
    // Brown's Creek: a shallow valley carved along its line while it exists
    // (filled in since — the LiDAR is flat there); cosine profile, metres
    // Short segments a→b [lon,lat] along the Seine through the spots where bridge decks cut the LiDAR channel (carved to bedY — deliberately below the
    // neighbouring channel bed so the gap holds water whenever the reaches either side do — see carveRiverGaps)
    // Banks to re-grade (see carveBankPatches): the LiDAR water surface is a flat shelf at about −6.0 and the painted channel beside it steps down in
    // terraces; the patch turns both into one smooth slope. radiusM = patch radius; dryAboveY = ground higher than this is left alone;
    // slope = metres of fall per metre out from the dry ground; floorY = deepest the ramp goes.
    bankPatches: [
      { name: 'West bank by the fish cold storage', lon: -97.13038, lat: 49.89910, radiusM: 140, dryAboveY: -4.5, slope: 0.18, floorY: -9.2 },
    ],
    riverGaps: [
      // the viewer-mesh check above had left Provencher out of its window; the real break is ~45 m south-east of the first cut:
      { name: 'Seine at Provencher (lower)', a: [-97.10941, 49.89561], b: [-97.10913, 49.89534], halfWidthM: 14, bedY: -9.0 },
      { name: 'Seine at Provencher',   a: [-97.10986, 49.89598], b: [-97.10972, 49.89562], halfWidthM: 12, bedY: -7.0 },
      { name: 'Seine at the railway',  a: [-97.10404, 49.89040], b: [-97.10424, 49.89000], halfWidthM: 12, bedY: -7.0 },
      { name: 'Seine at Marion',       a: [-97.10442, 49.88295], b: [-97.10442, 49.88251], halfWidthM: 12, bedY: -7.0 },
      // found by labelling the water cells of the viewer's own terrain mesh (what you actually see), after the cuts above:
      { name: 'Seine at Marion (north)', a: [-97.10338, 49.88308], b: [-97.10366, 49.88290], halfWidthM: 12, bedY: -7.0 },
      { name: 'Seine at Marion (south)', a: [-97.10443, 49.88245], b: [-97.10450, 49.88209], halfWidthM: 12, bedY: -7.0 },
      { name: 'Seine, south reach',      a: [-97.10394, 49.87967], b: [-97.10394, 49.87949], halfWidthM: 10, bedY: -7.0 },
    ],
    creek: { marshFile: './data/early_marshes.json',
           bridge: { roads: null, creeks: '.', length: 22, width: 12, minWidth: 5, clusterM: 30, color: 0x5d4a36,
               file: './data/early_bridges.json' },   // bridges listed in data (centre, span axis, length, width) — Mike's, from satellite imagery; extra: [] would hand-list more by creek + metres from its mouth   // timber bridge wherever a street crosses a creek while both exist (roads: a list of street names limits it; width = widest deck)
           toRiver: true, eastOfLon: -97.1328, riverEdgeAbove: 0.3, extendStepM: 6, extendMaxM: 400,
           seekRiver: ['fort rouge'], seekMaxM: 250,   // creeks whose end is carried down the low ground to the river's edge
           depth: 1.3, halfWidth: 8, stepM: 3, across: 10, cutShare: 0.9, endTaperM: 15, dirt: 1 },   // shallower and narrower (was 2.5 m deep, 28 m wide)   // one valley field over all pieces; terrain cut over the inner 90%; free ends ease out over endTaperM; bank-dirt floor (0 = grass)
    // The cut-off oxbow east of the Forks (St Boniface/Norwood): found in the
    // LiDAR (relBelowM under a contextM-wide average, inside bbox lon/lat
    // [W, S, E, N], clear of the river banks), kept out of the flattening,
    // deepened (deepenM at the old channel's middle, ramping over
    // deepenRampM of depth), and given a seasonal "sometimes lake".
    oxbow: {
      bbox: [-97.12826, 49.87671, -97.10972, 49.88839],
      contextM: 300, relBelowM: -0.35, deepenM: 1.5, deepenRampM: 0.8,
      lake: {
        // fill 0..1 of the basin by date — spring melt, draining through summer, a little fall rain
        fill: [['03-25',0.1],['04-15',0.35],['04-30',0.9],['06-10',0.75],['07-20',0.35],['08-31',0.1],['10-15',0.2],['11-20',0.3]],
        wetEffect: 0.7,          // × (1 + moisture·wetEffect): wet summers fuller, drought dry
        maxDepthM: 1.6,
        color: 0x4A5236, opacity: 0.88, iceColor: 0xC8D2DC,
        mosquitoAnchors: 70,
        until: '1910-04-15',     // filled in: ground back to today's levels from spring 1910, no lake
      },
    },
    // Beyond the 12 km LiDAR terrain: NRCan HRDEM 2 m mosaic DTM to ±19.6 km at 20 m (tools/bake_terrain.py →
    // data/dem_outer.*), Floodway filled, rivers cut below the flood plane. tileM tiles; every tile has a mesh at every
    // loStep-th sample, tiles within hiRadiusM of the camera (3D distance) a full one. holeM: tiles wholly inside are
    // skipped (the inner terrain covers them). seamBlendM: blend from the inner terrain's edge out to the HRDEM;
    // sinkM: how far the outer surface sits under the inner one where they overlap; skirtM: hides cracks between LODs.
    outer: { file: './data/dem_outer', tileM: 2800, holeM: 5600, loStep: 4, hiRadiusM: 4000, seamBlendM: 400, sinkM: 1.5, skirtM: 4 },
    noiseAmplitude: 0.80,   // metres of prairie undulation — enough for interesting flood spread
    noiseBaseY: 0.0,        // baseline Y for terrain surface (buildings sit at y=0)
    channelDepth: 5.5,      // metres the channel floor sits below bank level (y=0)
    channelBlendWidth: 160, // metres from river CENTERLINE to flat prairie (covers bank + slope)
    // Bare riverbank: terrain below (water.startY + aboveWater) fades from
    // grass to dirt over `blend` metres. Tied to the INITIAL water level, not
    // the flood slider. `jitter` wobbles the line so it isn't a contour ring.
    // Summer only — banks go to snow with the rest of the ground in winter.
    bankDirt: { color: 0x3F3427, aboveWater: 3.0, blend: 1.5, jitter: 0.4 },
    // Summer ground cover — breaks the flat green up (shader, no textures).
    // Base grass tone is scene.ground.summerColor; noise at a few scales mixes
    // in a second green, dry straw patches and brightness mottling. Around
    // buildings, a density map (footprint coverage within `radius`, per year
    // using born dates) fades grass to trampled yard dirt, then bare packed
    // mud/cinder in the dense core. Off in winter.
    groundCover: {
      grassAlt:  0x3A5220,   // second green mixed in at ~400 m patch scale
      grassDry:  0x6E6A3A,   // late-summer straw / dry prairie grass patches
      dryAmount: 0.55,       // 0 = no straw patches
      mottle:    0.22,       // ± brightness variation at ~15 m scale
      yardDirt:  0x544B33,   // trampled yards / lanes: patchy with grass
      coreDirt:  0x4E4538,   // packed mud, cinders, manure — dense downtown
      radius: 40,            // metres — neighbourhood for footprint coverage
      yardCoverage: 0.10,    // footprint fraction where yards start going to dirt
      coreCoverage: 0.35,    // footprint fraction treated as dense core
      fadeYears: 4,          // years for a spot to wear from grass to dirt
      texelMetres: 10,       // density-map resolution (capped at 1024 texels/side)
    },
  },

  // ── Water ───────────────────────────────────────────────────────────
  water: {
    // Land held dry behind dikes / sandbags (data/flood_protection.geojson): polygons drawn on the land side with
    // properties name, from, to (ISO dates), crest_m (m above the normal river level it held to; leave out = held at any
    // level), source. ?off=protection ignores it. cellM: mask resolution.
    protection: { file: './data/flood_protection.geojson', cellM: 4 },
    color: 0x7A5230, specular: 0x3A2810,
    winterColor: 0xBBCCE8, winterSpecular: 0x8899CC,
    // Colour the water tints toward as the flood slider is dragged to its
    // maximum (muddier, browner) — lerped with `color` at slider value.
    floodPeakColor: 0x5A3A20,
    // baseY: the Y level of the flood plane at slider=0.
    // With real LiDAR DEM: Red River valley floor is ~3–5m below bank level.
    // Set low enough that the plane starts fully inside the channel at rest.
    baseY:  -10.0,   // flood plane Y at slider=0 (fully dry / below channel)
    startY:  -5.8,   // reference ("normal") river level, world Y — date levels below are relative to this
    // River level by date. levelAt(date) = historical record if one is near
    // the date, else the fake seasonal curve below; the flood slider adds a
    // manual offset on top. Everything that floats (boats, floes) follows.
    levels: {
      // Fake seasonal curve, metres relative to startY: low under the ice,
      // quick rise at break-up to the spring high, then a straight decline to
      // the lowest level just before freeze-up. ['MM-DD', metres].
      seasonal: [['04-14', -0.8], ['04-22', 2.5], ['11-25', -0.8]],
      yearVariation: 0.35,     // ± fraction on the spring rise, seeded by year (same year → same level)
      // Optional real data, loaded if present. Format:
      //   { "datum": "relative" | "asl" | "james_ft", "records": [["1913-04-28", 12.4], ...] }
      //   relative: metres vs startY · asl: metres above sea level (via the DEM's refElev)
      //   james_ft: feet on the James Avenue gauge (datum 727.57 ft ASL — verify before relying on it)
      historyFile: './data/water_levels.json',   // real Red River levels 1912–, pre-1912 great floods (tools/build_water_climate.py)
      maxGapDays: 75,          // interpolate between records at most this far apart; else fall back to seasonal
      // One flat water surface serves both rivers, and the Assiniboine's bed
      // sits ~2 m above the Red's — so at normal/low water the surface is held
      // at startY (the real level + an offset), blending to the TRUE elevation
      // as the river rises to `trueAbove` (world Y). Floods rise to real heights.
      trueAbove: -2.0,
    },
    // Assiniboine → Red confluence plume (faked in the water shader). The
    // lighter, siltier Assiniboine water hugs the Red's west bank heading
    // north and has mixed out by Esplanade Riel. Path is lon/lat (modern, like
    // the river data — offsetZ below is applied to it too), mouth → downstream.
    // Width/strength interpolate start → end along the path. Summer only.
    confluence: {
      path: [[-97.1292,49.8858],[-97.1277,49.8864],[-97.1266,49.8875],[-97.1263,49.8890],[-97.1267,49.8903],[-97.1274,49.8910]],
      widthStart: 60, widthEnd: 120,   // metres, full plume width
      edgeNoise: 18,                    // metres of wobble on the plume edge
      color: 0x8A6A45,                  // Assiniboine water — a touch lighter/tanner than the Red
      colorMix: 0.35,                   // how far toward `color` at full strength (subtle)
      specularMult: 1.8, shininessMult: 0.55,  // siltier water: broader, brighter sheen
      flowSpeed: 0.35,                  // m/s the edge noise drifts downstream
    },
    riverHalfWidth: 120, creekHalfWidth: 8,
    widths: { brownsCreek: 3, redRiver: 220, assiniboineRiver: 85, seineRiver: 22 },
    // Brown's Creek: a small clear prairie creek — no glacial silt, no Red River brown.
    // Dark teal-green reads as shallow moving water in a 3D scene.
    brownsCreekColor: 0x2E6058,
    creekWhite: 0xF4F6FA,      // creeks (Brown's Creek too) fade to this as they freeze and snow over
    floodMaxRiseMetres: 12.5, // historic 1826-flood-scale peak at slider=1.0 → water at +9.5m
    // Geographic registration offset applied to all river/water geometry.
    // The NHD river data (modern GPS) is slightly north of the Goad's Atlas
    // building data (historically georeferenced ~1906).  Positive values shift
    // water SOUTH (increasing worldZ); negative values shift it NORTH.
    // ~30 m southward corrects the observed ~100-foot northward misalignment.
    offsetZ: -30,
  },

  // ── Rail / tracks ───────────────────────────────────────────────────
  rail: {
    color: 0x24262C, specular: 0xB8BEC8, shininess: 90,   // train rails: dark steel, polished running surface catches the light
    streetcarRailColor: 0x1C1C1E, streetcarRailSpecular: 0x9EA4AC, streetcarRailShininess: 80,
    // Streetcar rails — one mesh per route, bucketed by streetcar_start year:
    railHeadWidth: 0.12, railHeight: 0.22,
    // Freight/passenger train rails (slightly slimmer in this model):
    trainRailHeadWidth: 0.10, trainRailHeight: 0.20,
    gaugeHalfWidth: 0.7175,
    throughLineBedWidth: 4.0, sidingBedWidth: 2.4,
    // Gravel on the ground between two tracks less than maxGapM apart (yards, double track): cellM squares, there while both tracks are
    yardGravel: { maxGapM: 9, cellM: 1.5, color: 0x5C5852 },
    // The freight/passenger rail network is hidden before this year on the
    // timeline. ~1881 = the CPR main line reaching Winnipeg (approximate — not
    // a hard historical date; adjust here). NOTE: the full 1906 network is
    // drawn from this year on, so early rail looks more developed than it
    // really was — per-segment build dates are a future refinement.
    minVisibleYear: 1881,
  },

  // ── Bridges (type:'bridge' features) ─────────────────────────────────
  // Rectangular bridge footprints with a long side ≥ minSpan are drawn as
  // open structures instead of solid slabs: a steel through-truss when the
  // span crosses water (ground under it dips below water.startY) and isn't
  // timber, otherwise a trestle (lattice railings + braced bents on
  // footings). Shorter ones (e.g. the little Ogilvie mill connectors) keep
  // the old slab. Roads/rails/vehicles heading along a bridge's span ride on
  // its deck (see bridgeDeckY in index.html).
  bridges: {
    truss: {
      maxSpan: 60,          // metres between stone piers
      pierThickness: 3,
      panelLength: 7,       // target panel width; rounded to an even panel count per span
      heightRatio: 7,       // truss height ≈ span / heightRatio, clamped below
      minHeight: 5, maxHeight: 9,
      camelbackSpan: 45,    // spans at least this long get a curved (Parker) top chord
      maxOverheadWidth: 16, // wider decks skip overhead lateral bracing (would look absurd)
      chordSize: 0.45, verticalSize: 0.3, diagonalSize: 0.22, lateralSize: 0.16,
    },
    fit: { bankAboveWaterM: 1.5, marginM: 14, maxHalfM: 500 },   // bridge_fit: ends land where ground rises this far above normal water, + margin
    pontoon: { freeboardM: 0.8, scowSpacingM: 4.5, scowLengthM: 2.6, scowOverhangM: 1.6, deckColor: 0x7A6A56 },   // bridge_style 'pontoon': a floating plank deck on scows (the 1870s Assiniboine crossing at Main)
    rampLength: 40,         // metres past each deck end over which roads/rails ease back to grade
    rampGrade: 0.04,        // 1:25 approach slope
    alignCos: 0.8,          // |cos| between travel direction and span to count as "on" the bridge (~37°)
    minSpan: 15,            // metres — long side below this → plain slab
    bentSpacing: 12,        // metres between trestle bents along the span
    maxLegSpacing: 6,       // metres between legs across a bent (wide decks get more legs)
    braceLevel: 4,          // metres between horizontal bracing levels on a bent
    minClearance: 4.5,      // deck underside at least this far above the lowest ground under it
    deckThickness: 0.35,
    girderDepth: 1.0,
    railingHeight: 1.1, railingPostSpacing: 2.5,
    legSize: 0.35, braceSize: 0.14, railSize: 0.1,
    batter: 0.08,           // outer-leg splay per metre of leg height
    abutmentLength: 3,
    colors: {
      steel: 0x2f3438,      // dark painted steel
      timber: 0x5b4632,     // members for wood-material bridges
      deck: 0x4a4540,
      stone: 0x8a8378,      // abutments + footings
    },
  },

  // ── River steamboats ─────────────────────────────────────────────────
  // Sternwheelers plying the Red/Assiniboine, with stack smoke and a foam +
  // Kelvin-arm wake. `boats` = how many can be out at once (by year);
  // `presence` = fraction of time each of those is on the river (linear
  // between keyframes). First boat: the Anson Northup reached Fort Garry
  // 10 June 1859 (nothing before). ~50% through the 1860s (International
  // from 1862), the 1872–78 peak (several boats), collapse after the Pembina
  // Branch rail link (Dec 1878) and CPR (1881); Assiniboine freight boom
  // 1879–85; occasional freight / excursion boats after, with Hyland's
  // excursion steamers Winnitoba (launched 7 July 1909) and Bonnitoba (1910)
  // busy until the 1915 season. Only while the river is open (CONFIG.seasons
  // ice/floes). A boat is moored at the Steamboat Landing south of Upper Fort
  // Garry through `dockedYears` (frozen in over winter, no smoke).
  steamboats: {
    presence: [[1859.43,0],[1859.44,0.5],[1869,0.5],[1872,0.9],[1878,0.9],[1879,0.6],[1882,0.45],[1886,0.3],
               [1905,0.25],[1909.5,0.25],[1909.52,0.55],[1915.7,0.55],[1916.2,0.15],[1960,0.1]],
    boats: [[1859,1],[1869.9,1],[1870,2],[1872,3],[1878.9,3],[1879,2],[1886,2],[1886.1,1],[1909.5,1],[1909.52,2],[1915.7,2],[1916.2,1]],
    dockedYears: [1859.44, 1890],
    // Share of trips that come down the Assiniboine (then continue down the
    // Red) rather than running the Red — Assiniboine boom 1879–85 (to Portage/Brandon).
    assiniboineShare: [[1859,0.15],[1878,0.2],[1879,0.55],[1885,0.55],[1887,0.3],[1900,0.15]],
    speed: { upstream: 3.0, downstream: 4.2 },   // m/s; the Red flows north, the Assiniboine east
    draft: 0.45,                                 // metres of hull below the waterline
    dock: { lon: -97.13226, lat: 49.88590, heading: 261 },   // moored against the landing's T-head; heading ° (0=N, 90=E). Bow upstream: the Assiniboine runs east (~81°) here
    // where the landing was before: until that date the docked boat lies there (Mike, 2026-11-09: the landing's dock sat 16.2 m further
    // out, down the ramp's line, until No. 4 Warehouse moved back in 1878 — tools/hbc_warehouse4.py; move day a placeholder)
    dockBefore: [{ until: '1878-03-15', lon: -97.1322806, lat: 49.8857551 }],
    colors: { hull: 0xE6E0CE, cabin: 0xF1EDE1, roof: 0x6B6255, trim: 0x3A3530, stack: 0x1E1C1A, wheel: 0x8B2A1E },
    wake: { length: 160, foamColor: 0xD9D2BF, foamAlpha: 0.45, armAlpha: 0.28, armAngleDeg: 19.5 },
    smokeTint: 0x8C8883,                         // wood-fired: greyer than the locomotives
    smoke: { puffs: 24, life: [4.5, 6.5], size0: 3, grow: 9, opacity: 0.6, rise: 2.2, interval: 0.28 },   // plume per stack: puff pool, life s, start size m, growth m, opacity, climb m/s, s between puffs
    // River centrelines (lon/lat, modern river data — water offsetZ applied),
    // derived by marching perpendicular cross-sections of wpg_rivers.geojson; then re-centred on the channel in the
    // terrain (dem.bin, below normal water), ~17 m on average — Mike, 2026-11-09: the floes hugged the Assiniboine's north shore.
    // Index order is downstream (Red south→north; Assiniboine west→Forks).
    routes: {
      red: [
        [-97.11345,49.86818], [-97.1134,49.8691], [-97.11461,49.86976], [-97.11562,49.8702], [-97.11674,49.8705], [-97.11791,49.87072],
        [-97.11912,49.87084], [-97.12035,49.87088], [-97.12158,49.87091], [-97.1228,49.87084], [-97.12404,49.87075], [-97.12528,49.87064],
        [-97.1265,49.87049], [-97.12773,49.87034], [-97.12896,49.87016], [-97.1302,49.86998], [-97.13147,49.86986], [-97.13279,49.86986],
        [-97.13409,49.87004], [-97.1353,49.87042], [-97.13635,49.87098], [-97.13704,49.87173], [-97.13736,49.87254], [-97.13758,49.87336],
        [-97.13744,49.87418], [-97.13725,49.87498], [-97.13698,49.87577], [-97.13655,49.87653], [-97.13609,49.87728], [-97.13551,49.87799],
        [-97.13486,49.87867], [-97.13411,49.87931], [-97.13332,49.87994], [-97.13262,49.88062], [-97.1319,49.88128], [-97.13114,49.88192],
        [-97.13036,49.88254], [-97.12956,49.88317], [-97.12877,49.8838], [-97.12815,49.88452], [-97.12744,49.88518], [-97.12678,49.88587],
        [-97.12599,49.88651], [-97.12565,49.88732], [-97.12569,49.88813], [-97.12582,49.88893], [-97.12612,49.88971], [-97.12666,49.89042],
        [-97.12736,49.89109], [-97.12795,49.89181], [-97.12847,49.89255], [-97.12908,49.89325], [-97.12973,49.89395], [-97.13034,49.89466],
        [-97.13089,49.89539], [-97.13127,49.89619], [-97.13139,49.897], [-97.13113,49.8978], [-97.13059,49.89851], [-97.12976,49.89909],
        [-97.12875,49.89952], [-97.12765,49.89989], [-97.12655,49.90023], [-97.12536,49.90043], [-97.12421,49.90062], [-97.12301,49.9006],
        [-97.12176,49.90052], [-97.12051,49.90047], [-97.11926,49.90039], [-97.11801,49.90031], [-97.11677,49.90022], [-97.11551,49.90015],
        [-97.11425,49.9001], [-97.11293,49.90005], [-97.11161,49.90023], [-97.11033,49.90052], [-97.1093,49.90114], [-97.10871,49.90195],
        [-97.1086,49.90279], [-97.10896,49.90359], [-97.10985,49.90416], [-97.11093,49.90452], [-97.11202,49.90487], [-97.11323,49.9051],
        [-97.11439,49.90546], [-97.11553,49.90581], [-97.11665,49.9062], [-97.11767,49.90671], [-97.11868,49.9072], [-97.11967,49.90769],
        [-97.12067,49.90818], [-97.12167,49.90869], [-97.12264,49.9092], [-97.12361,49.90972], [-97.12453,49.91028], [-97.12541,49.91088],
        [-97.12609,49.9116], [-97.12664,49.91236], [-97.12673,49.91319], [-97.12703,49.914], [-97.12674,49.91484], [-97.12692,49.9152],
      ],
      assiniboine: [
        [-97.16943,49.8764], [-97.1683,49.87698], [-97.1672,49.87736], [-97.16616,49.87782], [-97.16505,49.87816], [-97.16398,49.87846],
        [-97.1628,49.87832], [-97.16173,49.87801], [-97.16088,49.87747], [-97.16029,49.87677], [-97.15978,49.87604], [-97.15919,49.87531],
        [-97.15852,49.8746], [-97.15754,49.87398], [-97.15628,49.87362], [-97.15488,49.87358], [-97.1536,49.87393], [-97.15268,49.87457],
        [-97.15239,49.87541], [-97.15279,49.87621], [-97.15312,49.87698], [-97.1536,49.87771], [-97.15438,49.87833], [-97.15502,49.87907],
        [-97.15507,49.87994], [-97.15443,49.88067], [-97.15332,49.88106], [-97.15219,49.88136], [-97.15103,49.88155], [-97.14978,49.88152],
        [-97.14852,49.88157], [-97.14727,49.88162], [-97.14601,49.88166], [-97.14473,49.88179], [-97.14349,49.88199], [-97.14228,49.88227],
        [-97.1411,49.88262], [-97.14005,49.8831], [-97.13901,49.88356], [-97.13801,49.88403], [-97.13698,49.88447], [-97.13588,49.88484],
        [-97.13476,49.88515], [-97.13358,49.88537], [-97.13235,49.8855], [-97.13115,49.88563], [-97.12991,49.88554], [-97.12863,49.88553],
      ],
    },
  },

  // ── Road history ────────────────────────────────────────────────────
  // segments: segment_id (wpg_roads_streetcar.geojson) → [born, died] ISO
  //   dates (null = open), intersected with the usual nearby-building span.
  // extra: period roads that aren't in the modern data — lon/lat path.
  // Main St ran through the site of Upper Fort Garry's east wall/bastions,
  // which came down at the start of 1881 (Main St straightened, 1881–82);
  // until then the road went round the outside of the east wall.
  // Outer streets (tools/outer_roads.py road_born): every street past the hand-built city, from the year of the buildings
  // beside it, drawn within radiusM of downtown in fewer, longer pieces (sampleStep m)
  roads: { outer: { radiusM: 14000, sampleStep: 30 } },

  roadHistory: {
    // Early streets wander: a smooth displacement field (amp metres) that fades out
    // between fromYear and toYear as the town straightens its streets. amp 0 = off.
    bend: { amp: 7, fromYear: 1880, toYear: 1905, corner: 12 },   // corner = how far back (m) the inside of junction corners is filled
    segments: {
      12728: ['1881-01-01', null],   // Main St, bridge head → through the SE wall
      12729: ['1881-01-01', null],   // Main St, through the NE bastion → north
      // Southwest Transitway (buses only: autos.busOnlyRoads). Stage 1, Main/Stradbrook to Jubilee, opened April 2012; stage 2,
      // Jubilee south along the rail line to the U of M, April 2020 — both dates from memory, not checked. The roll-neighbour
      // years it had (1919–1970) were wrong.
      25816: ['2012-04-08', null], 25823: ['2012-04-08', null], 25828: ['2012-04-08', null], 25829: ['2012-04-08', null],
      25830: ['2012-04-08', null], 25831: ['2012-04-08', null], 27293: ['2012-04-08', null], 27294: ['2012-04-08', null],
      28156: ['2020-04-12', null], 28157: ['2020-04-12', null],
      // Midtown Bridge, officially opened 15 September 1955 (MHS, mhs.mb.ca/docs/sites/midtownbridge.shtml; the City's bridge
      // chronology says 1954), and Donald St from its north end; northbound Donald diverted onto Smith (the curve, 14991) when
      // the Donald/Smith pair went one-way, Sunday 27 June 1954 (Mike; Free Press, June 1954, via westenddumplings.blogspot.com)
      // Assiniboine Ave's east end (9757 through Upper Fort Garry's walls and grounds, 9758 west from them to about Fort St):
      // only once the fort was gone — the walls 1881, the last of it (the HBC store) 1882 (building_history); Mike, 2026-11-09:
      // it showed from the fort's own 1835 buildings
      9757: ['1882-06-01', null], 9758: ['1882-06-01', null],
      13311: ['1955-09-15', null], 10947: ['1955-09-15', null], 14991: ['1954-06-27', null],
      // Memorial Blvd (Mike, 2026-11-19: drawn from the 1880s). Portage → St Mary opened 18 Nov 1926 (MHS Transactions 3,
      // transportation.shtml); St Mary → Broadway first listed in the 1928 directory (Manitoba History 51, broadwaysite.shtml) —
      // PLACEHOLDER 1928-01-01; the rolls end buildings on its line in 1931. Buildings on it die the year before
      // (tools/memorial_blvd_2026_11_19.py)
      22874: ['1926-11-18', null], 13284: ['1926-11-18', null], 13283: ['1928-01-01', null], 13282: ['1928-01-01', null],
    },
    extra: [
      { name: 'Main St detour east of Upper Fort Garry', born: null, died: '1881-01-01', width: 9,
        path: [[-97.13347,49.88643],[-97.13290,49.88668],[-97.13280,49.88700],[-97.13370,49.88772],[-97.13446,49.88808]] },
      // Mike, 2026-11-16 (1900 photo): a street E–W through the lot north of the city market, Princess to King, 23 m north of the
      // market hall and parallel to it. Born unknown; gone with the market (1964) — PLACEHOLDER; no building ever stands on it.
      { name: 'Street north of the city market', born: null, died: '1964-07-01', width: 8,
        path: [[-97.141055,49.900067],[-97.139929,49.899705]] },
    ],
  },

  // ── Window lights through the night ─────────────────────────────────
  // litShare of windows are lit after dark; of those above the ground floor,
  // `lateness` (by clock hour, the TIME slider runs 04:00–22:00) are switched
  // off — each window at its own random point, so buildings darken gradually
  // and are mostly dark by the small hours. Ground floors stay lit.
  nightLights: {
    litShare: 0.62,
    lateness: [[4,0.85],[5.5,0.85],[6.5,0.55],[8,0.3],[17,0],[20,0.1],[22,0.45]],
    paneCellM: 2.2,            // real glass panes: windows hashed on this grid
  },

  // ── Street lights ───────────────────────────────────────────────────
  // First electric arc street lamps: Main St, October 1882 (Manitoba
  // Electric Light & Power, P.V. Carroll); the North West Electric Light &
  // Power Co. lit the streets from June 1883 (MHS). Arc lamps on tall poles
  // at intersections from arcFrom; smaller lamp posts along the blocks from
  // postsFrom (approximate). Heads glow and the ground under them is lit
  // (additive discs) after dark — no real lights, so they're cheap.
  streetLights: {
    arcFrom: '1883-06-01',
    postsFrom: '1908-01-01',
    radius: 2600,              // metres from the scene origin
    spacing: 45,               // metres between block lamps (alternating sides)
    poolOpacity: 0.55,
    arc:  { height: 9.0, arm: 1.6, headSize: 0.32, color: 0x2A2622, glow: 0xF2F0FF, poolRadius: 16 },   // arc light: bluish white
    post: { height: 4.6, arm: 0.5, headSize: 0.24, color: 0x1E2A22, glow: 0xFFD49A, poolRadius: 9 },     // incandescent: warm
    // outer streets: modern davit ("cobra-head") lights, one side, from `from` (or the street's year); sodium orange from
    // sodiumFrom, LED white from ledFrom. Drawn within drawM of the camera (rebuilt as it moves)
    outer: { from: 1950, spacing: 55, height: 9.0, arm: 2.2, headSize: 0.3, color: 0x8A8E90, poolRadius: 14, drawM: 2200,
             glow: 0xF0EEE6, sodiumFrom: 1972, sodium: 0xFFB45A, ledFrom: 2016, led: 0xF4F6FF },
  },

  // ── Parades (recorded dates) ────────────────────────────────────────
  // A marching column (band in front, flags) loops the route all day, with
  // crowds lining both sidewalks. Slow play lingers on parade days like
  // storms (timeline.events). Routes are lon/lat along the street
  // centrelines; halfWidth = metres from centreline to where crowds stand.
  parades: {
    routes: {
      mainFromCPR: [[-97.13454,49.90449],[-97.13503,49.90362],[-97.13585,49.90258],[-97.13661,49.90163],[-97.13734,49.90077],
                    [-97.13792,49.90008],[-97.13853,49.89938],[-97.13921,49.89858],[-97.13885,49.89706],[-97.13848,49.89553]],
      cityHallToPortage: [[-97.13853,49.89938],[-97.13921,49.89858],[-97.13885,49.89706],[-97.13848,49.89553],[-97.13982,49.89501],
                    [-97.14227,49.89411],[-97.14472,49.8932],[-97.14718,49.8923],[-97.14962,49.8914]],
    },
    halfWidth: 15,
    speed: 1.3,                 // m/s marching
    decor: { spacing: 30, poleHeight: 7, colors: [0xB02020, 0xF2F2F2, 0x1A3A8A] },   // flag poles + pennant strings along the route
    fadeIn: { crowdSeconds: 4, flagStepSeconds: 0.06, rankStepSeconds: 0.04 },   // staggered arrival
    trafficClearM: 25,         // streetcars/carts this close to the route are off the street during a parade
    list: [
      { date: '1885-07-15', to: '1885-07-17', route: 'mainFromCPR', marchers: 400, uniforms: [0x1E2E22, 0x9A2A22, 0x1A1C22], crowd: 1600,
        note: 'North West Field Force returns from the 1885 Resistance — the 17th: "the biggest day Winnipeg has ever seen"' },
      { date: '1914-08-06', route: 'cityHallToPortage', marchers: 350, uniforms: [0x2A3A2A], crowd: 2000, kilts: true,
        note: '79th Cameron Highlanders parade before 50,000, two days after war is declared' },
      { date: '1914-08-23', route: 'cityHallToPortage', marchers: 400, uniforms: [0x6E6446], crowd: 1800, kilts: true,
        note: 'The 79th Cameron Highlanders leave Winnipeg for Valcartier' },
      { date: '1918-11-11', route: 'cityHallToPortage', marchers: 500, uniforms: [0x6E6446], crowd: 2200,
        note: 'Armistice — 3,000 in uniform march from Market Square past City Hall to Portage and Main' },
      { date: '1919-03-24', route: 'cityHallToPortage', marchers: 450, uniforms: [0x6E6446], crowd: 1800, kilts: true,
        note: 'The 43rd Cameron Highlanders come home, parade, and march to Minto Armoury for discharge' },
      { date: '1924-06-18', route: 'cityHallToPortage', marchers: 450, uniforms: [0x6E6446, 0x2A3450, 0x1A2A4A], crowd: 3000,
        note: "Winnipeg's 50th anniversary (Jubilee) parade, a civic holiday — bands and floats (CPR, HBC, Rotary, the Icelandic community …) on Main Street and Portage Avenue" },
      { date: '1942-02-19', route: 'cityHallToPortage', marchers: 250, uniforms: [0x3A3A3A, 0x6E6446], crowd: 1600,
        note: 'If Day — mock Nazi occupation, then the Victory Bond parade down Portage ("It MUST Not Happen Here!")' },
      { date: '1945-05-08', route: 'cityHallToPortage', marchers: 400, uniforms: [0x6E6446, 0x2A3450], crowd: 2400,
        note: 'VE Day — crowds at Portage and Main' },
      { date: '1945-08-14', route: 'cityHallToPortage', marchers: 300, uniforms: [0x6E6446, 0x2A3450], crowd: 2600,
        note: 'VJ Day — "a jammed Portage Avenue and Main Street … well on past midnight"' },
    ],
  },

  // ── Mosquitoes ──────────────────────────────────────────────────────
  // Faint swirling specks over still water (Brown's Creek, while it exists),
  // only visible within `fade` metres. seasonDays = day-of-year ramp
  // [start, full, full-until, end] (≈ May 20 · Jun 10 · Aug 10 · Sep 5).
  mosquitoes: {
    perAnchor: 40, maxAnchors: 2400,   // (was 400 — the early creeks pushed the oxbow's anchors past the cap, so its clouds never drew)
    color: 0x121212, opacity: 0.8,
    fade: [30, 160],          // metres from the camera: fully drawn inside the first, gone by the second
    cloud: { puffs: 4, size: 4.5, opacity: 0.2, maxPx: 140, fade: [40, 260], color: 0x1A1816 },   // the smoky band over standing water, ~1–3 m up: puffs per anchor, metres across, peak opacity, px cap, fade distances, colour
    sizeK: 60, size: [1.6, 3.6],   // point size in px = sizeK/distance, clamped (× pixel ratio) — was 26/d clamped to 1–2.2 px: easy to miss
    seasonDays: [140, 161, 222, 248],
    wetBoost: 0.8,            // × (1 + wet) in wet summers (seasons.moisture)
    dayLevel: 0.35, duskBoost: 1.6,
  },

  // ── Postcard views ──────────────────────────────────────────────────
  // data/postcard_views.json (optional) — see tools/postcard_views_FORMAT.md.
  // A badge shows when the camera is within matchRadiusM of a card's
  // viewpoint and looking within matchAzDeg / matchElDeg of its heading /
  // pitch; key P (or the badge) opens the list; "On this date" lists cards
  // dated within sameDateDays of the viewer's date. jumpDate: "go to view"
  // also sets the viewer to the card's date. fov = vertical degrees.
  postcards: {
    file: './data/postcard_views.json',
    artifactFile: null,   // './data/artifact_views.json' once FastForward exports photos etc. (kind, date_type) — then used instead of `file` (null: no 404 while it doesn't exist)
    matchRadiusM: 40, matchAzDeg: 35, matchElDeg: 25,
    nearbyRadiusM: 400, listMax: 8, matchListMax: 20, sameDateDays: 7,   // listMax = nearby rows; matchListMax = matching rows
    defaultHeightM: 2.5, defaultOpacity: 0.5, jumpDate: true,
    // Photo era (year_low..year_high): a card matches a view only while the viewer's
    // year is inside it (± dateSlackYears); cards with no years match any era.
    // Records farther than maxDistanceKm from the model are skipped as bad data.
    eraFilter: true, dateSlackYears: 2, maxDistanceKm: 500,
    checkEveryMs: 250,
  },

  // ── Utility poles and wires (walk mode only, around the camera) ──────
  // Telegraph reached the settlement in 1871 (Main St here); Winnipeg's
  // first telephone exchange 1881 — early lines ran roof to roof, poles only
  // "when the phone people ran out of roofs" (MHS) — and electric light
  // 1882–83: poles on the major streets from majorFrom, every street from
  // allFrom (approximate).
  // Tilt-shift depth of field, on by default (?dof=0 or the Advanced button turns it off; ?dof=2 doubles the strength): band = share of the screen height kept sharp around the middle, maxBlurPx = blur radius at the
  // top/bottom edge (x ?dof strength), fadeAglM = [camera height above ground where it starts, where it is full].
  dof: { band: 0.18, maxBlurPx: 9, fadeAglM: [25, 90] },
  // Front view (Advanced button or V; Shift+V flips the side): an orthographic elevation of the fronts across the street. heightM = visible height (wheel zooms), distM = camera distance (only matters for fog/haze/labels), elevDeg = 0 level; >0 tilts down (side walls then show).
  frontView: { heightM: 70, distM: 150, elevDeg: 0, clipM: 0, farM: 110 },   // clipM: where the clip plane sits, metres from the street centreline towards the fronts (0 = the centre line); farM: nothing further than this behind that plane is drawn (about a city block)

  utilityPoles: {
    telegraphFrom: 1871.85, majorFrom: 1882, allFrom: 1900,
    majorStreets: ['Main','Portage','Provencher','Broadway','Notre Dame','William','Logan','Higgins','Princess','Market','Bannatyne','McDermot','Graham','Donald','Fort','Garry','Kennedy','Selkirk'],
    wires: { telegraph: 2, major: 4, all: 8 },
    radius: 350, rebuildDistance: 90,
    orbitMaxAltitude: 120,     // the orbit camera also shows poles/wires when it is within this height of the ground (walk mode always does)
    spacing: 38, kerbOffset: 1.0, streetInset: 3,   // streetInset: metres the poles stand out into the street from the kerb line (Mike, 2026-12-10)
    height: 9.5, armLength: 2.2,
    mainStreet: { from: 1900, height: 13, arms: 12, armFromM: 6.5 },   // Main St poles (Mike, 2026-12-10, photos ~1902): ~4 floors tall, 12 cross-bars from 2 floors up to the top; the year it starts is a GUESS (allFrom)
    sag: 0.7, sagSegments: 4,
    color: 0x5A4A3A, wireColor: 0x1A1816,
    // Downtown (ring: lon,lat — the Assiniboine to the CPR main line, Balmoral/Memorial to the Red) the wires went underground
    // street by street between from and to (each street's year hashed from its name). Years are a GUESS — not checked.
    // newFrom: streets first built in or after this year never get poles — newer subdivisions had their wires underground from
    // the start (Mike, 2026-10-26: "my guess would be in the 1960s"; the year is a GUESS). A street's year is its road_born (outer
    // streets) or its first nearby building's.
    underground: { from: 1955, to: 1975, ring: [[-97.1530, 49.8835], [-97.1280, 49.8835], [-97.1280, 49.9060], [-97.1530, 49.9060]], newFrom: 1965 },
  },

  // ── Event cues ──────────────────────────────────────────────────────
  // When a parade or a fire starts, a pulsing column of light rises over it
  // for a few seconds so you can find it; the caption under the date bar
  // names it — click it to fly there.
  cues: { beacon: true, beaconHeight: 160, beaconRadius: 7, beaconSeconds: 6, beaconOpacity: 0.35 },

  // ── Street name labels (L key) ──────────────────────────────────────
  // Names painted flat along the road for streets near the camera. Summer: summerColor lettering with a winterColor outline; once snow lies (cover ≥ 0.5) the two swap.
  streetLabels: {
    radius: 380, max: 140,        // metres from the camera; labels at once (nearest win)
    spacingM: 160, minSegM: 25,   // min gap between labels of one street; shortest road segment worth labelling
    heightShare: 0.28, minHeightM: 2, maxHeightM: 5, maxLengthM: 70,   // letter height = road width × share (clamped); longest label
    lift: 0.4,                    // above the road surface (m)
    moveM: 60,                    // rebuild after the camera moves this far
    summerColor: 0xf2efe6, winterColor: 0x1a1814,
  },

  // ── Shantytown in the CNR East Yards ────────────────────────────────
  // Ramshackle huts and cabins beside the yard tracks (areaWorld = world
  // x0,z0,x1,z1 box around the East Yards at the Forks). Each goes up in
  // `years`, lasts `lifeYears`, and is displaced early by any building built
  // within buildingClearM.
  shanties: {
    // areaWorld = world x0,z0,x1,z1: the East Yards at the Forks plus open ground west
    // and north of them. Huts go on the open ground in siteWorld, openClearM from any track, up
    // to permanentClearM from any permanent structure that stands at the time; each
    // stands `lifeYears` and is displaced early when a permanent building is built
    // within permanentClearM.
    areaWorld: [-700, -700, 900, 1100],
    count: 170,                            // was 70 — more huts (the clearance rules still thin them out)
    siteWorld: [0, 590, 340, 790],         // where the huts stand: the open ground between the sidings (world x0,z0,x1,z1)
    openClearM: 25,                        // and at least this far from any track
    years: [1882, 1938], lifeYears: [4, 18],
    minSpacingM: 7, permanentClearM: 100,
    size: [2.4, 4.2],
    colors: [0x6A6058, 0x5A4E42, 0x7A6E60, 0x4A4440, 0x6E5A44, 0x3A3632],
  },

  // ── Domestic animals ────────────────────────────────────────────────
  // Horses, cows, pigs, chickens, dogs, cats. Only the animals near the camera exist (cells of 80 m, generated on demand, deterministic).
  // Where they live:
  //  • households: every dwelling-sized building (unnamed / "dwg" / street-address names, >= minDwellingM2) holds `household` people;
  //    animals per building = perCapita(species, year) x household x classWeights[class][species]. Each candidate animal has a fixed
  //    random threshold, so the count rises and falls with the curve and a given animal comes and goes consistently.
  //  • stables (name match): one horse per m2PerHorse of floor, scaled by `occupancy` (the motor age empties them); dairies likewise with cows.
  //  • shops: now and then a horse tied at the kerb (hitched).
  //  • sites: fenced/marked areas stocked by area (the log pen west of Upper Fort Garry, the stock yards, the abattoir), by month of the year.
  // Who is outdoors depends on the hour, snow and storms (`outdoors`): hens roost at night, cows are stabled in winter, and so on.
  // THE RATES ARE ESTIMATES, not census figures (no Winnipeg livestock counts found): shaped from general Prairie/Canadian urban history —
  // horses peak 1900-1920 and collapse after 1925; the family cow and pig leave town by about 1910; chickens and pets stay.
  animals: {
    enabled: true,
    density: 0.1,                 // overall multiplier on every animal count (households, stables, hitched horses, sites); 1 = the full estimates below
    household: 5,                 // people per dwelling-sized building (Winnipeg 1881: 4.6, 1901: 4.9 by building count in the data)
    minDwellingM2: 30,            // smaller unnamed buildings are sheds / outhouses: no animals
    radius:  { horse: 320, cow: 420, pig: 260, dog: 230, cat: 150, chicken: 130 },   // m from the camera
    max:     { horse: 260, cow: 260, pig: 120, dog: 160, cat: 160, chicken: 420 },   // simultaneous per species (nearest win)
    cellM: 80,
    speed:   { horse: 0.9, cow: 0.55, pig: 0.6, dog: 1.3, cat: 0.8, chicken: 0.5 },  // m/s walking
    idleSeconds: { horse: [6, 25], cow: [8, 35], pig: [5, 20], dog: [3, 18], cat: [6, 40], chicken: [1, 5] },
    wander:  { horse: 10, cow: 14, pig: 6, dog: 14, cat: 12, chicken: 7 },           // m around home (households)
    perCapita: {                  // per person, [year, rate] keyframes (linear between)
      horse:   [[1850, 0.30], [1875, 0.20], [1890, 0.06], [1912, 0.035], [1925, 0.02], [1940, 0.005], [1960, 0]],   // household-owned (draymen, doctors, buggies); stables add theirs
      cow:     [[1850, 0.35], [1875, 0.25], [1890, 0.10], [1905, 0.03], [1915, 0.008], [1930, 0.002], [1960, 0]],
      pig:     [[1850, 0.30], [1875, 0.15], [1895, 0.04], [1910, 0.008], [1930, 0]],
      chicken: [[1850, 1.00], [1880, 0.80], [1900, 0.50], [1920, 0.35], [1940, 0.25], [1960, 0.10]],
      dog:     [[1850, 0.20], [1880, 0.14], [1900, 0.11], [1930, 0.10], [1960, 0.10]],
      cat:     [[1850, 0.10], [1880, 0.12], [1900, 0.13], [1930, 0.15], [1960, 0.17]],
    },
    classWeights: {               // x the per-capita rate (people per building x weight)
      dwelling:   { horse: 1, cow: 1, pig: 1, chicken: 1, dog: 1, cat: 1 },
      shop:       { chicken: 0.1, dog: 0.3, cat: 0.6 },
      industrial: { dog: 0.2, cat: 0.5 },
      stable:     { chicken: 0.3, dog: 0.6, cat: 1 },
      dairy:      { chicken: 0.5, dog: 1, cat: 1 },
    },
    classMatch: {                 // building name (case-insensitive regex) -> class; unnamed / "dwg" / address names = dwelling
      shed:       'w\\.?c\\.?$|stairs|shed|privy|outhouse|garage|chimney|^tank|platform|coal',
      stable:     'stable|livery|\\bbarn\\b|cartage|dray|express|feed|riding',
      dairy:      'dairy|creamery',
      industrial: 'mill|factory|works|foundry|lumber|elevator|warehouse|brewery|packing|iron|storage|plant|yard',
    },
    stable: {
      m2PerHorse: 20, maxPerBuilding: 40, m2PerCow: 10,
      occupancy: [[1850, 1], [1915, 1], [1925, 0.7], [1935, 0.4], [1945, 0.2], [1955, 0.08], [1960, 0.04]],   // share of stalls filled (milk and bread horses lasted into the 1950s)
    },
    // A family cow in a house's backyard stable / carriage house: a small plain "stable" (nameMatch, under maxM2) with a dwelling within houseWithinM holds one with this probability by year. Stables inside commercial buildings ("restaurant and stable", liveries, hotels) hold horses only.
    backyardCow: { maxM2: 120, nameMatch: '^\\s*(stables?|carriage house|barn)\\s*$', houseWithinM: 35, curve: [[1850, 0.6], [1900, 0.45], [1915, 0.3], [1930, 0.15], [1938, 0.08], [1946, 0.02], [1952, 0]] },   // estimate: some homes kept a cow into the 1930s
    hitched: { chance: 0.10, years: [1850, 1930] },    // share of shops with a horse tied at the kerb
    outdoors: {                   // share outdoors, by species: day / night / in snow (x) / in a storm (x)
      horse:   { day: 0.55, night: 0.04, snow: 0.8, storm: 0.3 },
      cow:     { day: 0.9,  night: 0.12, snow: 0.2, storm: 0.3 },
      pig:     { day: 0.9,  night: 0.2,  snow: 0.4, storm: 0.3 },
      dog:     { day: 0.8,  night: 0.25, snow: 0.6, storm: 0.2 },
      cat:     { day: 0.4,  night: 0.6,  snow: 0.4, storm: 0.1 },
      chicken: { day: 1.0,  night: 0,    snow: 0.15, storm: 0.15 },
    },
    dayHours: [6, 19],
    // Marked areas. Shape: a fence feature by name (fenceMatch) or a data/early_yards.json entry by name (yardMatch).
    // m2Each = area per animal; mix = species shares; monthly = share of capacity present Jan..Dec; from/to override the feature's own dates.
    sites: [
      { name: 'Pen west of Upper Fort Garry', fenceMatch: 'livestock', mix: { cow: 0.55, horse: 0.35, pig: 0.10 }, m2Each: 130, maxN: 90 },
      { name: 'Stock yards', yardMatch: '^stock yards', mix: { cow: 0.80, pig: 0.12, horse: 0.08 }, m2Each: 22, maxN: 450,
        monthly: [0.35, 0.35, 0.35, 0.4, 0.5, 0.55, 0.65, 0.8, 1, 1, 0.85, 0.5] },    // fall run: cattle shipped in Sept-Nov
      { name: 'Abattoir', yardMatch: 'abb?att?oir|slaughter', mix: { cow: 0.5, pig: 0.5 }, m2Each: 35, maxN: 60, monthly: [0.6, 0.6, 0.6, 0.7, 0.7, 0.7, 0.7, 0.8, 1, 1, 0.9, 0.7] },
      // more: { name, poly: [[lon, lat], ...] | circle: { lon, lat, r }, from: 1900, to: 1930, mix, m2Each, maxN, monthly }
    ],
    colors: {                     // coat colours (picked per animal)
      horse:   [0x7A4A2A, 0x9A5A2A, 0x2A2420, 0xA8A49A, 0x5A3A22, 0x8A6A44],
      cow:     [0x3A2F28, 0x8A4A2A, 0xD8D0C0, 0x5A3A28, 0xB89A78],
      pig:     [0xD8A090, 0xC08878, 0xE0B8A8, 0x4A3A34],
      dog:     [0x8A6A44, 0x2A2420, 0xD8D0C0, 0x6A5030, 0x9A8A70],
      cat:     [0x5A5048, 0x2A2420, 0xC89A60, 0xD8D0C0, 0x8A8078],
      chicken: [0xB8683A, 0xE8E0D0, 0x5A3A28, 0x2A2420, 0xC8A060],
    },
  },

  // ── Automobiles ─────────────────────────────────────────────────────
  // First cars in Winnipeg c. 1901–03; common by the 1910s–20s. count =
  // cars on the road by year (around the camera — they respawn within
  // spawnRadiusM). Early: tall, boxy, mostly black; from modernFrom:
  // lower, longer, coloured. Speeds m/s (stylised).
  autos: {
    count: [[1902,0],[1905,3],[1912,20],[1920,45],[1930,70],[1945,95],[1955,140],[1975,170],[2000,190],[2026,200]],
    max: 200, scale: 1,
    spawnRadiusM: 900,
    modernFrom: 1928,
    speedEarly: 6, speedLate: 10,
    colorsEarly: [0x141414, 0x1E2A3A, 0x3A1E1E, 0x2A3A2A],
    colorsLate:  [0x141414, 0x5A6E8A, 0x7A2A24, 0x2E4A3A, 0xB8B0A0, 0x8A7A5A, 0x3A4A6A],
    colorsModernFrom: 1990,    // from here mostly white, silver, grey and black
    colorsModern: [0xE8E8E4, 0xB4B8BC, 0x6A6E72, 0x141414, 0x1C1C1E, 0xD8D8D4, 0x8A1E1E, 0x2A3E66],
    // Other vehicles: share of all autos by year (interpolated; 0 before the first year). Dimensions in buildAutoTypes (index.html).
    // Bus colours and the shares are guesses. Buses sound like a diesel bus from audio.vehicleEras.busFrom.
    busway: { perKm: 1.6, max: 24 },   // buses that only run the busOnlyRoads, per km of it open that year (both directions; Mike: "it should be busy with buses")
    busOnlyRoads: ['Southwest Transit Corridor'],   // st_name: buses only — cars, vans, trucks never spawn on or turn into these (Mike, 2026-10-26)
    types: {
      pickup: { share: [[1925,0],[1930,0.04],[1955,0.1],[1985,0.14],[2026,0.18]] },
      van:    { share: [[1955,0],[1960,0.02],[1985,0.08],[2026,0.07]], colors: [0xE8E6E0, 0xE8E6E0, 0xB8B0A0, 0x2A3A5A, 0x6A6E72] },
      truck:  { share: [[1912,0],[1918,0.04],[1950,0.06],[2026,0.05]], boxColor: 0xE6E6E0 },   // delivery box trucks
      bus:    { share: [[1918,0],[1925,0.015],[1960,0.03],[2026,0.03]], color: 0xE4E2DA, windowColor: 0x1C2228 },
    },
  },

  // ── Snow clearing (index.html tickSnowCrew) ─────────────────────────
  // Mike, 2026-10-28: from 1960, while a blizzard's snow lies on the streets (storms.snowpack: freshFullCm, streetHalfDays),
  // Cat-yellow front-end loaders pile the snow on the corner lots of intersections near the camera and graders run the
  // streets (a cleared strip and a windrow on the right, fading behind them); most other traffic stays off the streets.
  // Counts scale with how much fresh snow there is. Lights: ground pools at night, beams seen in the falling snow.
  snowClearing: {
    from: 1960,
    minFresh: 0.12,            // no crews below this much fresh snow on the streets (0-1)
    stormTrafficCut: 0.97,     // share of the autos off the streets during the blizzard itself (any year)
    trafficCut: 0.85,          // … and while the streets lie white after it (season.fresh)
    stuck: { max: 14, radiusM: 450, untilFresh: 0.25 },   // cars caught by the storm, drifted in on the kerbs near the camera; dug out below untilFresh
    beamOpacity: 0.16,         // the light beams (additive) at night in falling snow
    poolOpacity: 0.85,         // the lit ground ahead, at night
    loader: { max: 6, radiusM: 380, speed: 2.4, reverseSpeed: 2.0 },   // within radiusM of the camera; m/s
    grader: { max: 4, radiusM: 600, speed: 3.6, trailStepM: 1.6, trailSeconds: 6, trailPieces: 240, clearedColor: 0x77736E },
  },

  // ── Fire engines ────────────────────────────────────────────────────
  // Run in along the nearest street when a building catches fire and park
  // there until it's out. Winnipeg: volunteer brigade 1874 (from); first
  // motorised apparatus 1910 (a Webb hose wagon); all first-line apparatus
  // motor by 1929; last fire horses sold 1934 (Winnipeg Firefighters
  // Museum). Red lamps on apparatus from the 1930s, rotating beacons from the
  // late 1940s (approximate, North American practice). Not shown in the
  // fast timeline modes.
  fireEngines: {
    from: 1874,
    motorFrom: 1910,
    motorShare: [[1910,0.05],[1920,0.4],[1929,0.95],[1934.5,1]],
    lightsFrom: 1930, beaconFrom: 1946, sirenFrom: 1915,
    approach: 180,             // metres driven in along the street
    horseSpeed: 6, motorSpeed: 11,
    maxPerFire: 3, maxRoadDistance: 40,
    stayUntil: 0.8,            // fraction of the fire window they stay for
    hose: { drops: 70, color: 0xCFE6F5, size: 0.3, arc: 0.16, speed: 14, spread: 0.7, standoff: 6, minStandoff: 8 },   // parked engines: a fireman at the end of a hose plays a stream on the flames (arc = rise as a share of the throw; speed m/s; spread = scatter in m at the far end; standoff = metres beyond the fire's edge)
    red: 0xA8201A,
  },

  // ── Floating docks ──────────────────────────────────────────────────
  // Flat (floors ≤ 0.2) river structures named dock / landing / wharf / pier
  // are pulled out of the merged city mesh and ride the river level. In a
  // major flood they break loose and drift downstream (spinning slowly),
  // and are rebuilt once the river is back down. Levels are real metres
  // above normal (same as the flood label).
  docks: {
    freeboard: 0.35,           // deck height above the water
    thickness: 0.55,
    color: 0x7A6448,
    breakAboveMetres: 4.5,
    replaceBelowMetres: 2.0,
    driftSpeed: 1.8,           // m/s downstream
    spin: 0.06,                // rad/s while adrift
  },

  // ── Small craft ─────────────────────────────────────────────────────
  // Canoes (birchbark to ~1900, painted canvas after), HBC York boats
  // (Red River brigades, fading out once steamboats took the freight, gone by
  // the late 1870s), rowboats / skiffs (pleasure boating from the 1870s;
  // Winnipeg Rowing Club 1881) and gasoline launches (from ~1905). Each boat
  // works a stretch of river back and forth, off the centreline. Open water
  // only. count = [[year, boats], …] (linear, rounded).
  smallCraft: {
    canoe:   { count: [[1850,6],[1880,3],[1900,4],[1960,5]],  speed: 1.3, length: 5.2, beam: 0.9,
               birchUntil: 1900, birch: 0x9A7A52, canvas: [0x2E5E3A,0x8B2A1E,0xC9B98F,0x2A4A6A,0x6E6A5E] },
    york:    { count: [[1850,2],[1865,2],[1872,1],[1878,0]],     speed: 1.1, length: 12, beam: 3.0, color: 0x7A5E3E, sail: 0xE2DCC8 },
    rowboat: { count: [[1868,0],[1882,3],[1912,5],[1935,3],[1960,2]], speed: 0.9, length: 4.4, beam: 1.3,
               colors: [0xE6E0CE,0x3E5A6E,0x7A5E3E,0x8B2A1E] },
    launch:  { count: [[1904,0],[1910,2],[1930,3],[1960,3]],      speed: 3.5, length: 8, beam: 2.1, color: 0xEDE8DA, cabin: 0x7A5E3E },
    // the Forks water taxis / water buses (Splash Dash): from the 1990s, today — stretches through the Forks on both rivers
    // (start year and colours a guess)
    waterTaxi: { count: [[1990,0],[1991,2],[2005,4],[2026,4]], speed: 4.0, length: 7.5, beam: 2.7, color: 0xF2F0EA, canopy: 0x2A5C9A,
                 river: ['red', 'assiniboine'], stretch: [900, 2200], through: [-97.1295, 49.8868] },
    redShare: 0.65,          // share on the Red (rest on the Assiniboine)
    stretch: [350, 1400],    // metres of river each boat works back and forth
    rower: 0x2A2622,         // people
  },

  // ── Ferries ─────────────────────────────────────────────────────────
  // Crossings before the bridges. lon/lat = a point mid-river on the crossing
  // (midpoints of the landings in trees.ferries, which keep the banks clear);
  // the ferry runs perpendicular to the river there, bank to bank.
  //  • Winnipeg–St Boniface (Red): scow ferry by the 1860s (Duncan
  //    Macdougall). Begg, Ten Years in Winnipeg (1879): in spring 1873 it
  //    was "situated at the mouth of the Assiniboine" (p83) and by autumn
  //    1873 had been moved to the foot of Notre Dame Street (p89; the month
  //    is a guess); McLane's government steam ferry from summer 1875 (p117;
  //    its look is unknown — drawn like the Adelaide); Robert Tait's steam
  //    ferry Adelaide (side-wheel double-ender, 90×30 ft) from 9 June 1878,
  //    replacing "the ponderous old affair" (p190); ended when the Broadway
  //    Bridge opened 16 Apr 1882. (Start year approximate — "1860s".)
  //  • Point Douglas (Red): established 27 June 1872 (Begg p66), at or near
  //    where the railway bridge would cross — put on the Louise Bridge line,
  //    ended by that bridge (1881). Position a guess.
  //  • Assiniboine, just below Upper Fort Garry (Main St line): replaced by
  //    the first Main Street Bridge, 1881. Start date not found — assumed in
  //    service from the start of the timeline. Begg has the Assiniboine
  //    ferries running in Nov 1876 (p140) and spring 1879 (p215), so it runs
  //    alongside the pontoon bridge (1874) until 1881.
  ferries: [
    { name: 'St Boniface ferry (Forks)', river: 'red', lon: -97.1262, lat: 49.8864, from: '1860-01-01', to: '1873-08-01', kind: 'scow' },   // "at the mouth of the Assiniboine" — just below the confluence; position a guess
    { name: 'St Boniface ferry', river: 'red',         lon: -97.1273, lat: 49.8920, from: '1873-08-01', to: '1875-07-01', kind: 'scow' },
    { name: 'Steam ferry (McLane)', river: 'red',      lon: -97.1273, lat: 49.8920, from: '1875-07-01', to: '1878-06-09', kind: 'steam' },
    { name: 'Point Douglas ferry', river: 'red',       lon: -97.1145, lat: 49.9050, from: '1872-06-27', to: '1881-06-01', kind: 'scow' },
    { name: 'Adelaide',          river: 'red',         lon: -97.1273, lat: 49.8920, from: '1878-06-09', to: '1882-04-16', kind: 'steam' },
    { name: 'Assiniboine ferry', river: 'assiniboine', lon: -97.1335, lat: 49.8852, from: '1850-01-01', to: '1881-06-01', kind: 'scow', northEndEastM: 30 },   // north landing 30 m east of the Main St line: Dept. of Resources & Development 1952 plan A-68 (Upper Fort Garry); estimated from the sheet
  ],
  ferryTiming: { crossSeconds: 70, dwellSeconds: 25,
    bankAboveWaterM: 0.4,   // a landing is where the ground rises this far above normal water
    onBankM: 1,              // …plus this far onto it (the ramp touches the bank)
    floodAboveM: 2.0 },      // laid up (scow and cable gone) while the river is more than this above normal — Mike, 2026-11-09: "hide ferries during flood events"; the level is a guess

  // ── Windmills ───────────────────────────────────────────────────────
  // Red River Settlement tower mills (18 by 1856, 13 of them in St John, St Paul
  // and St Andrew north of the Forks). Only those I could place from the
  // sources are listed; positions are APPROXIMATE (±200 m).
  //  • Robert Logan's mill: ground first 1 Oct 1825 — "a big round building like a tower,
  //    broader at the bottom than at the top, and it had great sails" (his daughter, MHS
  //    Manitoba History 2); on the southern edge of Point Douglas, about a mile north of
  //    Upper Fort Garry, with the old Fort Douglas site.
  //  • Narcisse Marion's mill, St Boniface, built 1840–43 south of the mission church.
  // End dates: windmills gave way to steam/water mills from the 1870s — assumed 1880.
  // Dimensions follow the St Peter's mill (1835): 21.5 ft base, 37 ft tall, sails 17.5 × 6 ft.
  windmills: {
    list: [
      { name: "Logan's windmill (Point Douglas)", lon: -97.1288, lat: 49.9021, from: '1825-10-01', to: '1880-01-01' },
      { name: "Marion's windmill (St Boniface)",  lon: -97.1232, lat: 49.8872, from: '1840-06-01', to: '1880-01-01' },
    ],
    tower: { baseR: 3.3, topR: 2.1, height: 10.5, capH: 3.0, color: 0xD6CEBB, capColor: 0x3B3128 },
    sail:  { length: 9.5, cloth: 6.0, width: 1.9, color: 0xE9E2CF },
    wind:  { base: 4.5, swing: 2.5, prevailingFromDeg: 315 },   // m/s breeze, and where it blows from (NW)
    spinPerMs: 0.13, maxSpin: 2.2,                                  // sail rad/s per m/s of wind, and its cap
  },

  // ── Construction / demolition / fire ─────────────────────────────────
  // Buildings with a born date go up over [born − duration, born] (so they
  // are finished on their born date): walls, windows and roof rise bottom → top.
  // Small wood buildings show stud framing first, cladding following;
  // larger/masonry ones get timber scaffolding kept just above the walls.
  // Buildings with a died date come down over the month before it, top down
  // — or burn: charred black, upper shell collapses, flames + heavy smoke,
  // ruin cleared by the died date. A feature burns if props.died_by is
  // 'fire' (or died_cause mentions fire), or by randomFireShare.
  construction: {
    minMonths: 1,            // smallest wood buildings
    maxMonths: 24,           // largest/tallest
    masonryFactor: 1.3,      // brick/stone/concrete take longer (capped at maxMonths)
    frameMaxHeight: 10,      // m — non-masonry buildings up to this height show stud framing; others scaffolding
    demolitionMonths: 1,
    fireDays: 20,            // burn + charred ruin (stylised — long enough to see at slow play)
    randomFireShare: 0,      // fraction of dated demolitions shown as fires anyway (0 = only when the data says so)
    frameColor: 0xC8A66E,    // fresh lumber
    winter: { from: '11-25', to: '03-25', rate: 0.12 },   // building work slows to this share of its pace between these dates (guess);
                                                        // a building still finishes on its born date, most of its rising happens in the warm months
    // Material stacks at the kerb of the nearest road while a building goes up
    stacks: {
      maxRoadDistance: 25,     // metres past the building's half-size to look for a road
      kerbInset: 1.2,          // metres in from the road edge
      metresPerStack: 7,       // bigger building → more stacks
      maxPerSite: 5,
      gap: 0.6,
      brick:  { size: [1.1, 0.9, 1.2], color: 0xA0503A },   // [across, high, along the road] metres
      stone:  { size: [1.2, 0.8, 1.4], color: 0x9A948A },
      lumber: { size: [1.3, 0.7, 4.2], color: 0xC8A66E },
      sand:   { radius: 1.3, height: 1.0, color: 0xB8A080 },
    },
    // Hammering / sawing one-shots from the nearest sites (sfx constructionHammer / constructionSaw)
    sound: { every: [0.5, 2.5], hours: [7, 18], hammerShare: 0.75 },
    scaffoldColor: 0x8B7B60, // weathered timber poles
    maxFires: 6,             // simultaneous fires with flame/smoke particles (nearest first)
    fire: {
      flameEnd: 0.45,        // fraction of the fire window with open flames (the rest smoulders)
      flameRate: 140,        // flame sprites/s per fire at peak (scaled up for big buildings)
      sparkRate: 40,
      smokeRate: 45,         // plume puffs/s at peak
      smokeTail: 0.25,       // plume strength while smouldering after the flames, fading to the end
      smokeLife: 11,         // s — long-lived puffs make a tall column
      smokeRise: 9,          // m/s initial climb
      smokeDrift: 3.5,       // m/s eastward drift (grows as it rises)
      smokeEndSize: 55,      // m — puff size at the top of the plume
      smokeOpacity: 0.75,
      smokeColor: 0x221E1A,
      lightIntensity: 60, lightRange: 140,   // flickering orange glow on the nearest blaze
      poolFlames: 300, poolSparks: 120, poolSmoke: 420,
    },
  },

  // ── Riverbank trees ──────────────────────────────────────────────────
  // Instanced trees in a thin band just outside the river polygons (the
  // riparian elm/ash/maple/cottonwood fringe). Rows are offsets from the
  // water's edge; each row has its own chance of a tree at each station, so
  // the band averages ~2–3 deep. Kept clear of buildings, roads, rails,
  // bridges, named river structures (boat houses, landings, docks, piers,
  // wharves) and the ferry landings below. Crowns hide in winter.
  trees: {
    spacing: 9,                 // metres between stations along the bank
    rows: [ { offset: 6, chance: 0.9 }, { offset: 14, chance: 0.7 }, { offset: 23, chance: 0.4 } ],
    jitter: 3,                  // metres of random scatter per tree
    maxRadius: 3500,            // only within this distance of the scene origin
    minAboveWater: 0.8,         // tree base must be at least this far above water.startY
    bankSearchM: [50, 60],      // rows start at the terrain's waterline, searched this far inside / outside each river polygon's edge
    clearBuilding: 4, clearRoad: 3, clearRail: 4, clearBridge: 25, clearRiverStructure: 60,
    // Historic ferry landings to keep clear [lon, lat, radius m] — APPROXIMATE
    // positions from written accounts, adjust against the Goad sheets:
    ferries: [
      [-97.1293, 49.8923, 70],  // Winnipeg–St. Boniface steam ferry, west landing (foot of Notre Dame E / Pioneer) — until 1882
      [-97.1253, 49.8916, 70],  //   …east landing (Provencher)
      [-97.1340, 49.8862, 60],  // Assiniboine pontoon crossing near Upper Fort Garry (early 1870s), north side
      [-97.1330, 49.8843, 60],  //   …south side
      [-97.1262, 49.8864, 110], // St Boniface ferry at the mouth of the Assiniboine (to 1873), both banks — a guess
      [-97.1145, 49.9050, 110], // Point Douglas ferry (1872–81), both banks — a guess
    ],
    species: [                  // weight = share of trees; shape = crown archetype
      { name: 'American elm',   weight: 0.55, shape: 'vase',  scale: [0.85, 1.2] },
      { name: 'green ash',      weight: 0.15, shape: 'round', scale: [0.8, 1.1] },
      { name: 'Manitoba maple', weight: 0.15, shape: 'round', scale: [0.7, 1.0] },
      { name: 'cottonwood',     weight: 0.15, shape: 'tall',  scale: [0.9, 1.25] },
    ],
    crownColors: [0x2E4A1C, 0x365421, 0x2A4418, 0x3D5A26, 0x33501F],
    barkColor: 0x4A4036,
  },

  // ── OSM trees (initCityTrees; data/trees/osm_trees.json + .bin from tools/osm_trees.py) ──
  // Individual trees and woods from OpenStreetMap. drawM: tiles within this (+ half the camera's height) draw; past nearM
  // fewer of each tile's trees draw, down to farShare. share: of all trees (phones less). tauYears: growth to full size.
  cityTrees: { index: './data/trees/osm_trees.json', drawM: 2500, nearM: 900, farShare: 0.25, share: 1, tauYears: 30,
    coniferColors: [0x22381E, 0x2A4224, 0x1E3220] },

  // ── Sidewalks ───────────────────────────────────────────────────────
  // Plank walks on both sides of a street where enough has been built (see buildSidewalks): `minBuildings` within radiusM of a 10 m stretch
  // earns a walk (from residentialFrom — the 1882 boom — or eraStart, 1873, on business streets), `businessBuildings` makes it a business street whose
  // planks give way to granolithic in businessEnd years (spread by place); other walks are renewed in concrete by residentialEnd. delayYears after the
  // buildings. Sources: Artibise 'Gateway City' (MHS), City of Winnipeg Archives. No business data yet: building density stands in for businesses.
  sidewalks: { enabled: true, radiusM: 28, minBuildings: 3, businessBuildings: 9, eraStart: 1873, residentialFrom: 1882, delayYears: 1,
    businessEnd: [1898, 1920], residentialEnd: [1920, 1935], concrete: true, concreteEverywhere: true,   // concrete everywhere once the planks go (off on phones: fewer quads)
   
    width: 1.7, gapM: 0.35, lift: 0.16, bizInset: 3.4,   // business streets: walks sit bizInset m closer to the street centre (buildings stand right at the kerb line)
 minRoadWidth: 8, excludeTypes: ['LANE', 'PATH', 'TRAIL', 'HWY', 'RD'],
    // streets that had board walks early (Main's small stretches by 1871, the city's own from 1874) even where the buildings beside them are only dated later:
    streetStarts: { Main: 1872, Portage: 1874, 'Notre Dame': 1875, Water: 1875, McDermot: 1875, Bannatyne: 1875, Princess: 1876, Albert: 1876, Ross: 1877, William: 1877, Market: 1876 },
    plankColor: 0x7A6A55, stoneColor: 0xA9A59B },

  // ── Shop / office signs (prototype: generic trades; later fed from Henderson-directory occupants) ──
  // Signs are drawn at runtime into ONE canvas atlas (slots of slotPx, shared by every sign with the same text/style/colours, least-recently-used
  // eviction) and shown as ONE instanced mesh, so a few hundred cost a single draw call. Only buildings within radiusM of the camera get signs.
  // A building gets a sign (share, weighted up for big footprints) and, if it has floors, a few gilt window lettering signs (windowShare/windowMax).
  // What it says is picked deterministically from `occupants` (filtered by year y, footprint a, floors f) and changes every turnoverYears.
  signs: {
    enabled: true, radiusM: 70, customRadiusM: 600, awningMonths: [4, 10], maxAltitudeM: 90, max: 300, minAreaM2: 25, share: 0.32, windowShare: 0.35, windowMax: 3, turnoverYears: 12,
    wallHeightM: 0.6, windowHeightM: 0.34, doorHeightM: 4.65, atlasPx: [2048, 1024], slotPx: [256, 64],
    exclude: /church|cathedral|school|convent|hospital|cemetery|station|elevator|mill\b|works|factory|synagogue|temple|college|university|armou?ry|gaol|jail/i,
    // A Goad label that names a trade or use → that sign (first match wins, so a restaurant-with-stable is a RESTAURANT). t = lettering, s = style.
    byName: [[/hotel/i, 'HOTEL', 'wall'], [/boarding ?house|rooming/i, 'BOARDING', 'wall'], [/bank\b/i, 'BANK', 'wall'], [/drug|apothec|pharmac|chemist/i, 'DRUGS', 'wall'],
      [/chinese laundry|laundry/i, 'LAUNDRY', 'wall'], [/restaurant|cafe|eating|lunch/i, 'RESTAURANT', 'wall'], [/grocer/i, 'GROCER', 'wall'], [/bakery|baker\b/i, 'BAKERY', 'wall'],
      [/butcher|meat market/i, 'BUTCHER', 'wall'], [/hardware/i, 'HARDWARE', 'wall'], [/tin ?smith/i, 'TINSMITH', 'wall'], [/plumb/i, 'PLUMBER', 'wall'], [/carpent|joiner/i, 'CARPENTER', 'wall'],
      [/confection/i, 'CONFECTIONERY', 'wall'], [/liquor|\bwine\b|saloon|\bbar\b/i, 'LIQUORS', 'wall'], [/furniture/i, 'FURNITURE', 'wall'], [/second ?hand/i, 'SECOND HAND', 'wall'],
      [/printing|printer/i, 'PRINTING', 'wall'], [/auction/i, 'AUCTION', 'wall'], [/carriage/i, 'CARRIAGES', 'wall'], [/paint(er| shop)/i, 'PAINTER', 'wall'], [/harness|saddl/i, 'HARNESS', 'wall'],
      [/barber/i, 'BARBER', 'wall'], [/tailor/i, 'TAILOR', 'wall'], [/jewel/i, 'JEWELLER', 'wall'], [/dry goods|general store|store\b/i, 'GENERAL STORE', 'wall'], [/boot|shoe/i, 'BOOTS & SHOES', 'wall'],
      [/photo/i, 'PHOTOS', 'wall'], [/undertak|funeral/i, 'UNDERTAKER', 'wall'], [/ice ?house|ice company/i, 'ICE', 'wall'], [/feed|flour and feed/i, 'FEED', 'wall'], [/fish/i, 'FISH', 'wall'],
      [/offices?$|office and|offices and/i, 'OFFICES', 'wall'],
      [/blacksmith|black ?smith|smithy|forge/i, '', 'anvil'], [/stable|livery/i, 'STABLE', 'wall']],
    // Labels that are not shops: dwellings, outbuildings, yards, street-address names — no sign at all. Any other label is read as a firm only if firmName matches.
    noSign: /\bdwg\b|dwell|tenement|\bw\.?c\.?$|privy|outhouse|\bshed\b|stack|\bwell\b|\boven\b|garage|coal|wood|\bhouse$|^house\b|\b(avenue|street|road|boulevard|place|crescent|drive|terrace|row|lane|st|ave)\b\.?\s*[nsew]?\.?$|^\d+\b|greenhouse|stack/i,
    firmName: /\b(company|co\.|ltd|limited|brothers|bros|& son|and son|sons)\b/i,
    // t = lettering, s = style: 'wall' (painted board over the door) | 'window' (gilt lettering on glass) | 'anvil' | 'horseshoe' (icon boards)
    occupants: [
      { t: 'STABLE', s: 'wall', y: [1870, 1940], a: [50, 1200], f: [1, 2] },
      { t: 'LIVERY & FEED', s: 'wall', y: [1870, 1930], a: [100, 1200], f: [1, 2] },
      { t: 'GENERAL STORE', s: 'wall', y: [1870, 1940], f: [1, 2] },
      { t: 'FURNITURE', s: 'wall', y: [1880, 1990], a: [80, 2500] },
      { t: 'SECOND HAND', s: 'wall', a: [20, 300], f: [1, 2] },
      { t: 'TAILOR', s: 'wall', a: [20, 260] },
      { t: 'DRESSMAKER', s: 'wall', a: [20, 260] },
      { t: '', s: 'anvil', y: [1870, 1935], a: [30, 500], f: [1, 1] },
      { t: '', s: 'horseshoe', y: [1870, 1935], a: [30, 500], f: [1, 1] },
      { t: 'REAL ESTATE', s: 'wall', y: [1880, 1990] },
      { t: 'TICKETS', s: 'wall', y: [1880, 1970], a: [20, 400] },
      { t: 'APOTHECARY', s: 'wall', y: [1870, 1915] },
      { t: 'PHARMACY', s: 'wall', y: [1905, 1990] },
      { t: 'DRUGS', s: 'wall', y: [1900, 1990] },
      { t: 'LAUNDRY', s: 'wall', y: [1885, 1990], a: [30, 600] },
      { t: 'PHOTOS', s: 'wall', y: [1880, 1960], a: [30, 600] },
      { t: 'BAKERY', s: 'wall', a: [30, 500] },
      { t: 'BUTCHER', s: 'wall', a: [30, 500] },
      { t: 'BARBER', s: 'wall', a: [15, 250] },
      { t: 'HARDWARE', s: 'wall', y: [1875, 1990] },
      { t: 'GROCERIES', s: 'wall', y: [1885, 1990] },
      { t: 'BOOTS & SHOES', s: 'wall', y: [1880, 1990], a: [20, 400] },
      { t: 'MILLINERY', s: 'wall', y: [1885, 1945], a: [20, 400] },
      { t: 'JEWELLER', s: 'wall', y: [1880, 1990], a: [20, 400] },
      { t: 'TOBACCO', s: 'wall', y: [1885, 1990], a: [15, 300] },
      { t: 'RESTAURANT', s: 'wall', y: [1890, 1990], a: [60, 900] },
      { t: 'LAWYER', s: 'window', f: [2, 12] }, { t: 'DOCTOR', s: 'window', f: [2, 12] }, { t: 'DENTIST', s: 'window', y: [1885, 1990], f: [2, 12] },
      { t: 'REAL ESTATE', s: 'window', y: [1880, 1990], f: [2, 12] }, { t: 'INSURANCE', s: 'window', y: [1885, 1990], f: [2, 12] },
      { t: 'NOTARY', s: 'window', f: [2, 12] }, { t: 'ARCHITECT', s: 'window', y: [1880, 1990], f: [3, 12] }, { t: 'ACCOUNTANT', s: 'window', y: [1885, 1990], f: [2, 12] },
      { t: 'TAILOR', s: 'window', f: [2, 6] }, { t: 'DRESSMAKER', s: 'window', f: [2, 6] }, { t: 'PHOTOS', s: 'window', y: [1880, 1960], f: [2, 6] },
      { t: 'TICKETS', s: 'window', y: [1880, 1970], f: [2, 12] }, { t: 'AGENTS', s: 'window', f: [2, 12] }, { t: 'MILLINERY', s: 'window', y: [1885, 1945], f: [2, 6] },
    ],
  },

  // ── Marshes (the ellipses on the 1881 map) ───────────────────────────
  cemetery: { treesFile: './data/cemetery_trees.json', treeSpreadYears: 55, treeJitterYears: 8, treeTauYears: 60, treeMinScale: 0.5, treeScalePerRating: 0.9, grassColor: 0x4A6330, fence: { height: 1.8, spacing: 2.4, fadeNear: 70, fadeFar: 150, color: 0x16161A },   // black iron fence round the grounds (a texture card per ~2.4 m, dithered out with distance)
    gate: { halfWidthM: 3.2, pierSize: 0.8, pierHeight: 2.7, pierColor: 0xB9AA84, capColor: 0x8A8068 },   // stone piers at the east entrance (where the path meets the east edge)
    moundLength: 2, moundWidth: 0.9, moundHeight: 0.22, moundYears: 0.5, moundSoil: 0x4A3828, minGroundY: -3.5, fullYear: 1990, fillPower: 0.8, rowGapM: 3.2, stoneGapM: 1.5,
    otherDrawM: 3000, otherMaxStones: 30000,
    // other cemeteries fill in step with the population (person-years), not the calendar: [year, people] — Red River
    // Settlement then Winnipeg (approximate, from memory: 1849 census ≈5,400; city census 1881–1921; metro after)
    rowDeg: { "St. John's Cathedral Cemetery": 45 },   // other cemeteries whose rows don't run north–south: degrees clockwise (Mike, 2026-10-26: St John's rows run roughly north-east)
    population: [[1818, 300], [1831, 2400], [1849, 5400], [1871, 12000], [1881, 8000 + 12000], [1891, 26000 + 9000], [1901, 42000 + 12000],
                 [1911, 136000 + 20000], [1921, 179000 + 50000], [1941, 222000 + 80000], [1961, 265000 + 210000], [1981, 564000],
                 [2001, 619000], [2021, 749000]] },   // other cemeteries (data/cemeteries_other.json): drawn within otherDrawM; a big one gets a coarser grid past otherMaxStones   // Elmwood headstones follow data/elmwood_years.json (cumulative interments); rowGapM = east-west spacing of rows, stoneGapM = spacing along a row; fullYear/fillPower are only the fallback if that file is missing
  marsh: { color: 0x5A6A38, dormantColor: 0x7A6A44, lift: 0.07, mosquitoAnchors: 30 },   // wet ground draped on the terrain

  // ── Gates (initGates): two heavy plank doors with iron straps, hinged at the jambs on the inner face, swinging inward.
  // Open at dawn (dawnH before sunrise) and shut at dusk (duskH after sunset), swinging over swingMin minutes of the clock.
  // The opening and the stone over it are cut into the wall's data (tools/ufg_gate.py); lon/lat = the opening's centre on
  // the wall's centreline. Sizes, dates and the 30-minute twilight are guesses.
  gates: [
    { name: 'Upper Fort Garry SE gate', lon: -97.1335893, lat: 49.8866658, wallBearing: 48.5, inwardBearing: 318.5,
      widthM: 3.6, heightM: 4.2, wallThickM: 1.24, born: '1837-06-01', died: '1881-06-01',   // with the SEW Wall (ec0da9be)
      dawnH: 0.5, duskH: 0.5, swingMin: 3, openDeg: 88, wood: '#4A3524', iron: '#262422',
      // round-headed arch (heightM = the crown) in a raised stone surround on the outer face — Mike, 2026-11-09, from an
      // engraving of the fort's gate; surround sizes are read off the picture (guesses)
      wallHeightM: 8.4, surroundM: 0.8, surroundAboveM: 0.6, surroundDepthM: 0.35 },
    // the Governor's Gate (the 1853 addition's north gate): passage cut by tools/ufg_north_gate.py through the gate block
    // (wallThickM = its depth); the arch's stone up to the block's top (3.8 m to the parapet), no raised surround. The doors
    // go with the fort (the walls came down 1881, the last of it 1882); the gate itself still stands. Sizes are guesses.
    { name: "Upper Fort Garry north gate (Governor's Gate)", lon: -97.1353023, lat: 49.8879254, wallBearing: 48.5, inwardBearing: 138.5,
      widthM: 2.6, heightM: 3.2, wallThickM: 4.61, born: '1853-08-01', died: '1882-06-01',
      dawnH: 0.5, duskH: 0.5, swingMin: 3, openDeg: 88, wood: '#4A3524', iron: '#262422', spandrelTopM: 3.8, surroundM: 0 },   // the stone is drawn with the wall (its colour and texture): the wall piece with gate: <name>
  ],

  // ── Water towers (initWaterTowers): tank on four braced legs. heightM = top of the roof's level ball; tankR / tankH the
  // straight side. phases when it was raised. Sources: historicplaces.ca 8133 and MHS (St. Boniface Waterworks; Union Stockyards).
  waterTowers: [
    { name: 'St. Boniface Waterworks water tower', lon: -97.10146, lat: 49.89269, born: 1936, colour: '#26282A', tankR: 4.2, tankH: 6.4,
      text: 'CITY OF ST. BONIFACE', textBearings: [0, 180],   // painted on the north and south faces
      phases: [ { from: 1936, to: 1945, heightM: 38 }, { from: 1945, heightM: 45.8 } ],   // 45.8 m today; "extended upward in 1945" — the 1936 height is a guess
      note: '552 Plinguet St; built 1936 to replace the 1904 tower, raised 1945, out of service in the 1970s, municipally designated' },
    { name: 'St. Boniface Waterworks water tower (1904)', lon: -97.10115, lat: 49.89255, born: 1904, died: 1936, colour: '#4A4C4E', tankR: 3.6, tankH: 6,
      heightM: 42.7, note: '"about 140 feet", 100,000 gallons (MHS). Same works; its exact spot is a guess' },
    { name: 'Union Stockyards water tower', lon: -97.0895282, lat: 49.8804231, born: 1913, colour: '#8E9294', tankR: 3.4, tankH: 5,
      heightM: 27.4, note: "Mike's point; MHS: a 90-foot water tower with the yards (opened 14 Aug 1913), still standing (2014, 2024 photos). Built year with the yards and the colour are guesses" },
  ],

  // ── Tipis at the Forks ──────────────────────────────────────────────
  // Camps on the point at the Forks until about 1870. Each tipi goes up within appearDays after the snow is gone, comes down
  // within leaveDays before the next snow, and yearRoundShare of them stay all year. until = each tipi's own last year.
  tipis: {
    camps: [ { lon: -97.1308, lat: 49.8881, n: 14, radius: 70 }, { lon: -97.1240, lat: 49.8868, n: 8, radius: 45 } ],   // the point itself, and the east bank opposite
    yearRoundShare: 0.2, appearDays: 30, leaveDays: 30, until: [1864, 1872],
    size: [0.9, 1.15], minSpacingM: 7, minAboveWater: 1.5,
  },

  // ── Early vegetation (stands traced from early plans; see tools/early_vegetation.py) ──
  earlyVegetation: {
    file: './data/early_vegetation.json',
    density: 1,                       // × each stand's per1000m2 (trees per 1000 m²) — the big willow wood is thousands of trees
    kinds: {                          // crown archetype, autumn-colour key and leaf colours per kind
      willow: { shape: 'round', species: 'willow', colors: [0x6E8B3A, 0x7A9440, 0x688232, 0x5F7A30] },
      poplar: { shape: 'tall',  species: 'cottonwood', colors: [0x4F7A2A, 0x5C8A32, 0x46702A, 0x7FA037] },
      oak:    { shape: 'round', species: 'oak', colors: [0x2F4A1A, 0x3A5A22, 0x34501E] },
    },
  },

  // ── Timeline / date slider ───────────────────────────────────────────
  // Drives the top-of-screen date scrubber. `currentViewDate` (module-scope
  // in index.html, mirrored on `window.currentViewDate`) is the single
  // source of truth for "what date is being viewed" — read today by the
  // streetcar traffic system below (tickStreetcars/tickCarts), and intended
  // for building born/died visibility once that hookup exists (see the
  // design note above buildCity() in index.html for why that's not a
  // one-line change).
  timeline: {
    minYear: 1850,
    maxYear: 2026,   // was 1960; the assessment roll's newest Year Built (city tiles)
    startDate: '1850-01-01',      // date shown on first load (YYYY-MM-DD, local)
    playSpeedDaysPerSecond: 45,   // ⏩ fast-forward rate (years pass)
    // ▶ slow play: 2 days/s ≈ 3 minutes per year. wrapWithinYear loops
    // Dec 31 → Jan 1 of the SAME year so the seasons cycle without buildings
    // changing. enabled = start playing on load (false = start paused).
    seasonCycle: { enabled: true, daysPerSecond: 2, wrapWithinYear: true },
    // ▶▶▶▶ years fly by: one summer day shown per year; 10/s → 1850–1960 in ~11 s
    yearsFly: { yearsPerSecond: 10, day: '07-15' },
    // ☀ day by day: the clock runs 04:00→22:00 in secondsPerDay, then the next morning
    dayCycle: { secondsPerDay: 6 },
    // ▶▶▶ in between: a frame per month (each 1/12 s), 1 year/s (~2 min for 1850–1960)
    yearsWalk: { yearsPerSecond: 1 },
    // Events (storms, parades, floods from the river levels, fires within
    // fireRadiusM of the camera) slow the continuous modes and stop the
    // jumping ones. Rates in days per second; fires take fireSeconds whatever
    // their length. Jump modes hold each event walk/flyHoldSeconds, playing
    // its span through (storms ≥ jumpStormMinIntensity, floods ≥ jumpFloodAboveMetres).
    events: {
      floodAboveMetres: 3.5, fireRadiusM: 4000,
      play: { stormDaysPerSecond: 0.04, paradeDaysPerSecond: 0.04, floodDaysPerSecond: 0.25, fireSeconds: 40 },
      fast: { stormDaysPerSecond: 0.5,  paradeDaysPerSecond: 0.5,  floodDaysPerSecond: 3,    fireSeconds: 5 },
      walkHoldSeconds: 0.8, flyHoldSeconds: 0.5,
      jumpStormMinIntensity: 0.8, jumpFloodAboveMetres: 4.0,
    },
  },

  // ── Historic storms (data/storms.json) ──────────────────────────────
  // Thunderstorms and blizzards on real dates (tools: see the file's
  // "source"). Each storm fades in over rampHours before its start day and
  // out after its end day; days other than the peak run at offPeak strength.
  storms: {
    file: './data/storms.json',
    rampHours: 6,
    offPeak: 0.75,
    snowAfterDays: 5,          // (legacy — the snowpack below replaced it)
    // Snow left by blizzards, and the drifts of the bad ones (see snowpackAt). Metres.
    snowpack: {
      settle: 0.8,             // fresh-snow cm x 0.01 x this = metres on the ground (it settles / blows into drifts)
      persist: 0.55,           // share that stays until spring melt; the rest is cleared (shovelled, blown off, trampled)
      clearHalfDays: 4,        // half-life of the cleared share
      meltDays: 14,            // an out-of-season (April / early November) blizzard's snow melts away over this
      lastDays: 150,           // storms older than this are ignored
      baseDepthM: 0.15,        // ordinary winter cover on the ground x the seasonal snow channel
      maxDepthM: 1.2,
      coverAtM: 0.1,           // the ground counts as snow-covered from this depth (colours the ground, roofs and roads)
      refCm: 70,               // a blizzard of this many cm counts as "worst" (badness = max(intensity, cm / refCm))
      driftMin: 0.85,          // badness needed to bank drifts: 1881, 1909 Dec, 1935, 1964 Mar/Apr, 1965 Feb
      driftMaxM: 3.6,          // drift height at the worst (a first floor); houses are buried up to their eaves, taller buildings to the first floor
      driftHalfDays: 7,        // the dug-out share of a drift goes with this half-life
      driftPersist: 0.35,      // share of a drift that stays until the spring melt
      freshFullCm: 15,         // a blizzard of this many cm (or more) turns the streets fully white
      streetHalfDays: 1.5,     // fresh snow on the streets is ploughed off with this half-life (the roads go back to their winter colours)
      treeHalfDays: 3,         // snow on the conifers' branches shakes / melts off with this half-life
      freshFullCm: 15,         // a blizzard of this many cm (or more) turns the streets fully white
      streetHalfDays: 1.5,     // fresh snow on the streets is ploughed off with this half-life (the roads go back to their winter colours)
      treeHalfDays: 3,         // snow on the conifers' branches shakes / melts off with this half-life
      drifts: {                // the ramps of snow against the lee walls (geometry, near the camera)
        color: 0xEEF2F7, radius: 240, max: 700, cellM: 60,
        minDriftM: 0.35,       // no ramps below this drift height
        minHeightM: 0.4, minEdgeM: 2.5,
        leeDot: 0.5,           // wall normal . lee direction (SSE) needed
        depthRatio: 2.3, maxDepthM: 6,   // ramp length out from the wall = height x ratio, capped
      },
    },          // a blizzard leaves snow cover this long (melting) even out of season
    roadWet: { darken: 0.45, drySeconds: 25 },   // thunderstorm rain darkens the roads by this much; they dry over ~drySeconds after
    fadeSeconds: 0.1,          // time constant of the storm fade in/out (~3× this to settle)
    fogHalfHeight: 180,        // storm fog halves at this camera height above ground (so zoomed-out views don't white/black out)
    boxSize: 180,              // metres — precipitation volume that travels with the camera
    rain: {
      count: 14000,            // streaks at intensity 1
      fallSpeed: 11,           // m/s
      windSpeed: 4,            // m/s sideways drift
      streakLength: 1.6,       // metres
      color: 0xB8C4D0, opacity: 0.35,
    },
    snow: {
      count: 22000,
      fallSpeed: 1.6,
      windSpeed: 16,           // blizzard: driven mostly sideways
      gust: 3.5,               // metres of turbulent swirl
      size: 2.2,               // point size scale
      color: 0xF4F6FA, opacity: 0.85,
    },
    thunderstorm: {
      skyColor: 0x3A4250,      // sky/fog tint at full strength
      fogDensity: 0.0014,
      sunMult: 0.2,            // sun intensity multiplier at full strength
      ambientMult: 0.55,
      lightningEvery: [2.5, 9], // seconds between strikes (random in range, shorter when stronger)
      boltDistance: [350, 2600],
      flashColor: 0xDDE4FF,
      windGain: 0.14,          // extra wind-noise gain
      rainGain: 0.07,          // rain hiss gain
      thunderGain: 0.6,
    },
    blizzard: {
      skyColor: 0xC6CBD2,
      fogDensity: 0.0055,      // ~500 m visibility at full strength
      sunMult: 0.3,
      ambientMult: 0.9,
      windGain: 0.3,
      windLowpassHz: 700,      // wind howls higher-pitched in a blizzard
    },
  },

  // ── Seasons (driven by the view date) ────────────────────────────────
  // Each channel is ['MM-DD', value] keyframes, linear between, wrapping over
  // New Year. Rough Winnipeg norms: snow gone ~mid-April, river ice holds a few
  // days longer then breaks up (floes drift for ~2 weeks); grass greens
  // through May, browns from September; elms leaf out in May, colour late
  // Sept–early Oct, bare by late Oct; snow builds through November while the
  // river stays open until freeze-up at month's end.
  seasons: {
    // Summer moisture index: -1 drought … +1 wet (data/moisture.json).
    moisture: {
      file: './data/moisture.json',
      strength: 0.85,          // how far the summer colour moves toward drought/lush at ±1
      dryPatches: 0.9,         // extra straw patches at -1 (× groundCover.dryAmount)
      treeYellowing: 0.3,      // early autumn tint in trees at -1
    },
    snow:    [['01-01',1],['03-25',1],['04-12',0],['10-28',0],['11-20',1]],
    green:   [['04-12',0],['05-02',0.05],['05-28',1],['09-05',1],['10-10',0.35],['11-01',0.2]],   // ~3 weeks of bare brown after melt
    ice:     [['01-01',1],['04-14',1],['04-17',0],['11-25',0],['11-30',1]],
    floes:   [['04-13',0],['04-16',1],['04-24',0.35],['05-01',0],['11-19',0],['11-24',0.45],['11-30',0]],
    leaf:    [['05-01',0],['05-22',1],['10-02',1],['10-24',0]],
    autumn:  [['09-10',0],['10-02',1],['10-25',1],['10-26',0]],   // leaf colour turn; reset once bare
    heating: [['01-01',1],['04-01',1],['05-10',0],['09-25',0],['11-15',1]],   // chimney smoke multiplier blend
    dormantColor: 0x7A5F35,       // winter-killed / not-yet-green prairie grass — matted straw brown
    springLeafColor: 0x8FAE4A,    // fresh May leaves
    lateAutumnColor: 0x6E4E2C,    // brown leaves hanging on before they drop
    autumnColors: { 'American elm': 0xB89434, 'green ash': 0xC8A83A, 'Manitoba maple': 0xCFAE3E, 'cottonwood': 0xC9A63C },
    floeCount: 1100, floeSpeed: 6, floeColor: 0xDCE3EA,   // break-up / freeze-up ice pans
  },

  // ── Streetcars ───────────────────────────────────────────────────────
  streetcars: {
    speed: 4.5,              // m/s (~16 km/h)
    carSpacingMeters: 900,   // (was 400 — ~730 cars; now about 40%) target distance (map units/metres) between cars along a
                             // route, each direction — car count per direction = route
                             // length / this value (floored by carsPerDirectionMin below).
                             // Shorter routes get fewer cars, longer ones get more. Lower
                             // this for denser traffic; raise it if frame rate suffers
                             // across all ~29 matched routes (~170km combined).
    carsPerDirectionMin: 1,  // floor so even the shortest routes still get a car
    laneOffset: 2.5,         // metres from centreline
    serviceEnd: '1955-09-19',  // the last streetcar ran down Portage (heritagewinnipeg.com); cars stop here
    railsGoneYears: 5,         // each street's rails lifted / paved over during one summer within this many years after
    electrificationYear: 1891, // horse carts (below) vanish at this year — a global
                                // "streetcar era begins" cutoff, separate from each
                                // route's own streetcar_start (see data/wpg_roads_streetcar.geojson)
    dimensions: { width: 2.4, height: 2.8, length: 12.0, skirtHeight: 0.75, roofHeight: 0.55, roadOffsetY: 0.18 },
    colors: {
      body: 0xF0A800, skirt: 0x3A1A0A, roof: 0x3A2E22, window: 0x1A2A35,
      headlight: 0xFFFFCC, taillight: 0xDD1100,
      bodySpecular: 0x332200, windowSpecular: 0x334455,
    },
    routeClips: { // street-address range (min..max) where streetcars are allowed to run, by route name
      Portage: { min: 1,  max: 558 },
      Main:    { min: 54, max: 960 },
    },
  },

  // ── Horse/ox carts (pre-electric era) ───────────────────────────────
  carts: {
    speed: 1.2,            // m/s (~4.3 km/h, walking pace)
    laneOffset: 2.0,
    intervalSeconds: 90,
    countPerDirection: 2,
    dimensions: { width: 1.6, height: 1.2, length: 3.0, roadOffsetY: 0.18 },
    colors: { body: 0x8B5E2A, horse: 0x6B3A1F, ox: 0x9C9484, oxHorn: 0xE8DEC8, wagonRut: 0x6A5A4A },
    routeClips: { Main: { min: 54, max: 260 } },
    oxChance: 0.35,   // fraction of carts drawn by an ox team instead of a horse

    // Spoked cart wheels — one shared merged geometry, instanced per wheel.
    // Rotation speed is derived from actual travel speed each tick (not
    // baked in), so faster carts spin their wheels faster automatically.
    wheels: {
      radius: 0.84,          // doubled 2026-11-05 (Mike: "at least 2x bigger"); the wheels sit outboard of the bed
      tubeThickness: 0.07,   // rim cross-section radius
      spokeCount: 10,
      spokeThickness: 0.06,  // box cross-section (both axes) of each spoke
      hubRadius: 0.15,
      hubLength: 0.20,       // hub cylinder length along the axle
      color: 0x2A1E14,
    },

    // Cargo loads — a shared geometry per kind, 1–3 chosen per cart at spawn
    // time (seeded, so stable across ticks) and stacked on the flatbed.
    cargo: {
      maxPerCart: 3,
      minPerCart: 1,
      kinds: ['barrel', 'sack', 'crate', 'hayBale'],
      barrel:  { radius: 0.28, height: 0.55, color: 0x6E4A28 },
      sack:    { radius: 0.30, color: 0xC2B280 },
      crate:   { size: 0.5, color: 0x8A6A3E },
      hayBale: { radius: 0.30, length: 0.65, color: 0xD9B84A },
    },

    // Seated driver figure + reins running to the horse's head anchor.
    driver: {
      torsoColor: 0x3A3428,
      headColor:  0xC49A6C,
      armColor:   0x3A3428,
      reinColor:  0x2A1E14,
      reinThickness: 0.015,
    },

    // Occasional road droppings — small fading discs left behind a moving
    // horse. Pool-based like chimney smoke, so no per-frame allocation.
    droppings: {
      poolSize: 24,
      chancePerSecond: 0.06,  // per moving cart, average one every ~17s
      life: 6.0,              // seconds visible before fully faded
      radius: 0.09,
      color: 0x4A3420,
    },
  },

  // ── Trains ────────────────────────────────────────────────────────
  trains: {
    // Steam gives way to diesel-electric between from and allBy (each train its own year; CN and CP in Winnipeg were all
    // diesel by about 1960): no smoke, the diesel engine and horn sounds (audio.sfx dieselRun / dieselIdle / dieselHorn)
    diesel: { from: 1950, allBy: 1960 },
    // headlight pool on the track ahead at night: [year, brightness 0..1, reach m, width m], eased between
    headlight: [[1850, 0.10, 25, 5], [1895, 0.30, 55, 7], [1940, 0.50, 90, 9], [1975, 0.75, 130, 12], [2005, 1.0, 170, 16]],
    speedMps: { passenger: 9.0, freight: 6.5, switcher: 2.3 },       // stylised, not literal scale
    dwellSecondsRange: { passenger: [40, 60], freight: [45, 75], switcher: [40, 60] },   // must exceed audio.train.startLeadSeconds (34) so the departure sound has time to play before they move
    passengerRouteCount: 12,        // top-N longest segments get passenger service
    freightThroughMinLengthM: 900,  // mainline-scale threshold for through freight
    smokePuffsPerLocomotive: 7,
    // Cars per train by year (linear between; each train ±20%, capped by its
    // route) — trains got much longer as locomotives got bigger.
    carsByYear: {
      passenger: [[1880,3],[1900,6],[1930,10],[1960,12]],
      freight:   [[1880,8],[1900,20],[1930,40],[1960,55]],
      switcher:  [[1880,2],[1960,6]],
    },
    maxCars: 45,                    // cap per train (draw calls) — mobile profile lowers it
    colors: {
      locoBody: 0x14110f, locoCab: 0x2a2420,
      tender: 0x1c1814, tenderCoal: 0x0c0c0c,
      headlight: 0xfff2c0,
      passengerCars: [0x6e2c2c, 0x5a2a28, 0x4d2624],
      freightCars:   [0x8b3a2e, 0x55524c, 0x6b6357, 0x7a4a33],
      passengerWindow: 0x1a2025, passengerRoof: 0x3a332c,
      locoSpecular: 0x444444,
    },
    dimensions: {
      locoBodyLength: 9.5, locoBodyWidth: 2.5, locoBodyHeight: 2.9,
      tenderLength: 6.0, tenderWidth: 2.4, tenderHeight: 2.3,
      carGap: 0.6,
      passengerCarLength: 18.0, passengerCarWidth: 2.7, passengerCarHeight: 3.2,
      freightCarLength: 11.5, freightCarWidth: 2.6, freightCarHeight: 2.5,
      switcherCarLength: 10.0,
    },
  },

  // ── Audio ───────────────────────────────────────────────────────────
  // Two kinds of sound here: real audio *files* (just the locomotive, for
  // now — add more by giving them a name/path/volume below and wiring the
  // name in index.html's loadTrainAudio-style code), and small synthesized
  // ambient sounds (church bell, hoofbeats) generated in-browser with no
  // sound file needed — their pitch/volume/timing is still fully tunable here.
  audio: {
    files: {
      locomotive: {
        enabled: false,       // the old loop has whistles in it; trainRun / trainStart / trainWhistle sfx below do the job now
        path: './sounds/locomotive-loop.mp3',
        maxConcurrent: 4,     // concurrent locomotive loops across all trains
        rangeMetres: 450,     // beyond this distance, a train doesn't get an audio slot
        refDistance: 15,      // metres at which volume is "full"
        rolloffFactor: 1.2,   // how fast volume falls off with distance
        gainByKind: { passenger: 1.66, freight: 1.99, switcher: 1.45 },
      },
      // Add more entries here later, e.g.:
      // streetcarBell: { path: './sounds/streetcar-bell.mp3', maxConcurrent: 3, rangeMetres: 200, refDistance: 10, rolloffFactor: 1.0, gain: 1.0 },
    },
    // Sound-effect hooks: playSfx(name, x, y, z) (one-shot). Drop the file in
    // ./sounds/ and it plays — a missing file is skipped quietly (logged once).
    // Volume = gain × min(1, (refDistance / d) ^ rolloffPower), silent past
    // maxDistance; rolloffPower 3 = inverse-cube (sharp, local sounds).
    sfx: {
      dockBreak: { path: './sounds/dock-break.mp3', gain: 1.0, refDistance: 25, rolloffPower: 2, maxDistance: 900 },
      constructionHammer: { path: './sounds/construction-hammer.mp3', gain: 0.7, refDistance: 12, rolloffPower: 3, maxDistance: 250 },
      constructionSaw:    { path: './sounds/construction-saw.mp3',    gain: 0.6, refDistance: 12, rolloffPower: 3, maxDistance: 250 },
      // Mobs — loop: true = a looping voice on the nearest maxConcurrent sources
      cartHooves:      { path: './sounds/cart-hooves.mp3',      loop: true, maxConcurrent: 3, gain: 0.6, refDistance: 8,  rolloffPower: 2, maxDistance: 150, gate: { mud: [0, 0.4] } }   /* mudWalkHorse/Ox take over when it's muddy */,
      horseWhinny:     { path: './sounds/horse-whinny.mp3',     gain: 0.7, refDistance: 10, rolloffPower: 2, maxDistance: 250 },
      streetcarRun:    { path: './sounds/streetcar-run.mp3',    loop: true, maxConcurrent: 2, gain: 0.6, refDistance: 12, rolloffPower: 2, maxDistance: 300 },
      streetcarBell:   { path: './sounds/streetcar-bell.mp3',   gain: 0.7, refDistance: 15, rolloffPower: 1.5, maxDistance: 400, minGap: 2, duck: 0.2 },   // replaces the synth bell if present
      trainRun:        { path: './sounds/train-run.mp3',        loop: true, maxConcurrent: 2, gain: 0.7, refDistance: 20, rolloffPower: 1.5, maxDistance: 600 },
      trainStart:      { path: './sounds/train-start.mp3',      gain: 0.9, refDistance: 40, rolloffPower: 1.5, maxDistance: 900 },   // starts ~34 s before the train moves (train.startLeadSeconds)
      trainWhistle:    { path: './sounds/train-whistle-2.mp3',  gain: 1.0, refDistance: 60, rolloffPower: 1.2, maxDistance: 3000, minGap: 10, duck: 0.5 },
      // diesel-electrics (CONFIG.trains.diesel): generated in the viewer (synth) until there are recordings (set path to use a file)
      dieselRun:       { synth: 'dieselRun',  loop: true, maxConcurrent: 2, gain: 0.8, refDistance: 25, rolloffPower: 1.5, maxDistance: 700 },
      dieselIdle:      { synth: 'dieselIdle', loop: true, maxConcurrent: 2, gain: 0.6, refDistance: 18, rolloffPower: 1.6, maxDistance: 400 },
      dieselHorn:      { synth: 'dieselHorn', gain: 0.9, refDistance: 70, rolloffPower: 1.2, maxDistance: 3500, minGap: 10, duck: 0.5 },
      steamboatEngine: { path: './sounds/steamboat-engine.mp3', loop: true, maxConcurrent: 2, gain: 0.7, refDistance: 20, rolloffPower: 2, maxDistance: 500 },
      steamboatWhistle:{ path: './sounds/steamboat-whistle.mp3',gain: 1.0, refDistance: 80, rolloffPower: 1.2, maxDistance: 3500, minGap: 10, duck: 0.5 },
      launchEngine:    { path: './sounds/launch-engine.mp3',    loop: true, maxConcurrent: 2, gain: 0.5, refDistance: 10, rolloffPower: 2, maxDistance: 300 },
      paddleSplash:    { path: './sounds/paddle-splash.mp3',    gain: 0.4, refDistance: 5,  rolloffPower: 3, maxDistance: 120, variants: 4 },
      ferryEngine:     { path: './sounds/ferry-engine.mp3',     loop: true, maxConcurrent: 1, gain: 0.6, refDistance: 15, rolloffPower: 2, maxDistance: 400 },
      fireCrackle:     { path: './sounds/fire-crackle.mp3',     loop: true, maxConcurrent: 2, gain: 0.9, refDistance: 25, rolloffPower: 2, maxDistance: 600 },
      fireBell:        { path: './sounds/fire-bell.mp3',        gain: 0.9, refDistance: 25, rolloffPower: 1.5, maxDistance: 900, duck: 0.3 },
      fireGallop:      { path: './sounds/fire-gallop.mp3',      loop: true, maxConcurrent: 2, gain: 0.8, refDistance: 12, rolloffPower: 2, maxDistance: 300 },
      fireSirenLoop:   { path: './sounds/fire-siren.mp3',       loop: true, bus: 'main', maxConcurrent: 2, gain: 1.0, refDistance: 40, rolloffPower: 1.3, maxDistance: 2500 },
      firePump:        { path: './sounds/fire-pump.mp3',        loop: true, maxConcurrent: 2, gain: 0.6, refDistance: 12, rolloffPower: 2, maxDistance: 300 },
      paradeBand:      { path: './sounds/parade-band.mp3',      loop: true, bus: 'main', maxConcurrent: 1, gain: 0.9, refDistance: 25, rolloffPower: 1.5, maxDistance: 900 },
      crowdCheer:      { path: './sounds/crowd-cheer.mp3',      loop: true, maxConcurrent: 2, gain: 0.7, refDistance: 20, rolloffPower: 1.5, maxDistance: 600 },
      mosquitoes:      { path: './sounds/mosquitoes.mp3',       loop: true, maxConcurrent: 1, gain: 0.5, refDistance: 3,  rolloffPower: 3, maxDistance: 40 },

      // ═══ Wired from the sound wiring map (files optional: a missing file is skipped quietly) ═══
      // Per hook:  loop/maxConcurrent (nearest sources get a voice) · minGap (s, rate limit) · variants: N (files name.mp3, name-2.mp3 … name-N.mp3, random pick)
      //   bed: true (non-positional, level set by code) · every:[min,max] + dist:[min,max] (random event around the camera) · duck (0–1: dips ambience under it)
      //   gate: {key:[min,max] …} on the world state — year, hour, month, dow (0=Sun), snow, ice, green, wet, mud, storm, night, built (0 country … 1 downtown), river.
      //   A range may be a list of ranges ([[7,12],[13,17]]); hour/month ranges wrap (min>max). Era and hour gates live here, not in code.
      // — Trains (trainRun/trainWhistle above)
      trainIdle:        _sfx('vehicle', 'train-idle',        { loop: true, maxConcurrent: 2, gain: 0.5, refDistance: 18, maxDistance: 400 }),
      trainRails:       _sfx('vehicle', 'train-rails',       { loop: true, maxConcurrent: 2, gain: 0.45, refDistance: 15, maxDistance: 450 }),
      trainOnboard:     _sfx('bed',     'train-onboard',     { bed: true, gain: 0.6 }),   // level = how close the camera is to a moving train (train.onboardRadius)
      // — Streetcars (streetcarRun above is the old pass-by-heavy hook: retire it when streetcarCruise is chosen)
      streetcarCruise:  _sfx('vehicle', 'streetcar-cruise',  { loop: true, maxConcurrent: 2, gain: 0.5, refDistance: 12, maxDistance: 300 }),
      streetcarIdle:    _sfx('vehicle', 'streetcar-idle',    { loop: true, maxConcurrent: 2, gain: 0.4, refDistance: 10, maxDistance: 200 }),   // not wired: streetcars never stop
      // — Horses, carts, sleighs
      harnessJingle:    _sfx('foley',   'harness-jingle',    { loop: true, maxConcurrent: 3, gain: 0.3, refDistance: 6, maxDistance: 120, gate: { snow: [0, 0.5] } }),
      mudWalkHorse:     _sfx('foley',   'mud-walk-horse',    { loop: true, maxConcurrent: 3, gain: 0.6, refDistance: 8, maxDistance: 150, gate: { mud: [0.4, 1] } }),
      mudWalkOx:        _sfx('foley',   'mud-walk-ox',       { loop: true, maxConcurrent: 2, gain: 0.6, refDistance: 8, maxDistance: 150, gate: { mud: [0.4, 1] } }),
      sleighBells:      _sfx('foley',   'sleigh-bells',      { loop: true, maxConcurrent: 3, gain: 0.45, refDistance: 8, maxDistance: 200, gate: { snow: [0.5, 1] } }),
      // — Motor vehicles (which one plays is picked by year: audio.vehicleEras)
      carModelTDrive:   _sfx('vehicle', 'car-model-t-drive', { loop: true, maxConcurrent: 3, gain: 0.5 }),
      carModelTIdle:    _sfx('vehicle', 'car-model-t-idle',  { loop: true, maxConcurrent: 2, gain: 0.4 }),   // not wired: autos never stop
      car1930s40sDrive: _sfx('vehicle', 'car-1930s-40s-drive', { loop: true, maxConcurrent: 3, gain: 0.5 }),
      car1930s40sIdle:  _sfx('vehicle', 'car-1930s-40s-idle',  { loop: true, maxConcurrent: 2, gain: 0.4 }),  // not wired
      car1950sDrive:    _sfx('vehicle', 'car-1950s-drive',   { loop: true, maxConcurrent: 3, gain: 0.5 }),
      car1950sIdle:     _sfx('vehicle', 'car-1950s-idle',    { loop: true, maxConcurrent: 2, gain: 0.4 }),   // not wired
      busDieselDrive:   _sfx('vehicle', 'bus-diesel-drive',  { loop: true, maxConcurrent: 2, gain: 0.6 }),   // buses (autos.types.bus), from audio.vehicleEras.busFrom
      busDieselIdle:    _sfx('vehicle', 'bus-diesel-idle',   { loop: true, maxConcurrent: 2, gain: 0.5 }),   // not wired
      heavyMachinery:   _sfx('vehicle', 'heavy-machinery',   { loop: true, maxConcurrent: 3, gain: 0.7, refDistance: 18, maxDistance: 500, synth: 'dieselIdle' }),   // snow-clearing loaders and graders (snowClearing); synth stand-in until there's a file
      backupBeeper:     _sfx('vehicle', 'backup-beeper',     { loop: true, maxConcurrent: 2, gain: 0.45, refDistance: 14, rolloffPower: 1.5, maxDistance: 450, synth: 'backupBeeper' }),   // a loader reversing; synthesized unless the file exists
      snowShovel:       _sfx('foley',   'snow-shovel',       { gain: 0.5, refDistance: 8, maxDistance: 120, minGap: 2, variants: 3, every: [2, 6], dist: [10, 55],
                                                               gate: { shovel: [0.5, 1], hour: [6.5, 21.5] } }),   // during and after a blizzard, camera near the ground (audio.shovelBelowM)
      carHorn:          _sfx('foley',   'car-horn',          { gain: 0.7, refDistance: 20, rolloffPower: 1.6, maxDistance: 500, minGap: 4, variants: 4, duck: 0.2 }),
      bicycleBell:      _sfx('foley',   'bicycle-bell',      { gain: 0.5, minGap: 8 }),                       // not wired: no cyclists
      // — Footsteps of the walker (walk mode), by surface under the camera
      footstepsPlank:   _sfx('step', 'footsteps-plank',  { gain: 0.5, variants: 4 }),
      footstepsStone:   _sfx('step', 'footsteps-stone',  { gain: 0.5, variants: 4 }),
      footstepsGravel:  _sfx('step', 'footsteps-gravel', { gain: 0.5, variants: 4 }),
      snowFootsteps:    _sfx('step', 'snow-footsteps',   { gain: 0.55, variants: 4 }),
      mudWalkHuman:     _sfx('step', 'mud-walk-human',   { gain: 0.55, variants: 4 }),
      // — People
      kidsPlaying:      _sfx('crowd', 'kids-playing',    { loop: true, maxConcurrent: 2, gain: 0.6, refDistance: 15, maxDistance: 400,
                                                           }),   // schools gate it to recess/after school (audio.sites.school); the parade plays it ungated
      woodChop:         _sfx('foley', 'wood-chop',       { gain: 0.7, refDistance: 10, maxDistance: 250, minGap: 1, variants: 3, gate: { hour: [7, 18], dow: [1, 6] } }),
      newsboyCry:       _sfx('foley', 'newsboy-cry',     { gain: 0.6, refDistance: 14, maxDistance: 200, minGap: 25, variants: 3, every: [25, 70], dist: [12, 70],
                                                           gate: { hour: [7, 18], year: [1880, 1950], built: [0.5, 1] } }),
      // — Animals
      cattleHerd:       _sfx('crowd', 'cattle-herd',     { loop: true, maxConcurrent: 2, gain: 0.6, refDistance: 15, maxDistance: 500 }),
      cattleMoo:        _sfx('foley', 'cattle-moo',      { gain: 0.7, refDistance: 15, maxDistance: 500, minGap: 8, variants: 3 }),
      chickens:         _sfx('foley', 'chickens',        { gain: 0.5, refDistance: 8, maxDistance: 200, minGap: 6, variants: 2, gate: { hour: [5, 20] } }),
      roosterCrow:      _sfx('foley', 'rooster-crow',    { gain: 0.7, refDistance: 20, maxDistance: 700, minGap: 120, variants: 2, every: [60, 160], dist: [60, 300],
                                                           gate: { hour: [4, 6.5], built: [0, 0.7] } }),   // a dawn event near farms/backyards; farms also call it directly
      dogsBarking:      _sfx('foley', 'dogs-barking',    { gain: 0.6, refDistance: 12, maxDistance: 400, minGap: 10, variants: 2, every: [25, 80], dist: [40, 250], gate: { built: [0.05, 1] } }),
      coyotes:          { path: './sounds/coyotes.mp3',  gain: 0.6, refDistance: 80, rolloffPower: 1.2, maxDistance: 1500, minGap: 40, every: [45, 140], dist: [250, 900],
                          gate: { hour: [20, 5], built: [0, 0.5], snow: [0, 1] } },
      wolves:           { path: './sounds/wolves.mp3',   gain: 0.6, refDistance: 80, rolloffPower: 1.2, maxDistance: 1800, minGap: 60, every: [60, 200], dist: [400, 1200],
                          gate: { hour: [21, 4], built: [0, 0.25], year: [1800, 1900] } },
      birdsCrow:        _sfx('foley', 'birds-crow',      { gain: 0.5, refDistance: 20, maxDistance: 500, minGap: 12, variants: 2, every: [12, 40], dist: [30, 200], gate: { hour: [5, 20], snow: [0, 0.6] } }),
      birdsGeese:       { path: './sounds/birds-geese.mp3', gain: 0.6, refDistance: 60, rolloffPower: 1.3, maxDistance: 1500, minGap: 60, variants: 2, every: [40, 130], dist: [100, 600],
                          gate: { month: [[3, 5], [9, 10]], hour: [6, 20] } },
      birdsGulls:       _sfx('bed', 'birds-gulls',       { bed: true, gain: 0.35, gate: { hour: [5, 21], snow: [0, 0.6] } }),     // level = riverfront × daylight
      birdsSongbirds:   _sfx('bed', 'birds-songbirds',   { bed: true, gain: 0.35, gate: { snow: [0, 0.2], green: [0.25, 1] } }),  // level = daylight × green × (less in town)
      crickets:         _sfx('bed', 'crickets',          { bed: true, gain: 0.35, gate: { snow: [0, 0.2], green: [0.5, 1] } }),   // level = night × green × (less in town)
      // — Places
      factoryAmbience:  _sfx('crowd', 'factory-ambience', { loop: true, maxConcurrent: 2, gain: 0.6, refDistance: 20, maxDistance: 400, gate: { hour: [[7, 12], [13, 17]], dow: [1, 6] } }),
      factoryWhistle:   _sfx('signal', 'factory-whistle', { gain: 1.0, maxDistance: 2200, minGap: 30, duck: 0.6, variants: 2 }),
      lumberMill:       _sfx('crowd', 'lumber-mill',     { loop: true, maxConcurrent: 2, gain: 0.6, refDistance: 20, maxDistance: 450, gate: { hour: [7, 17], dow: [1, 6] } }),
      windmill:         _sfx('vehicle', 'windmill',      { loop: true, maxConcurrent: 1, gain: 0.5, refDistance: 15, maxDistance: 300 }),
      wellPump:         _sfx('foley', 'well-pump',       { gain: 0.5, minGap: 20, gate: { hour: [6, 19] } }),
      gateCreak:        _sfx('foley', 'gate-creak',      { gain: 0.45, minGap: 30, variants: 2 }),
      doorCreak:        _sfx('foley', 'door-creak',      { gain: 0.45, minGap: 30, variants: 2 }),                  // not wired: no door/entrance logic
      telegraphKey:     _sfx('foley', 'telegraph-key',   { gain: 0.45, refDistance: 5, maxDistance: 60, minGap: 6, gate: { hour: [7, 20], year: [1860, 1960] } }),
      blacksmithForge:  _sfx('foley', 'blacksmith-forge', { loop: true, maxConcurrent: 2, gain: 0.5, refDistance: 6, maxDistance: 120, gate: { hour: [7, 18], dow: [1, 6] } }),
      blacksmithAnvil:  _sfx('foley', 'blacksmith-anvil', { gain: 0.7, refDistance: 10, maxDistance: 250, minGap: 2, variants: 3, gate: { hour: [7, 18], dow: [1, 6] } }),
      blacksmithQuench: _sfx('foley', 'blacksmith-quench', { gain: 0.6, refDistance: 8, maxDistance: 150, minGap: 30, gate: { hour: [7, 18], dow: [1, 6] } }),
      tinsmith:         _sfx('foley', 'tinsmith',        { gain: 0.6, minGap: 3, variants: 2, gate: { hour: [7, 18], dow: [1, 6] } }),
      printingPress:    _sfx('foley', 'printing-press',  { loop: true, maxConcurrent: 2, gain: 0.5, refDistance: 8, maxDistance: 150, gate: { hour: [7, 18], dow: [1, 6] } }),
      typewriterTyping: _sfx('foley', 'typewriter-typing', { gain: 0.35, refDistance: 5, maxDistance: 60, minGap: 6, gate: { year: [1885, 1999], hour: [8, 18], dow: [1, 6] } }),
      typewriterBell:   _sfx('foley', 'typewriter-bell', { gain: 0.35, refDistance: 5, maxDistance: 60, minGap: 15, gate: { year: [1885, 1999], hour: [8, 18], dow: [1, 6] } }),
      cashRegister:     _sfx('foley', 'cash-register',   { gain: 0.5, refDistance: 6, maxDistance: 80, minGap: 10, gate: { year: [1885, 1999], hour: [8, 18], dow: [1, 6] } }),
      barAmbience:      _sfx('foley', 'bar-ambience',    { loop: true, maxConcurrent: 2, gain: 0.7, refDistance: 6, maxDistance: 120, gate: { hour: [11, 22] } }),
      saloonPiano:      _sfx('foley', 'saloon-piano',    { loop: true, maxConcurrent: 1, gain: 0.5, refDistance: 6, maxDistance: 120, gate: { hour: [17, 22] } }),
      barGlassClink:    _sfx('foley', 'bar-glass-clink', { gain: 0.4, refDistance: 6, maxDistance: 100, minGap: 4, variants: 3, gate: { hour: [11, 22] } }),
      dishesBreak:      _sfx('foley', 'dishes-break',    { gain: 0.6, refDistance: 8, maxDistance: 120, minGap: 90 }),
      cookingSizzle:    _sfx('foley', 'cooking-sizzle',  { loop: true, maxConcurrent: 2, gain: 0.3, refDistance: 4, maxDistance: 50, gate: { hour: [[6.5, 8.5], [11.5, 13.5], [17, 19.5]] } }),
      cookingBoil:      _sfx('foley', 'cooking-boil',    { loop: true, maxConcurrent: 2, gain: 0.3, refDistance: 4, maxDistance: 50, gate: { hour: [[6.5, 8.5], [11.5, 13.5], [17, 19.5]] } }),
      cookingChop:      _sfx('foley', 'cooking-chop',    { gain: 0.3, refDistance: 4, maxDistance: 50, minGap: 3, gate: { hour: [[6.5, 8.5], [11.5, 13.5], [17, 19.5]] } }),
      sewingMachine:    _sfx('foley', 'sewing-machine',  { loop: true, maxConcurrent: 2, gain: 0.35, refDistance: 4, maxDistance: 50, gate: { hour: [9, 16], year: [1860, 2000] } }),
      loomWeaving:      _sfx('foley', 'loom-weaving',    { loop: true, maxConcurrent: 2, gain: 0.35, refDistance: 4, maxDistance: 50, gate: { hour: [9, 16], year: [1700, 1900] } }),
      spinningWheel:    _sfx('foley', 'spinning-wheel',  { loop: true, maxConcurrent: 2, gain: 0.35, refDistance: 4, maxDistance: 50, gate: { hour: [9, 16], year: [1700, 1890] } }),
      churchBell:       _sfx('signal', 'church-bell',    { gain: 0.9, refDistance: 60, maxDistance: 2500, minGap: 60, duck: 0.6, variants: 2, gate: { dow: [0, 0], hour: [9.5, 11] } }),
      schoolBell:       _sfx('signal', 'school-bell',    { gain: 0.7, refDistance: 40, maxDistance: 1200, minGap: 30, duck: 0.4, gate: { dow: [1, 5] } }),
      waterLapping:     _sfx('bed', 'water-lapping',     { bed: true, gain: 0.4 }),                                   // level = riverfront × (quieter when frozen)
      // — Events
      buildingFire:     _sfx('crowd', 'building-fire',   { loop: true, maxConcurrent: 2, gain: 0.9, refDistance: 25, rolloffPower: 2, maxDistance: 700 }),   // big flames only (audio.fireLoudFlames)
      photoFlash:       _sfx('bed', 'photo-flash',       { gain: 0.6, minGap: 1 }),
      pistolCock:       _sfx('foley', 'pistol-cock',     { gain: 0.6, refDistance: 10, maxDistance: 300 }),           // scripted only: playScriptedShot('pistol', x, y, z)
      pistolShot:       _sfx('signal', 'pistol-shot',    { gain: 0.9, refDistance: 40, maxDistance: 1500, variants: 2 }),
      rifleAction:      _sfx('foley', 'rifle-action',    { gain: 0.6, refDistance: 10, maxDistance: 300 }),
      rifleShot:        _sfx('signal', 'rifle-shot',     { gain: 1.0, refDistance: 50, maxDistance: 2200, variants: 2 }),
      thunder:          _sfx('signal', 'thunder',        { gain: 1.0, maxDistance: 1e9, variants: 3, duck: 0.5 }),    // replaces the synthesized thunder if the file exists
      rainstorm:        _sfx('bed', 'rainstorm',         { bed: true, gain: 0.7 }),                                   // replaces the synthesized rain hiss if the file exists
      rainRoofDrip:     _sfx('foley', 'rain-roof-drip',  { loop: true, maxConcurrent: 3, gain: 0.4, refDistance: 4, maxDistance: 40, gate: { wet: [0.05, 1], storm: [0, 0.3] } }),
      windWinter:       _sfx('bed', 'wind-winter',       { bed: true, gain: 0.5, gate: { snow: [0.4, 1] } }),
      iceCracking:      _sfx('foley', 'ice-cracking',    { gain: 0.6, refDistance: 40, rolloffPower: 1.8, maxDistance: 900, minGap: 15, variants: 3, every: [12, 40], dist: [60, 400],
                                                           gate: { ice: [0.4, 1], river: [0.15, 1] } }),
    },
    // Global rules for the sfx hooks (wiring rules in the sound map)
    global: {
      maxOneShots: 16,        // simultaneous one-shot voices; extra ones are dropped
      maxLoops: 14,           // simultaneous looping voices across all hooks (nearest/loudest win)
      duckSeconds: 1.5,       // how long ambience stays ducked under a loud signal (a hook's `duck` = how far it dips, 0–1)
      duckRecover: 0.8,       // seconds to swell back
      siteRadius: 450,        // sites (places) farther than this from the camera are ignored
      tickSeconds: 0.1,       // how often mob/site hooks are gathered
    },
    // Motor vehicles: which loop plays for an auto by year (first row containing the year wins).
    // Buses (autos.types.bus) play busDieselDrive from busFrom; before that they use the era's car loop.
    vehicleEras: { rows: [[1900, 1927, 'carModelTDrive'], [1928, 1949, 'car1930s40sDrive'], [1950, 2100, 'car1950sDrive']], busFrom: 1950,
                   hornChance: 0.08 },   // chance an auto honks when it turns at a junction near the camera (carHorn)
    // Trains: idle ↔ running crossfade, whistle at departure/arrival, onboard bed near a moving train
    train: { fadeSeconds: 2.5, startLeadSeconds: 34, startFadeSeconds: 4, startRange: 900, whistleOnDepart: 0.3, whistleOnArrive: 0.15, whistleRandomPerSec: 1 / 900, onboardRadius: 14, onboardFade: 22 },
    shovelBelowM: 30,          // snow shovelling (sfx snowShovel) is heard with the camera this close to the ground
    // Walk-mode footsteps. Surface under the camera: board walks/docks → plank (until the planks go: sidewalks.businessEnd), later sidewalks → stone,
    // roadway or yard → gravel; snow cover and mud override. metresPerStep: stride; the sprint stride is longer.
    footsteps: { metresPerStep: 0.8, sprintMetresPerStep: 1.1, snowAbove: 0.45, mudAbove: 0.4, offRoad: 'footstepsGravel', plankUntilYear: 1920, sidewalkBand: [0.5, 3.2] },
    // Mud: after rain (roadWet) or in the thaw months, when there's no snow cover
    mud: { thawMonths: [3, 4], thawLevel: 0.7 },
    // Fires: the big-flame loop plays above this flame strength; and the roof-fall crack (dockBreak) when a fire's shell collapses
    fireLoudFlames: 0.5,
    // Places that make sound. `match` is tested (case-insensitive) against a building's name, first kind to match wins; kind `home` = any unnamed
    // building of homeArea m². loops = looping hooks (nearest maxConcurrent get voices; hook gates apply); random = hooks fired about N times/second
    // from the nearest 3 sites; at = hooks fired at those clock hours (every site kind has its own list, nearest 2 ring). A loop/random may be written
    // {name, gate:{…}} to add a gate for just this kind. Sites exist only while the building stands (born/died).
    sites: {
      factory:    { match: 'factory|foundry|manufactur|brewery|packing|\\bworks\\b|\\bmill\\b|\\bplant\\b|cannery|creamery|elevator', loops: ['factoryAmbience'], at: { factoryWhistle: [7, 12, 17] } },
      sawmill:    { match: 'saw ?mill|lumber|planing|sash and door', loops: ['lumberMill'], random: { woodChop: 0.15 } },
      blacksmith: { match: 'blacksmith|smithy|\\bforge\\b|farrier|horseshoe', loops: ['blacksmithForge'], random: { blacksmithAnvil: 0.25, blacksmithQuench: 0.015 } },
      tinsmith:   { match: 'tinsmith|tinner|sheet metal|plumb', random: { tinsmith: 0.15 } },
      print:      { match: 'printing|printer|press\\b|newspaper|tribune|telegram|free press|publish', loops: ['printingPress'], random: { typewriterTyping: 0.08, typewriterBell: 0.02 } },
      depot:      { match: 'station|depot|telegraph|c\\.? ?p\\.? ?r\\.?\\b', random: { telegraphKey: 0.1 } },
      saloon:     { match: 'saloon|hotel|tavern|\\bbar\\b|\\bpub\\b|brewery tap|beer', loops: ['barAmbience', 'saloonPiano'], random: { barGlassClink: 0.12, dishesBreak: 0.003 } },
      shop:       { match: 'store|shop|grocer|bakery|butcher|market|emporium|merchant|dry goods|hardware', random: { cashRegister: 0.04 } },
      church:     { match: 'church|cathedral|chapel|presbyterian|methodist|baptist|anglican|parish|synagogue|temple', random: { churchBell: 0.03 } },
      school:     { match: 'school|college|academy|collegiate|university', loops: [{ name: 'kidsPlaying', gate: { dow: [1, 5], hour: [[10.25, 10.5], [12, 13], [15.25, 16]] } }],
                    at: { schoolBell: [8.75, 10.25, 10.5, 12, 13, 15.25] } },
      livery:     { match: 'livery|stable|\\bbarn\\b|feed|horse', random: { horseWhinny: 0.012, dogsBarking: 0.01 },
                  yearFade: { horseWhinny: [[1850, 1], [1915, 1], [1925, 0.6], [1935, 0.25], [1945, 0.08], [1955, 0.02], [1960, 0]] } },   // horses only, and they fade out as stables became shops and garages; moos come from the cows themselves (animals.backyardCow), not from the building
      farm:       { match: 'farm|ranch|dairy', loops: ['cattleHerd'], random: { cattleMoo: 0.03, chickens: 0.05, dogsBarking: 0.02, wellPump: 0.02, gateCreak: 0.01, horseWhinny: 0.01, roosterCrow: 0.01 } },
      home:       { match: null, homeArea: [30, 300], homeMaxFloors: 3, loops: ['cookingSizzle', 'cookingBoil', 'sewingMachine', 'loomWeaving', 'spinningWheel', 'rainRoofDrip'],
                    random: { cookingChop: 0.1 } },
    },
    // Fixed places not in the building data (farm = the two windmill sites, from CONFIG.windmills.list)
    extraSites: { windmills: { kind: 'farm', loops: ['windmill'] } },
    ambient: {
      windNoise: {
        lowpassFrequencyHz: 280,
        lowpassQ: 0.6,
        gain: 0,          // general ambience MUTED for now (was 0.09) — to return once it's better and has better assets; storms still swell it (weather.windGain)
      },
      // churchBell: {
      //   toneFrequenciesHz: [220, 330, 440, 550],
      //   gainPerTone: 0.04,         // amplitude of the loudest (first) tone; others scale down
      //   decaySeconds: 4,
      //   repeatMinMs: 20000, repeatMaxMs: 40000,
      //   startDelayMinMs: 6000, startDelayMaxMs: 8000,
      // },
      // hoofbeats: {
      //   stepGapSeconds: 0.22,
      //   gain: 0.15,
      //   decaySeconds: 0.18,
      //   repeatMinMs: 8000, repeatMaxMs: 15000,
      //   startDelayMs: 12000,
      // },
    },
  },

  // ── City tiles ───────────────────────────────────────────────────────
  // The rest of the city as plain shapes: OSM footprints dated from the assessment roll, in 1 km tiles
  // (tools/build_building_tiles.py → data/tiles/b). Loaded within loadRadiusM of the camera (half the altitude
  // counts as distance), dropped past unloadRadiusM; maxPending fetches at once. roofPitch = gable rise per metre
  // of half-width. Colours: houses and garages by era (siding) with shingle roofs, the rest by kind.
  cityTiles: {
    index: './data/tiles/b/index.json',
    loadRadiusM: 5000, unloadRadiusM: 6000, maxPending: 4, roofPitch: 0.55, snowColor: 0xF2F4F7,
    skeletonRoofs: true,   // houses with an inside corner (L, T…): one straight-skeleton roof, ridges joined (false: a roof per rectangle)
    castShadow: true,   // outer-city buildings (and landmarks) cast shadows where the sun's shadow box reaches (lighting.sun.shadowFollow)
    palette: {
      siding: {
        pre1940: [0xE8E2D2, 0xD9D2BE, 0xB8C4B0, 0xA9B4BC, 0xE2DCC8, 0x9C8C74],
        mid:     [0xF0EEE6, 0xE8DDB0, 0xBCD0DC, 0xC8DCC4, 0xE0C8BC, 0xD8D0C0],
        late:    [0xC8B898, 0x9C7E5E, 0xB8A888, 0xA8A49C, 0xD4C8B0, 0x7E6A54],
        new:     [0x9A9C9E, 0x55585C, 0xE8E8E4, 0xA89C8C, 0x6E7478, 0xC8C4BC],
      },
      shingles: [0x3C3C3E, 0x4A4038, 0x2A2A2C, 0x5A5650, 0x4C5248],
      walls: {
        apartments:    [0x8E4A3A, 0xA0705A, 0xC0A888, 0x7A4434, 0xB8B0A4],
        commercial:    [0xB8AE9C, 0x9C9A96, 0x8E5A48, 0xC8C0B0],
        industrial:    [0xB4B8BA, 0x9EA4A8, 0xC8C4B8],
        institutional: [0x8E5442, 0xB49A7C, 0xA8A098],
        other:         [0xA89C88, 0x9A9690, 0xB8AC98],
      },
      flatRoof: [0x6E6C68, 0x5C5A58, 0x7E7A72],
    },
    // Every house has a flue (Mike, 2026-10-26: gas furnaces and water tanks — at least a metal pipe, steaming in the
    // cold). brickShare by era (<1930, <1950, <1975, later) is the share with a masonry chimney on the ridge; the rest get a
    // metal B-vent through the roof slope. Both puff like the hand-built stacks (CONFIG.chimneys): coal smoke before the
    // building's gas switch year, then winter vapour only. Shares are guesses.
    chimneys: { brickShare: [0.85, 0.75, 0.5, 0.15], flue: { halfM: 0.08, aboveRoofM: 0.9, colour: 0x9C9EA0 }, smoke: true },
  },

  // Painted / printed roof graphics, flat on a city-tile roof (initRoofDecals). centre and the ground point are world x
  // (east), z (south) m; along = the text's reading direction (unit x, z); the text's top is to its left as seen from
  // above. y = the terrain under groundAt (the building's own ground point: its first part's centroid) + topM.
  roofDecals: [
    { name: 'Canada Life Centre roof banner', born: 2022, died: 0, kind: 'canadaLife',   // Mike, 2026-11-05: "as of 2022"; size and place by eye from his aerial view
      centre: [-599.6, 294.2], along: [0.3275, 0.9452], lengthM: 100, widthM: 30, groundAt: [-577.65, 225.78], topM: 20 },
  ],
  // ── City fences (tools/parcel_fences.py → data/tiles/f) ────────────
  // Back- and side-yard fences on the property lines of houses built 1946 on (the City's assessment parcels): never in
  // front yards; a fence between neighbours from just behind the house front, returns from the lot lines to the house.
  // Chain link before the 1970s mostly, wood privacy after (a guess, made in the tool). Loaded within loadRadiusM.
  cityFences: {
    index: './data/tiles/f/index.json', loadRadiusM: 900, unloadRadiusM: 1150, maxPending: 2, stepM: 8,
    heights: [1.2, 1.8],   // [chain link, wood] m
    chainColour: 0x9A9EA0, woodColours: [0x8A6A48, 0x7A6450, 0x9C8C74, 0x6E6A62, 0xA08C6E],
  },

  // ── Aviation obstruction lights ─────────────────────────────────────
  // Red lights on anything at least minHeightM tall (Transport Canada: structures of 90 m and up are lit) from fromYear:
  // medium-intensity red flashing at night (flashPerMin, every light on one structure in step), steady red part-way
  // down tall masts, white strobes by day above strobeAboveM. City-tile buildings, landmarks (their antennas too) and
  // the OSM masts/chimneys that have a height tag (obstacles: tools/extract_obstacles.py; most OSM towers have none).
  obstructionLights: {
    minHeightM: 90, strobeAboveM: 150, fromYear: 1946, flashPerMin: 30, strobePerMin: 40, sizePx: 5,   // red ones are night-only, as in reality
    obstacles: './data/tiles/b/obstacles.json', mastPlaceholderYear: 1960,
  },

  // ── Low-memory (mobile) profile ──────────────────────────────────────
  // Deep-merged over this config on touch devices (or ?profile=mobile);
  // ?profile=desktop skips it. Same shape as the settings it overrides.
  mobile: {
    sidewalks: { concreteEverywhere: false },
    mosquitoes: { perAnchor: 24, maxAnchors: 1200, cloud: { puffs: 3, size: 4.5, opacity: 0.2, maxPx: 100, fade: [40, 200], color: 0x1A1816 } },
    earlyVegetation: { density: 0.4 },            // fewer trees in the early stands
    signs: { radiusM: 45, max: 120, atlasPx: [1024, 512] },
    terrain:  { segments: 300, outer: { hiRadiusM: 2000 } },   // 40 m grid (DEM is resampled); fewer full-resolution outer tiles
    cityTiles: { loadRadiusM: 2500, unloadRadiusM: 3000 },
    cityFences: { loadRadiusM: 500, unloadRadiusM: 650 },
    cityTrees: { drawM: 1500, nearM: 600, share: 0.6 },
    // Only buildings within 3 km. Small details and real window glass only near the camera:
    // meshes are uploaded to the GPU the first time they're visible, so far tiles never use GPU memory
    // (painted windows cover the distance). Phones share one GPU process across all tabs.
    building: { loadRadius: 3000, detailDistance: 600, roofCap: { bigDistance: 2500 } },
    glass:    { maxDistance: 700, maxPanes: 45000 },
    camera:   { pixelRatioCap: 1.25 },
    lighting: { sun: { shadowMapSize: 1024 } },
    trees:    { spacing: 14 },
    seasons:  { floeCount: 450 },
    streetLights: { spacing: 70, radius: 1800, outer: { drawM: 1400 } },
    roads: { outer: { radiusM: 8000, sampleStep: 40 } },
    scene: { roadFade: [3000, 5000] },
    trains:   { maxCars: 25 },
    storms:   { snowpack: { drifts: { radius: 150, max: 300 } } },
    animals:  { radius: { horse: 200, cow: 260, pig: 160, dog: 140, cat: 90, chicken: 80 }, max: { horse: 90, cow: 90, pig: 40, dog: 60, cat: 60, chicken: 140 } },
    autos:    { max: 50, scale: 0.4 },
  },

  // ── Minimap ─────────────────────────────────────────────────────────
  minimap: {
    canvasSizePx: 200,
    worldRangeMetres: 2500,
    backgroundColor: 'rgba(14,12,10,0.92)',
    borderColor: '#2a1e0e',
    headingColor: '#FFD080',
    riverColor: '#2B4A5C',   // muted river blue (static — doesn't follow the flood level)
    // Dot draw order, bottom → top (dots overlap at this scale; unlisted draw first)
    drawOrder: ['wood_industrial', 'iron', 'wood', 'log', 'lumber', 'brick_veneer', 'brick', 'stone'],
    // Building dots in Goad's fire-insurance atlas colours (others: their material colour)
    materialColors: {
      wood:            '#E8CF5A',   // frame — yellow
      log:             '#E8CF5A',
      lumber:          '#E8CF5A',
      brick:           '#E89AA4',   // brick — pink
      brick_veneer:    '#E89AA4',
      stone:           '#9CC9E4',   // stone — light blue
      wood_industrial: '#A6A6A6',   // industrial frame — grey
      iron:            '#7E8286',   // iron-clad — darker grey
    },
    crosshairColor: '#3a2a10',
  },

  // ── FPS / walk-mode controls ─────────────────────────────────────────
  fpsControls: {
    mouseLookSensitivity: 0.0016,
    touchLookSensitivity: 0.004,
    pinchMetresPerPx: 0.12,   // walk mode: metres moved along the view direction per pixel of pinch/spread
    pitchClampRadians: 1.48,
    minCameraY: 1.0,
  },
};
