# -*- coding: utf-8 -*-
"""Write the handoff block at the top of NEXT_SESSION.md."""
import io

p = r"C:\Users\derek\hunter-knotts\NEXT_SESSION.md"
t = io.open(p, encoding="utf-8").read()
anchor = "## 0. FIRST ACTION OF THE NEXT SESSION"
add = """## HANDOFF — written 3 Sep afternoon, end of the certificates session

READ THIS BLOCK FIRST; the sections below it are the full night+morning log.

LOGIN ANSWER FOR DEREK: all four sites are SIGNED IN right now and the
research browser is LEFT RUNNING (do not kill chrome; if port 9333 is dead,
restart via tools/browser_worker.py — persistent cookies survive, session
cookies may not). YOU WILL NOT NEED TO LOGIN AGAIN *PROBABLY* — but the only
GUARANTEE is the one-time vault step (2 minutes, Derek-only input, passwords
hidden):
    cd /d C:\\Users\\derek\\hunter-knotts
    tools\\venv\\Scripts\\python.exe tools\\vault.py set familysearch
    (repeat for ancestry, fold3, newspapers)
After that, ensure_logged_in() re-logs automatically forever. NEWSPAPERS IS
A 7-DAY TRIAL started 3 Sep — expires ~10 Sep regardless of logins; use it
for obituaries EARLY. CAVEAT learned the hard way: signed_in_tests must run
on a NORMAL site page — the imageviewer tabs have no account header and
false-negative (this cost ten minutes on 3 Sep).

STATE AT HANDOFF: 145 people (chart 114) · 222 events · 145 imaged
documents · 47 conflicts · 23 negatives · links verified 8/112. All batches
deployed + live-verified. Everything below is already registered.

IMMEDIATE QUEUE (cheapest first):
1. Walker 1908 Kentucky death record (Ancestry KY collection — find id via
   the 60716 page's related-collections sidebar, the way 60871 was found).
   Master key: fills 68/69 (62 slots).
2. NEWSPAPERS.COM OBITUARY SWEEP (trial clock): obits for the five
   master-key people — second independent route per rule 11 (certificates
   where they exist + obits beside them).
3. FS census sweep for the zero-source people (FS search URL params are
   LOOSE — use the on-page form with React native setters, or accept loose
   results and filter by parents' names in the rows).
4. German folio verifications via LOCATE->TIGHT-CROP (E0063's bride line is
   one crop away; then E0060/E0200/E0096/E0106-108/E0109; the 5 May
   Joannes Georgius Werb entry would name ahn 328/329 as parents).
5. C035 second pass (Agnes Heinlein burial: 08_0026 p.46 lower zone +
   08_0028 autumn 1779; Caspar's second marriage fiche 06-07).
6. NARA W.8184 unsaved pages (free) — the Sims/Hargrove affidavit.
7. Vandevender 1899: county-era record, NOT in 60716; also kin-lead
   'Laura E Vandevander, Goldsmith Tipton, d. 1900' (record 1225349).

CAPTURE CAPABILITIES NOW STANDING (all proven this session):
- Ancestry image capture, ANY roll: record page -> imageviewer link ->
  performance-harvest the JSON tile DESCRIPTOR (.../media/{img}.json?
  securitytoken=...) -> tiles at {img}_files/{level}/{x}_{y}.jpg with the
  same token, fetched IN-PAGE (bw.evaluate_await, credentials:'include') ->
  PIL stitch. Full recipe + pitfalls in section 8.
- Controlled reads: engine with controls name=g (Georgi, word) + name=b
  (expect=B, CAPITAL mode — never expect=Barth). VOID retries are legal
  (no vote cast); serialize engine calls (runs.json now lock-protected).
- Engine reads need images <~1500px wide per crop (CLI downscales big
  images); use locate-then-crop for register pages.

"""
assert anchor in t and "## HANDOFF" not in t
t = t.replace(anchor, add + anchor, 1)
io.open(p, "w", encoding="utf-8").write(t)
print("handoff written,", len(t), "chars")
