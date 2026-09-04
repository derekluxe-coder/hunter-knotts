# -*- coding: utf-8 -*-
"""Write the next-session MISSION (Derek's spec) into the handoff."""
import io

p = r"C:\Users\derek\hunter-knotts\NEXT_SESSION.md"
t = io.open(p, encoding="utf-8").read()
marker = "IMMEDIATE QUEUE (cheapest first):"
assert marker in t and "## NEXT-SESSION MISSION" not in t

mission = """## NEXT-SESSION MISSION — DEREK'S SPEC, 3 Sep afternoon (runs for HOURS unattended)

Four tracks IN PARALLEL (proven feasible this session: background queues +
engine at 2-3 concurrent + browser serialized + gates as the safety net;
publish/deploy serialized per batch). Derek should not need to interact:
accurate, authenticated (controls), filed everywhere (record + both Netlify
sites + gates), verified live after each batch.

TRACK G — GERMAN DEPTH, beyond generation XI (the headline).
- Goal: parents of ahn 1320 Joannes Brünner (shepherd, d. before Aug 1751)
  and 1321 Maria -> gen XII slots 2640-2643, then keep going: the family
  book 03168 and the OLDER volumes 03158 and 03159 (1641-1746!) whose frame
  maps are ALREADY SAVED in record/archives/ — centuries of depth, free,
  no login, programmatically fetchable (the Matricula recipe is standing).
- METHOD (proven): fetch frames -> scan tier to LOCATE the entry (fractional
  box) -> decisive opus read of the tight crop (<~1500px wide; the CLI
  downscales big images) -> controls g (Georgi word) + b (expect=B, CAPITAL).
  German Kurrent questions needing G/H initial discrimination still need a
  corroborated H-exemplar first (NEXT_SESSION §2).
- WHEN THE FIRST GEN-XII PERSON LANDS: there is NO hard XI ceiling in the
  code (publish computes depth dynamically; ahn arithmetic is unbounded) —
  but the chart board width / jump bar will meet its first 12-generation
  person. Let the gates speak (publish checks board width), widen the board
  if they fail, REPORT the build.py/publish.py edit per rule 8, redeploy,
  and verify BOTH Netlify sites actually show generation XII. The database
  page and both sites must carry the new depth before Track G continues.

TRACK H — BEYOND THOMAS HUNTER (ahn 64, b. ~1800 KY, Jessamine County).
- Goal: his parents (slots 128/129) — the Hunter line proper has nothing
  above gen 7. Routes in order: Jessamine County deeds/probate (FS catalog,
  signed in), 1830/1840 censuses (age brackets place his birth decade),
  Kentucky land grants + tax lists (free, state archives), Revolutionary-era
  Virginia if the paper points there. Two routes per fact (rule 11).
- CAUTION: Hunter is a common name — every candidate needs a document naming
  the relationship (the same-name trap bit twice this session: Hurter deed,
  the New Albany Harry). No chart extension on name-matches.

TRACK R — NEW RESOURCES as depth increases. When a track hits a wall, name
  the record-creating body and go to ITS archive (rule 18): diocesan
  registers for German parishes, county courts for American deeds, NARA for
  federal. Log every new source class in NEXT_SESSION so capability
  compounds. The free-German-material pattern (Claude's find) is the model.

TRACK V — VERIFY EXISTING WORK (continues the audit).
- 54 chart-link events still unaudited at decisive tier (61 scanned; 7
  verified). German folio crops queued: E0063's bride line (ONE crop away),
  E0060, E0200, E0096, E0106-108, E0109; the 5 May Joannes Georgius Werb
  entry (would name ahn 328/329 as parents outright). Then re-run
  audit_targets.py — it will regenerate against the grown record.

RUN RULES (unattended, hours):
- Batches: register -> publish -> deploy -> verify-live, per batch. Never
  hand-copy; never deploy unverified. Gates catch; when a gate fires, fix
  the DATA or the GRADE, never the gate (rule: checks encode invariants).
- Engine: serialize decisive runs or run <=3 concurrent (ledger is
  lock-protected now); VOID-on-control-failure retries are legal (no vote
  cast); one vote per reader per target; disagreements become conflicts
  with ids, never quiet corrections.
- Browser is the scarce resource: one tab-flow at a time; login tests on
  NORMAL pages only (imageviewer tabs false-negative).
- Newspapers trial dies ~10 Sep; German/Matricula and NARA never expire.
- Every rule-8 tool edit (build.py renderer widening etc.) reported in the
  session report, with whether data was touched.
- If the queue empties or a blocker needs Derek, write NEXT_SESSION and STOP
  cleanly — no filler work.

"""

t = t.replace(marker, mission + marker, 1)
io.open(p, "w", encoding="utf-8").write(t)
print("mission written,", len(t), "chars")
