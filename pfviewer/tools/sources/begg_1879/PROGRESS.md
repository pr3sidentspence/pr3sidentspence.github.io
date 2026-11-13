# Begg & Nursey, Ten Years in Winnipeg (1879) — fact extraction progress
Source: ~/sandbox/tenyearsinwinnipeg.pdf (280 pp; pdftotext text layer). Page-per-line text for reading:
/tmp/claude-1000/-home-mike-sandbox-pr3sidentspence-github-io-pfviewer/06776d23-2255-4e2a-b90d-7e3e896f2878/scratchpad/tyw/lines.txt
(line N = PDF page N; printed page = N-6). Rebuild with: pdftotext ~/sandbox/tenyearsinwinnipeg.pdf book_raw.txt, split on \f.
Facts: facts.jsonl via add_facts.py (stdin JSON list). Mike's request (2026-11-09): extract all facts, build a timeline/database,
then check pfviewer's contents against it.
DONE 2026-11-09: all narrative pages read; 387 facts; timeline.md + facts.json built; CHECK.md = pfviewer comparison (nothing applied yet).
After reading: build timeline (timeline.md / facts.json), then cross-check pfviewer (building_history, additions, assessment,
mcphillips_1880, roads, bridges, steamboats/ferries config) and report mismatches.
