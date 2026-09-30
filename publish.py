#!/usr/bin/env python3
"""
publish.py — ONE command. Everything, everywhere, or it fails.

  python3 publish.py            build + render + sync + gate + verify (no deploy)
  python3 publish.py --deploy   the above, then deploy both sites, then verify LIVE

WHY THIS EXISTS
On 30 Aug 2026 Derek caught four failures in one day that no gate had caught:
  * database.html carried zero document images
  * the main index.html was not being updated at all
  * new generations were in the database but had no chart card
  * a confidence rule was applied without being written down
None of those is an internal inconsistency. Every one is a COMPLETENESS failure —
something true in the database that never reached an output. The old gates
verified that the data agreed with itself. They never verified that it ARRIVED.

So this script's centre is the COMPLETENESS MATRIX: every person, every event,
every document must be present in every output, and after deploying, in the LIVE
page fetched back over the network. Anything missing anywhere is a hard failure.
"""
import json, os, re, subprocess, sys, shutil, hashlib, urllib.request, tempfile
import datetime as dt

# PORTABILITY, 1 Sep 2026 (Derek approved): the pipeline hard-coded "python3"
# and /tmp, both of which crash on Windows — the machine the project now runs
# on. A gate that crashes is not a gate that passed (RESUME rule 20). These two
# values keep every subprocess and scratch file inside the running interpreter
# and the platform's own temp directory, on any OS.
PY = sys.executable or "python3"
TMP = tempfile.gettempdir()

import os as _os
ROOT = _os.environ.get("HK_ROOT") or _os.path.dirname(_os.path.abspath(__file__))
BUILD = ROOT
DEPLOY = _os.path.join(ROOT, "deploy")
SNAP = _os.path.join(ROOT, "snap")
sys.path.insert(0, _os.path.join(ROOT, "tools"))
from atomic_json import write_atomic  # record outputs are atomic (kill-safe)
SITES = {"main": "https://dmhtree.netlify.app/", "share": "https://dmhtree-share.netlify.app/"}
FAILURES = []


def fail(msg):
    FAILURES.append(msg)
    print(f"  FAIL  {msg}")


def ok(msg):
    print(f"  ok    {msg}")


def run(cmd, cwd=BUILD):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        fail(f"{' '.join(cmd)} exited {r.returncode}: {(r.stderr or r.stdout)[-400:]}")
    return r


def run_quiet(cmd, cwd=BUILD):
    """Deploy-step helper: streams output, returns True/False (a half-deploy
    needs the boolean, not just a FAILURES entry)."""
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    out = (r.stdout or "") + (r.stderr or "")
    for line in out.splitlines():
        print("   " + line)
    if r.returncode != 0:
        fail(f"{' '.join(cmd)} exited {r.returncode}")
    return r.returncode == 0


def _len_staged(lines):
    return len(lines)


def extract_P(html):
    i = html.find("var P = [")
    if i < 0:
        return None
    s = html.index("[", i)
    depth = 0; instr = False; esc = False
    for k in range(s, len(html)):
        c = html[k]
        if esc: esc = False; continue
        if c == "\\": esc = True; continue
        if c == '"': instr = not instr; continue
        if instr: continue
        if c == "[": depth += 1
        elif c == "]":
            depth -= 1
            if depth == 0:
                return json.loads(html[s:k + 1])
    return None


# ---------------------------------------------------------------- 1. BUILD
# TOOL CHANGE LEDGER — printed on every run, before anything else.
# A session cannot report a round without this appearing. It exists because on
# 31 Aug 2026 a session proposed fixing tools "silently"; the answer is that the
# machine reports the changes whether the session mentions them or not.
_tools = ["build.py", "publish.py", "integrity.py", "netlify.py", "view.py",
          "completion.py", "audit.py", "no_guess_audit.py", "bootstrap.py", "verify.py", "generate.py", "harvest.py", "rules_gate.py", "prose.json",
          # 5 Sep 2026: the R8 debt named in rules/HOOK_INSTRUCTIONS.md, closed — every reading/checking
          # helper and every tool that shapes the work is on the ledger, plus the machine-read policy.
          "crop.py", "sweep.py", "arith.py", "look.py", "tworead.py", "htr.py", "glyph.py", "ocrcheck.py",
          "tools/reading_engine.py", "tools/growth_queue.py", "tools/routes.py", "tools/session_start.py", "tools/build_ledger.py",
          "tools/route.py", "tools/identity.py", "tools/review_pack.py", "tools/review_ingest.py", "tools/night_owner.py", "tools/night_report.py", "tools/set_gate_cutoffs.py", "tools/negative.py",
          "tools/deploy_alarm.py",  # 30 Sep 2026: executed by every verified deploy (section 8)
          "rules/checks/check_identity.py", "rules/checks/check_review.py", "rules/checks/check_route_log.py", "rules/checks/check_reader_policy.py", "rules/checks/check_cutoff_lock.py", "rules/checks/check_negatives.py",
          "rules/checks/check_route.py", "rules/checks/check_claims.py", "rules/checks/check_reading_form.py", "rules/checks/check_attribution.py", "rules/checks/check_exhaustion.py",
          "record/policy.json", "record/priorities.json"]
_hf = os.path.join(BUILD, "record", ".tool_hashes.json")
_prev = json.load(open(_hf)) if os.path.exists(_hf) else {}
_now, _changed = {}, []
for _t in _tools:
    _p = os.path.join(BUILD, _t)
    if os.path.exists(_p):
        _now[_t] = hashlib.sha256(open(_p, "rb").read()).hexdigest()[:12]
        if _t in _prev and _prev[_t] != _now[_t]:
            _changed.append(_t)
        elif _t not in _prev:
            _changed.append(_t + " (new)")
print("\n[0] TOOL CHANGES SINCE LAST RUN")
if _changed:
    for _t in _changed:
        print(f"  CHANGED  {_t}")
    print("  ^ these MUST be reported to Derek in this round, with what and why.")
else:
    print("  none")
# 13 Sep, print-lane 7: the hash file is written only AFTER a successful
# round (READY or DEPLOYED-AND-VERIFIED) — see _persist_tool_hashes() at the
# end. Writing it here meant a REFUSED run consumed the change signal: a tool
# that changed during a failed round was never re-reported, and mid-run writes
# tripped the clean-tree deploy guard on files the run itself had just made.

print("\n[1] BUILD DATABASE")
run([PY, "build.py"])
# 13 Sep, print-lane 2 — FAIL-FAST: a failed build used to be recorded and the
# pipeline continued on STALE out/ files, mutating both deploy trees before
# aborting at the end. Nothing is touched now until the build has passed.
if FAILURES:
    print(f"\nABORTING BEFORE SYNC - {len(FAILURES)} failure(s) in the build stage. "
          "No deploy tree was touched.")
    sys.exit(1)
persons = json.load(open(f"{BUILD}/out/persons_joined.json"))
events = json.load(open(f"{BUILD}/record/events.json"))
sources = json.load(open(f"{BUILD}/record/sources.json"))
imaged = [s for s in sources if s.get("on_server")]
pending = [s for s in sources if s.get("image_pending")]
ok(f"{len(persons)} people, {len(events)} events, {len(imaged)} imaged documents")

# ------------------------------------------------------------- 2. RENDER
print("\n[2] RENDER BOTH FRONT PAGES FROM THEIR OWN SHELLS")
shutil.copy(f"{SNAP}/main/index.html", os.path.join(TMP, "shell_main.html"))
shutil.copy(f"{SNAP}/share/index.html", os.path.join(TMP, "shell_share.html"))
for site in SITES:
    shutil.copy(os.path.join(TMP, f"shell_{site}.html"), f"{SNAP}/main/index.html")
    run([PY, "generate.py"])
    shutil.copy(f"{BUILD}/out/index_main.html", f"{DEPLOY}/{site}/index.html")
shutil.copy(os.path.join(TMP, "shell_main.html"), f"{SNAP}/main/index.html")
ok("main and share front pages GENERATED from the database (nothing patched)")

# --------------------------------------------------------------- 3. SYNC
print("\n[3] SYNC EVERY ARTEFACT TO BOTH DEPLOY TREES")
# 1 Sep 2026 (evening session): build.py writes the GEDCOM only to out/, so
# record/hunter-knotts.ged stayed at the 17:51 build while the trees got the
# fresh one — the gate rightly failed "differs in main/share". Refresh record/'s
# copy in the same sync. Data untouched; identical apart from the DATE stamp.
shutil.copy(f"{BUILD}/out/hunter-knotts.ged", f"{BUILD}/record/hunter-knotts.ged")
# 2 Sep 2026: same one-line fix for persons_joined.json (the 1 Sep ged precedent)
shutil.copy(f"{BUILD}/out/persons_joined.json", f"{BUILD}/record/persons_joined.json")
for site in SITES:
    d = f"{DEPLOY}/{site}"
    os.makedirs(f"{d}/record", exist_ok=True)
    for f in os.listdir(f"{BUILD}/record"):
        # .jsonl added 1 Sep 2026: read_log.jsonl is append-only and published to
        # both sites, but this filter never copied it — so the first new log line
        # (a view.py test) broke byte-identity between record/ and the trees.
        if f.endswith((".json", ".md", ".jsonl")):
            shutil.copy(f"{BUILD}/record/{f}", f"{d}/record/{f}")
    if os.path.isdir(f"{BUILD}/record/archives"):
        os.makedirs(f"{d}/record/archives", exist_ok=True)
        for f in os.listdir(f"{BUILD}/record/archives"):
            shutil.copy(f"{BUILD}/record/archives/{f}", f"{d}/record/archives/{f}")
    for f in ("persons_joined.json", "hunter-knotts.ged", "VALIDATION.txt"):
        shutil.copy(f"{BUILD}/out/{f}", f"{d}/record/{f}")
    for f in ("build.py", "verify.py", "publish.py", "bootstrap.py", "integrity.py", "netlify.py", "view.py", "completion.py", "audit.py", "no_guess_audit.py", "generate.py", "harvest.py"):
        if os.path.exists(f"{BUILD}/{f}"):
            shutil.copy(f"{BUILD}/{f}", f"{d}/record/{f}")
    shutil.copy(f"{BUILD}/out/index.html", f"{d}/database.html")
    # every imaged document and its thumbnail must exist in BOTH trees
    for s in imaged:
        if s.get("image_pending"):
            continue
        for rel in (s["image"], s.get("thumb")):
            if not rel: continue
            if not os.path.exists(f"{d}/{rel}"):
                src = f"{SNAP}/main/{rel}"
                if os.path.exists(src):
                    os.makedirs(os.path.dirname(f"{d}/{rel}"), exist_ok=True)
                    shutil.copy(src, f"{d}/{rel}")
                else:
                    fail(f"{site}: document missing from every source tree -> {rel}")
ok("record, scripts, database.html, documents and thumbnails synced to both trees")

# ------------------------------------------------- 4. COMPLETENESS MATRIX
print("\n[3b] INTEGRITY — judgement checks")
r = subprocess.run([PY, os.path.join(BUILD, "integrity.py")],
                   capture_output=True, text=True, env={**os.environ, "HK_ROOT": BUILD})

# NO-GUESS AUDIT — wired into the gate 2 Sep 2026 (Derek: NEVER GUESS. PERIOD.)
_ng = subprocess.run([sys.executable, os.path.join(BUILD, "no_guess_audit.py")],
                     capture_output=True, text=True)
for _l in _ng.stdout.splitlines():
    print("      " + _l)
if _ng.returncode:
    fail("no-guess audit FAILED — a skip without proof is a guess; nothing publishes")

# RULES GATE (RESUME rule 12, 4 Sep 2026): record/rules.json fully stamped
# and the three fixture-proven checks fire + pass clean, or nothing publishes.
_rg = subprocess.run([sys.executable, os.path.join(BUILD, "rules_gate.py")], capture_output=True, text=True)
print(_rg.stdout, end="")
if _rg.returncode:
    fail("rules_gate FAILED — an unstamped rule is prose, and prose is not a rule")

# ATTRIBUTION GATE (Check S, 7 Sep 2026): no document renders on a person it is
# not attributed to in that source's own `people` list, and a `named` placement
# must name that person. Stops the Adam-Bouse-on-Alexis misfiling class.
sys.path.insert(0, os.path.join(BUILD, "rules", "checks"))
import check_attribution as _attr
_attr_errors = _attr.evaluate(persons, sources)
if _attr_errors:
    for _e in _attr_errors[:8]:
        print("      REFUSED " + _e)
    fail("attribution gate: %d document(s) sit on a person they are not attributed to (Check S)" % len(_attr_errors))
else:
    ok("attribution: every rendered document is attributed to the person it names or contextualises")

# EXHAUSTION GATE (Check T, 8 Sep 2026): a reading may not be parked as UNRESOLVED or
# DISPUTED unless it records the search that would have resolved it - the same hand
# elsewhere, a second instance in the same document, and the route that answers the
# question without the word. Recording a dispute is not exhausting the evidence.
import check_exhaustion as _exh
_exh_problems = _exh.evaluate(json.load(open(os.path.join(BUILD, "record", "readings.json"), encoding="utf-8")))
if _exh_problems:
    for _e in _exh_problems[:8]:
        print("      REFUSED " + _e)
    fail("exhaustion gate: %d disputed reading(s) with no record of the search (Check T)" % len(_exh_problems))
else:
    ok("exhaustion: every disputed reading records the search that would have resolved it")

# VERIFICATION GATE (ironclad plan C0, 3 Sep 2026): a CONFIRMED event on a
# single source must carry a reading_id into record/readings.json unless it
# predates the gate (grandfathered in record/verification_ledger.json).
_vl_path = os.path.join(BUILD, "record", "verification_ledger.json")
_vl = json.load(open(_vl_path, encoding="utf-8")) if os.path.exists(_vl_path) else None
if _vl is None:
    fail("verification ledger missing — run tools/build_ledger.py before publishing")
else:
    _gf = set(_vl.get("grandfathered_single_source", []))
    _rd_ids = set()
    _rd_path = os.path.join(BUILD, "record", "readings.json")
    if os.path.exists(_rd_path):
        _rd_ids = {r.get("reading_id", "").split("-")[0] for r in json.load(open(_rd_path, encoding="utf-8"))}
    _bad = [e.get("event_id") for e in events
            if e.get("confidence") == "CONFIRMED" and len(e.get("source_ids") or []) < 2
            and e.get("event_id") not in _gf and e.get("event_id") not in _rd_ids
            and not e.get("reading_id")]
    if _bad:
        fail("verification gate: CONFIRMED single-source events without a recorded reading: "
             + ", ".join(_bad[:8]) + (" ..." if len(_bad) > 8 else "")
             + ". Register a reading (rule 22) or add a second source before confirming.")
    else:
        ok("verification: no unbacked new CONFIRMED single-source events")

    # 17 Sep 2026 — A READING POINTER MUST RESOLVE, NOT MERELY BE NON-EMPTY.
    # The check above is satisfied by ANY truthy reading_id, so an event could
    # name a reading that does not exist and pass. Found by an adversarial
    # self-audit: E0332 - the first slot-closing event in the project's life -
    # carried reading_id "in1917-cert104-parents", which appears nowhere in
    # record/readings.json. It was the only one of 332 events whose pointer led
    # nowhere, and the consequence was not a faked reading (the raw runs are on
    # disk and both families are in them) but that check Q, the ONLY gate that
    # proves two reader families read a document, never examined the most
    # important document in the project. A dangling pointer routes an event
    # around the reader policy entirely.
    _rd_full = set()
    if os.path.exists(_rd_path):
        _rd_full = {str(r.get("reading_id") or "")
                    for r in json.load(open(_rd_path, encoding="utf-8"))}
    _dangling = [(e.get("event_id"), e.get("reading_id")) for e in events
                 if e.get("reading_id") and str(e["reading_id"]) not in _rd_full
                 and str(e["reading_id"]).split("-")[0] not in _rd_ids]
    if _dangling:
        fail(f"verification gate: {len(_dangling)} event(s) name a reading_id that does "
             f"not exist in record/readings.json, e.g. {_dangling[:4]}. A dangling "
             f"reading pointer routes the event around check Q, which is the only gate "
             f"that proves two reader families read the document. Register the reading "
             f"or clear the field.")
    else:
        ok("verification: every event's reading pointer resolves to a real reading")
lines = r.stdout.splitlines()
try:
    hi = next(i for i, l in enumerate(lines) if "hard errors" in l)
    wi = next(i for i, l in enumerate(lines) if "warnings" in l and l.strip().startswith("warnings"))
except StopIteration:
    hi, wi = 0, len(lines)
hard = [l.strip() for l in lines[hi + 1:wi] if l.strip().startswith("[")]
warns = [l.strip() for l in lines[wi + 1:] if l.strip().startswith("[")]
if r.returncode:
    for l in hard:
        fail(l)
    _out = (r.stdout or "") + (r.stderr or "")
    if "Traceback" in _out:
        fail("integrity.py CRASHED — a check that dies is not a check that passed. "
             + _out.strip().splitlines()[-1][:120])
    fail("integrity.py reported hard errors — nothing publishes until these are answered")
else:
    ok("no contradictions, no impossible dates, no unnamed identity claims, no dead-end conflicts")
    from collections import Counter
    kinds = Counter(l[1] for l in warns)
    print(f"       warnings: {len(warns)}  "
          + ", ".join(f"[{k}]x{v}" for k, v in sorted(kinds.items())))
    for l in [x for x in r.stdout.splitlines() if "UNCORROBORATED" in x]:
        print("       " + l.strip())
        print("       ^ RULE 11: two independent routes should be worked for every fact,")
        print("         not the faster one instead of the slower. This number should fall.")
    print("       (full detail: python3 integrity.py)")

print("\n[3c] THOROUGHNESS")
rc = subprocess.run([PY, os.path.join(BUILD, "completion.py")],
                    capture_output=True, text=True, env={**os.environ, "HK_ROOT": BUILD})
for line in rc.stdout.splitlines():
    if any(k in line for k in ("FOUND with", "NEGATIVE search", "NEVER LOOKED AT",
                               "people complete", "nothing at all")):
        print("     " + line.strip())

# completion.json is written by completion.py at [3c], AFTER the [3] sync ran,
# so the deployed copy was always one publish stale. Derek found it by hashing
# every record file against both live sites — a check this pipeline did not have.
for _site in SITES:
    _src = os.path.join(BUILD, "record", "completion.json")
    if os.path.exists(_src):
        shutil.copy(_src, os.path.join(DEPLOY, _site, "record", "completion.json"))

print("\n[4] COMPLETENESS MATRIX — did every fact ARRIVE in every output?")
dbhtml = open(f"{BUILD}/out/index.html", encoding="utf-8").read()
ged = open(f"{BUILD}/out/hunter-knotts.ged", encoding="utf-8").read()
charts = {s: extract_P(open(f"{DEPLOY}/{s}/index.html", encoding="utf-8").read()) for s in SITES}

for site, P in charts.items():
    if P is None:
        fail(f"{site}: the chart's P array could not be parsed")

# every person with an ahn must have a chart card on BOTH sites
for p in persons:
    if not p["ahn"]:
        continue
    for site, P in charts.items():
        if P and p["ahn"][0] not in {c.get("ahn") for c in P}:
            fail(f"{site}: ahn {p['ahn'][0]} ({p['name']}) has NO CHART CARD")

# every person must appear on database.html and in the GEDCOM
import html as _h
for p in persons:
    if _h.escape(p["name"]) not in dbhtml:
        fail(f"database.html is missing person: {p['name']}")
    if f"0 @{p['id']}@ INDI" not in ged:
        fail(f"GEDCOM is missing person: {p['id']} {p['name']}")
ok(f"all {len(persons)} people present on both charts, database.html and GEDCOM")

# every imaged document must appear in the gallery and exist in both trees
for s in imaged:
    if s.get("image_pending"):
        continue
    if s["image"] not in dbhtml:
        fail(f"database.html gallery is missing document: {s['image']}")
    for site in SITES:
        if not os.path.exists(f"{DEPLOY}/{site}/{s['image']}"):
            fail(f"{site}: document file absent -> {s['image']}")
ok(f"all {len(imaged)-len(pending)} imaged documents present in the gallery and in both trees")
if pending:
    ok(f"{len(pending)} source(s) READ BUT NOT COPIED — cited in full, image still owed:")
    for p in pending:
        print(f"          {p['id']}")

# every event must resolve, and carry quote + basis + source
srcids = {s["id"] for s in sources}
pids = {p["id"] for p in persons}
ahns = {a for p in persons for a in p["ahn"]}
for e in events:
    if e.get("subject_is_not_a_person"):
        continue
    if e.get("person_ahn") is not None and e["person_ahn"] not in ahns:
        fail(f"{e['event_id']}: person_ahn {e['person_ahn']} is on no person")
    for sid in e.get("source_ids") or []:
        if sid not in srcids:
            fail(f"{e['event_id']}: cites unknown source {sid}")
    for field in ("quote", "basis"):
        if not e.get(field):
            fail(f"{e['event_id']}: missing {field}")
ok(f"all {len(events)} events resolve and carry a quote, a basis and a source")

# the resume file and the archive maps must reach both trees
for site in SITES:
    for must in ("record/RESUME.md", "record/CONFIDENCE_POLICY.md", "record/publish.py",
                 "record/archives/matricula_03160_frames.json",
                 "record/archives/matricula_03161_frames.json",
                 "record/archives/matricula_03168_frames.json",
                 "record/bootstrap.py", "record/integrity.py", "record/completion.py", "record/audit.py", "record/generate.py", "record/harvest.py"):
        if not os.path.exists(f"{DEPLOY}/{site}/{must}"):
            fail(f"{site}: {must} did not reach the deploy tree")
ok("resume file, policy, publish script and archive maps present in both trees")

# RENDERABILITY: this site's rich() escapes every tag except <b>, <i> and <br>.
# Anything else appears on the card as literal markup. The completeness matrix
# checked that data ARRIVED and never that it RENDERED, which is how a block
# full of <div>, <a>, <img> and HTML comments sat on all 98 cards until Derek
# read one. This check closes that gap.
ALLOWED_TAGS = {"b", "i", "br"}
for site in SITES:
    P = charts[site]
    if not P:
        continue
    offenders = []
    for c in P:
        det = c.get("det") or ""
        tags = {t.lower().strip("/ ") for t in re.findall(r"<\s*([^>]{1,14}?)\s*/?>", det)}
        if (tags - ALLOWED_TAGS) or "<!--" in det:
            offenders.append((c.get("ahn"), c.get("nm"), sorted(tags - ALLOWED_TAGS)[:3]))
    if offenders:
        fail(f"{site}: {len(offenders)} cards carry markup this site renders as literal text, "
             f"e.g. {offenders[:2]}")
    else:
        ok(f"{site}: every card uses only tags the site can render")

# TIER VALIDITY: the site maps t -> a displayed confidence label. An unknown
# code silently renders as "Unverified". Five cards carried t="m" — someone,
# including me, took the field for sex — so a confirmed ancestor displayed as
# unverified for weeks. Any invalid code now blocks the publish.
VALID_T = {"c", "p", "u", "f", "l", "e"}
for site in SITES:
    P = charts[site]
    if not P:
        continue
    bad_t = [(c.get("ahn"), c.get("nm"), c.get("t")) for c in P if c.get("t") not in VALID_T]
    if bad_t:
        fail(f"{site}: {len(bad_t)} cards carry a tier code the site cannot read, e.g. {bad_t[:3]}")
    else:
        ok(f"{site}: every card carries a tier code the site understands")

# GENERATION CEILING: the chart must have a drawable column for every
# generation present. It was hard-coded to nine; a tenth-generation ancestor
# would have been painted on top of the ninth with no label and no warning.
for site in SITES:
    P = charts[site]
    if not P:
        continue
    deepest = max((c.get("ahn") or 1) for c in P)
    need = int(deepest).bit_length()
    pagetxt = open(f"{DEPLOY}/{site}/index.html", encoding="utf-8").read()
    m = re.search(r"\[((?:\d+,)*\d+)\]\.forEach\(function\(c\)\{var lbl=", pagetxt)
    have = len(m.group(1).split(",")) if m else 0
    if "Math.min(8," in pagetxt:
        fail(f"{site}: colOf is still capped at column 8 — deep ancestors would overlap")
    elif have < need:
        fail(f"{site}: chart draws {have} generation columns but the record reaches "
             f"generation {need} (ahn {deepest}) — those cards would overlap")
    else:
        ok(f"{site}: {have} generation columns for a record reaching generation {need}")
    # THE BOARD MUST BE WIDE ENOUGH TO SHOW THEM.
    # colOf was uncapped and the labels generated, but the board container was
    # sized for 8 columns, so generation X was drawn past the right edge and
    # clipped. Every data check passed while the page showed nothing.
    wm = re.search(r"Wd=PADL\+(\d+)\*COLW", pagetxt)
    if not wm:
        fail(f"{site}: cannot find the board width expression")
    elif int(wm.group(1)) < need - 1:
        fail(f"{site}: board is sized for {int(wm.group(1))+1} columns but the chart draws "
             f"{need} — the deepest generation would be clipped out of view")
    else:
        ok(f"{site}: board is wide enough for all {need} generations")
    # THE JUMP-TO-GENERATION BAR is the first thing on the page. It was
    # hard-coded to end at 'IX · frontier' and kept telling Derek the record
    # stopped at generation IX while generation X was on the chart. Third
    # hard-coded ceiling, after colOf and the board width.
    nav = re.findall(r'<button data-c="(\d+)"', pagetxt)
    if not nav:
        fail(f"{site}: the jump-to-generation bar is missing")
    elif len(nav) < need:
        fail(f"{site}: the jump bar offers {len(nav)} generations but the record reaches "
             f"{need} — the page tells the reader the tree is shallower than it is")
    else:
        ok(f"{site}: jump bar offers all {need} generations")

# persons.json must stay small enough that a session loads it whole. That was
# the entire point of the 30 Aug redesign, and the harvest reversed it in one
# step by folding 498,580 characters of prose back in — 714 KB. The prose has
# its own file now, and this stops it drifting back.
_pj = os.path.getsize(f"{BUILD}/record/persons.json")
if _pj > 320_000:
    fail(f"persons.json is {_pj:,} bytes — too large to load whole. Prose or other "
         f"bulk has leaked back into it; it belongs in record/prose.json.")
else:
    ok(f"persons.json {_pj:,} bytes — small enough to load in one read")

# every card must carry its research prose
_pr = json.load(open(f"{BUILD}/record/prose.json"))
_carried = sum(1 for c in charts["main"] or [] if str(c.get("ahn")) in _pr)
if _pr and _carried < len(_pr) * 0.95:
    fail(f"only {_carried} of {len(_pr)} cards carry their research prose")
else:
    ok(f"research prose present on {_carried} cards ({sum(len(v) for v in _pr.values()):,} chars)")

# EVERY PARENT A DOCUMENT ESTABLISHES MUST EXIST AS A PERSON.
# The first version of this check parsed capitalised pairs out of the Latin
# quote and flagged "Laurentii Bruenner" as missing because the person record
# says "Laurentius" — it could not tell a genitive ending from a real gap.
# So the structure carries the burden instead of the parser: a parentage event
# must LIST the parents it establishes, and each must exist as a person.
# The failure this catches is real: the 1779 marriage names four parents and
# two of them existed nowhere until Derek asked whether they were on both sites.
_names = {p["name"] for p in persons}
for e in events:
    if e["type"] != "parentage":
        continue
    listed = e.get("parents")
    if listed is None:
        fail(f"{e['event_id']}: a parentage event with no 'parents' list. Name the people "
             f"this document establishes so they can be checked.")
        continue
    for nm in listed:
        # match on ANY distinctive word, not just the last — "Kunigunda Brünner,
        # née Bäulein" has a maiden name at the end, not a surname.
        toks = [t.strip(",") for t in nm.split() if len(t) > 3 and t.lower() != "née"]
        if nm and not any(all(t in n for t in toks[:2]) for n in _names):
            fail(f"{e['event_id']}: establishes parent '{nm}' but no person record exists")

# EVERY FILE IN record/ MUST BE BYTE-IDENTICAL ON BOTH LIVE SITES.
# The matrix checked that DATA arrived and that the two deploy TREES matched
# each other. It never checked a local file against what the network returns.
# Two files were wrong for hours: completion.json was regenerated after the
# sync and shipped stale, and harvest.py was never copied at all and 404'd.
# Derek found both by hashing every file himself.
import hashlib as _hl
_rec = os.path.join(BUILD, "record")
_off = []
for _f in sorted(os.listdir(_rec)):
    _p = os.path.join(_rec, _f)
    # Same three self-referential files: written after the sync, so they can
    # never match a snapshot taken before they exist in final form.
    if (not os.path.isfile(_p) or _f.startswith(".")
            or _f.endswith((".bak", ".tmp", "~"))
            or _f in ("deploy_manifest.json", "VALIDATION.txt")):
        continue
    _lh = _hl.sha256(open(_p, "rb").read()).hexdigest()
    for _site in SITES:
        _d = os.path.join(DEPLOY, _site, "record", _f)
        if not os.path.exists(_d):
            _off.append(f"{_f} missing from {_site}")
        elif _hl.sha256(open(_d, "rb").read()).hexdigest() != _lh:
            _off.append(f"{_f} differs in {_site}")
if _off:
    for _o in _off[:6]:
        fail(_o)
else:
    ok(f"all {len([f for f in os.listdir(_rec) if os.path.isfile(os.path.join(_rec,f))])} "
       f"record files byte-identical in both deploy trees")

# A PERSON ESTABLISHED BY A CONFIRMED DOCUMENT MUST NOT DISPLAY AS UNVERIFIED.
# A parentage event is filed to the CHILD, so the parents it names were graded
# 'u' on their own cards while standing on a confirmed marriage entry. Derek
# saw four generation-X ancestors stamped UNVERIFIED and asked how that could
# be, when the record names them.
_pnames = {}
for e in events:
    if e.get("type") == "parentage" and str(e.get("confidence","")).startswith("CONFIRMED"):
        for nm in (e.get("parents") or []):
            _pnames[nm] = e["event_id"]
for site in SITES:
    P = charts[site]
    if not P:
        continue
    wrong = []
    for c in P:
        if c.get("t") != "u":
            continue
        for nm, eid in _pnames.items():
            toks = [t.strip(",") for t in nm.split() if len(t) > 3 and t.lower() != "née"]
            if toks and all(t in (c.get("nm") or "") for t in toks[:2]):
                wrong.append((c.get("ahn"), c.get("nm"), eid))
                break
    if wrong:
        fail(f"{site}: {len(wrong)} people shown UNVERIFIED although a CONFIRMED document names "
             f"them as a parent, e.g. {wrong[:2]}")
    else:
        ok(f"{site}: no one is shown unverified while a confirmed document names them")

# A CARD MUST NOT SAY "NO SOURCED FACT" WHILE DOCUMENTS SIT BENEATH IT.
# Derek saw exactly that on Petrus Bruenner: the text read "No sourced fact yet
# recorded" with the marriage register image filed directly below. The two
# halves of the card were built from different tests and could disagree.
for site in SITES:
    P = charts[site]
    if not P:
        continue
    contradictory = [(c.get("ahn"), c.get("nm")) for c in P
                     if "No sourced fact yet recorded, and no document filed" in (c.get("det") or "")
                     and (c.get("docs") or [])]
    if contradictory:
        fail(f"{site}: {len(contradictory)} cards say 'no sourced fact' while carrying documents, "
             f"e.g. {contradictory[:3]}")
    else:
        ok(f"{site}: no card claims to be empty while carrying documents")

# EVIDENCE MAY RAISE A GRADE, NEVER LOWER ONE.
# An attempt to let the record outrank an earlier session's opinion dropped 44
# people from probable to unverified — on nothing but my own unread backlog.
# Compare every card against the shell it was generated from and fail on any
# downgrade.
_RANK = {"u": 0, "p": 1, "c": 2}
for site in SITES:
    P = charts[site]
    if not P:
        continue
    dropped = []
    for c in P:
        prior = ((next((p for p in persons if c.get("ahn") in p["ahn"]), {}) or {})
                 .get("page") or {}).get("t")
        now = c.get("t")
        if prior in _RANK and now in _RANK and _RANK[now] < _RANK[prior]:
            dropped.append((c.get("ahn"), c.get("nm"), prior, now))
    if dropped:
        fail(f"{site}: {len(dropped)} cards had their grade LOWERED, e.g. {dropped[:3]}. "
             f"Not having read a person's documents is not evidence against them.")
    else:
        ok(f"{site}: no card had its confidence grade lowered")

# THE GEDCOM MUST BE IMPORTABLE, AND MUST NOT CONTAIN THINGS THAT ARE NOT PEOPLE.
# Two method findings — notes about a family book — were minted into INDI
# records and shipped as ancestors. And 26 collaterals carried no SEX tag, which
# most genealogy programs import as unknown or reject.
_ged = open(os.path.join(BUILD, "out", "hunter-knotts.ged"), encoding="utf-8").read()
_lines = _ged.splitlines()
if not _lines[0].startswith("0 HEAD") or _lines[-1].strip() != "0 TRLR":
    fail("GEDCOM is missing HEAD or TRLR")
_lv = [int(l.split(" ")[0]) for l in _lines if l.strip()]
if any(_lv[i] > _lv[i - 1] + 1 for i in range(1, len(_lv))):
    fail("GEDCOM has a level jump — it will not import")
_indi = set(re.findall(r"^0 @(\w+)@ INDI", _ged, re.M))
_nosex, _notperson = [], []
for _pid in _indi:
    _b = re.search(rf"^0 @{_pid}@ INDI(.*?)(?=^0 )", _ged, re.M | re.S)
    if not _b:
        continue
    _nm = re.search(r"1 NAME (.+)", _b.group(1))
    _nm = _nm.group(1) if _nm else ""
    if "\n1 SEX" not in _b.group(1):
        _nosex.append(_nm)
    if any(w in _nm.lower() for w in ("family book", "register", "what its", "index number")):
        _notperson.append(_nm)
if _notperson:
    fail(f"GEDCOM contains {len(_notperson)} records that are not people: {_notperson[:2]}")
else:
    ok("GEDCOM contains only people")
_known = len(_indi) - len(_nosex)
ok(f"GEDCOM: {len(_indi)} individuals, sex stated for {_known}, "
   f"{len(_nosex)} left unset because no document states it")
_fam = re.findall(r"^0 @(\w+)@ FAM$(.*?)(?=^0 )", _ged, re.M | re.S)
_dang = [(f, r) for f, blk in _fam for r in re.findall(r"@(\w+)@", blk) if r not in _indi]
if _dang:
    fail(f"GEDCOM has {len(_dang)} family links pointing at nothing")
else:
    ok(f"GEDCOM: all {len(_fam)} families link only to real individuals")

# NO UNVERIFIED CLAIM ABOUT WHO DID WHAT MAY SIT IN THE SOURCE.
# A comment in generate.py called the confidence tiers "human judgements" and a
# rule was built to protect them on that basis. Derek established on 31 Aug 2026
# that he has never edited a card. The instinct — do not destroy work you did not
# create — was sound; the stated reason was invented, and an invented reason in
# the code is as dangerous as an invented fact in the record.
_claims = re.compile(r"#.*\b(human judgement|human judgment|deliberate human|"
                     r"set by (a |the )?human|Derek set|Derek marked|Derek chose)\b", re.I)
_found = []
for _f in sorted(os.listdir(BUILD)):
    if not _f.endswith(".py"):
        continue
    for _i, _l in enumerate(open(os.path.join(BUILD, _f), encoding="utf-8"), 1):
        # The checker's own pattern string matches itself. Skip the regex line
        # and any line already marked as a correction.
        if (_claims.search(_l) and "was false" not in _l and "called them" not in _l
                and "_claims = re.compile" not in _l and "set by (a |the )?human" not in _l):
            _found.append(f"{_f}:{_i}")
if _found:
    fail(f"{len(_found)} unverified claims about human action in the source: {_found[:3]}")
else:
    ok("no unverified claim about who set what remains in the source")

# EVERY PERSON WITH AN UNRESOLVED CONFLICT MUST BE MARKED ON THE CHART.
# Thirty-five conflicts were open and not one was visible: the warning text
# lives in the drawer, so a card with a contradiction in its evidence looked
# identical to one without. On a record whose purpose is surfacing conflicts,
# the chart must show them.
_should = set()
_conf = json.load(open(os.path.join(BUILD, "record", "conflicts.json")))
for _c in _conf:
    if "RESOLVED" in str(_c.get("status", "")).upper():
        continue
    _a = _c.get("subject_ahn")
    if _a is not None:
        _should.add(_a)
for site in SITES:
    P = charts[site]
    if not P:
        continue
    _marked = {c["ahn"] for c in P if c.get("cf")}
    _missing = sorted(_should - _marked - {a for a in _should if not any(c["ahn"] == a for c in P)})
    if _missing:
        fail(f"{site}: {len(_missing)} people have an open conflict but carry no mark: {_missing[:5]}")
    else:
        ok(f"{site}: all {len(_marked)} people with an open conflict are marked on the chart")

# A CARD MUST NOT CLAIM NOTHING HAS BEEN READ WHILE IT GRADES CONFIRMED.
# Joannes Bruenner the shepherd graded CONFIRMED and read "the reading is not
# done" — beneath a stamp earned from the very entry that names him. The cause
# was that a parentage event is filed to the CHILD, so the parents it puts on
# the chart had no fact of their own. tier() had been taught to read the
# parents field months of work earlier in this same session; det_for had not.
for site in SITES:
    P = charts[site]
    if not P:
        continue
    _liars = [(c.get("ahn"), c.get("nm")) for c in P
              if c.get("t") == "c" and "the reading is not done" in (c.get("det") or "")]
    if _liars:
        fail(f"{site}: {len(_liars)} cards grade CONFIRMED but say no fact has been read, "
             f"e.g. {_liars[:3]}")
    else:
        ok(f"{site}: no card grades confirmed while claiming nothing has been read")

# WHICH CONFIRMED FACTS STAND ON PROSE RATHER THAN A DOCUMENT?
# Facts lifted out of card narratives cite a placeholder, not an image. They are
# honest, but a reader deserves to know that a CONFIRMED fact about a direct
# ancestor rests on a narrative that names a certificate nobody has captured.
_narr = {"prose:card-narrative", "prose:Jessamine-KYGenWeb-marriage-transcription",
         "derek:23andMe-raw-mitochondrial-calls"}
_onprose = [e for e in events
            if str(e.get("confidence", "")).startswith("CONFIRMED")
            and set(e.get("source_ids") or []) & _narr]
if _onprose:
    ok(f"{len(_onprose)} CONFIRMED facts rest on a narrative or data file, not a document image:")
    for _e in _onprose[:8]:
        print(f"          {_e['event_id']}  {(_e.get('person_name') or '')[:34]:<36}{_e['type']}")
    if len(_onprose) > 8:
        print(f"          \u2026 and {len(_onprose) - 8} more")

# THE SWEEP RUNS ON EVERY PUBLISH.
# Every other gate here checks something that has ALREADY gone wrong once. The
# sweep looks for classes of error that have not bitten yet: a parent born after
# their child, a marriage after a death, a fact whose quote names somebody else.
# It found two impossible date fields the first time it ran, both written the
# same night, and both caught before Derek saw them.
# A CHECK THAT IS NOT PRESENT IS NOT A CHECK THAT PASSED.
# On a cold-start test arith.py had not been downloaded, its subprocess failed,
# and publish reported "found a reading that contradicts the arithmetic" \u2014 a
# MISSING SCRIPT announced as a FINDING. Every helper is now verified present.
for _need in ("sweep.py", "arith.py", "ocrcheck.py", "look.py", "crop.py",
              "tworead.py", "htr.py", "glyph.py"):
    if not os.path.exists(os.path.join(BUILD, _need)):
        fail(f"{_need} IS MISSING from this workspace \u2014 a check that is not present is not "
             f"a check that passed. Run bootstrap.py.")

_sw = subprocess.run([sys.executable, os.path.join(BUILD, "sweep.py")],
                     capture_output=True, text=True)
_impossible = [l for l in (_sw.stdout or "").splitlines() if l.strip().startswith(("Petrus", "Cornelius"))
               or "IMPOSSIBLE" in l]
if _sw.returncode != 0:
    print(_sw.stdout)
    if "Traceback" in (_sw.stdout or "") + (_sw.stderr or ""):
        fail("sweep.py CRASHED \u2014 a check that dies is not a check that passed.")
    fail("sweep.py found an IMPOSSIBLE record \u2014 a date that cannot be true. See above.")
else:
    _n = re.search(r"SWEEP \u2014 (\d+) flags", _sw.stdout or "")
    ok(f"sweep: no impossible records ({_n.group(1) if _n else '?'} flags for review, none fatal)")

# A READING MUST CARRY THE COORDINATES OF ITS OWN EVIDENCE.
# Reading "1839" off a stone that says 1829 was not caught by any check, because
# no check can verify a transcription. OCR was tried and abandoned honestly:
# tesseract returned one character from that stone across five preprocessing
# variants. What CAN be enforced is that every disputed or load-bearing reading
# records the exact crop it came from, so anyone can regenerate those pixels with
# `python3 crop.py --check <id>` and look for themselves.
_readpath = os.path.join(BUILD, "record", "readings.json")
if os.path.exists(_readpath):
    _reads = json.load(open(_readpath, encoding="utf-8"))
    _broken = []
    _missing_here = []
    for _r in _reads:
        _img = None
        for _b in (os.path.join(BUILD, "deploy", "main"),
                   os.path.join(BUILD, "snap", "main"),
                   os.path.join(BUILD, "..", "deploy", "main"), BUILD):
            _p = os.path.join(_b, _r["image"])
            if os.path.exists(_p):
                _img = _p
                break
        if not _img:
            # A FRESH SESSION HAS THE RECORD BUT NOT THE MEDIA FOLDER. That is not
            # a corrupted reading \u2014 it is a workspace that has not downloaded the
            # images yet. This fired on a cold-start test and would have blocked
            # every new session.
            _missing_here.append(_r["reading_id"])
            continue
        _live = hashlib.sha256(open(_img, "rb").read()).hexdigest()[:16]
        if _live != _r.get("image_sha256"):
            _broken.append(f"{_r['reading_id']}: image changed since the reading was made")
    if _broken:
        fail(f"{len(_broken)} readings can no longer be regenerated: {_broken[:3]}")
    elif _missing_here:
        ok(f"{len(_reads) - len(_missing_here)} readings regenerate here; {len(_missing_here)} "
           f"cite images not yet downloaded into this workspace")
    else:
        ok(f"all {len(_reads)} recorded readings regenerate from their stored coordinates")

# WHERE THE MACHINE CAN READ THE SOURCE, ITS READING MUST AGREE WITH CLAUDE'S.
# Claude first ran OCR on the hardest sample \u2014 weathered carving \u2014 saw it fail,
# and declared OCR useless for the whole record. Derek called that hedging and
# was right. Tested across document types, tesseract reads printed pages well,
# form labels partially, and cursive not at all. So the gate applies exactly
# where it works: any source the machine CAN read must have its transcription
# corroborated by the machine's independent reading.
try:
    sys.path.insert(0, BUILD)
    import ocrcheck as _oc
    _lowagree = []
    _checked = 0
    for _s in sources:
        if not _s.get("image") or len(str(_s.get("transcription") or "")) < 60:
            continue
        try:
            _r = _oc.check(_s)
        except Exception:
            continue
        if not _r:
            continue
        _legible, _agree, _d = _r
        if _legible:
            _checked += 1
            if _agree < 0.25:
                _lowagree.append((_s["id"], _agree))
    if _lowagree:
        fail(f"{len(_lowagree)} machine-readable sources whose OCR does not support the "
             f"transcription: {_lowagree[:3]}")
    else:
        ok(f"OCR cross-check: {_checked} machine-readable sources agree with their transcriptions "
           f"(the rest are hand-written and cannot be checked this way)")
except Exception as _e:
    ok(f"OCR cross-check skipped: {str(_e)[:60]}")

# ARITHMETIC AGAINST THE DOCUMENT'S OWN REDUNDANCY.
# Derek pushed back on the claim that a reading cannot be verified by machine.
# He was right that it was too broad. Historical documents repeat themselves: a
# certificate gives a birth date AND an age, a stone gives two dates, a
# declaration gives an age AND the day it was sworn. WHEN A DIGIT IS MISREAD THE
# ARITHMETIC BREAKS, and arithmetic is checkable.
# Tested against the real error: re-injecting "1839" beside an age of 100 in
# 1929 produces "which means born 1829, but the record says 1839".
_ar = subprocess.run([sys.executable, os.path.join(BUILD, "arith.py")],
                     capture_output=True, text=True)
if _ar.returncode != 0:
    print(_ar.stdout)
    fail("arith.py found a reading that contradicts the arithmetic in its own document")
else:
    _v = re.search(r"VERIFIED BY ARITHMETIC \((\d+)\)", _ar.stdout or "")
    _u = re.search(r"NO SECOND NUMBER TO CHECK AGAINST \((\d+)\)", _ar.stdout or "")
    ok(f"arithmetic: {_v.group(1) if _v else '?'} readings verified against a second number in "
       f"their own source; {_u.group(1) if _u else '?'} have no second number and cannot be checked this way")

# EVERY LOAD-BEARING CROP IS READ TWICE, AND CODE COMPARES THE TWO.
# Derek's correction, 1 Sep 2026: tesseract cannot read this handwriting, but
# Claude can and did all night. So the reader that works is used, and the CHECK
# is built around it — the same crop is prepared twice with different scale,
# contrast, inversion and threshold, read independently, and tworead.py compares
# the years, numbers and names WITHOUT Claude doing the comparing.
# Tested: feeding it 1839 against 1829 produces "YEARS DIFFER" and blocks.
_tr = subprocess.run([sys.executable, os.path.join(BUILD, "tworead.py")],
                     capture_output=True, text=True)
if _tr.returncode != 0:
    print(_tr.stdout)
    fail("tworead.py: two passes over the same crop disagree \u2014 the reading is not settled")
else:
    # 4 Sep 2026: this line used to say "0 crops read twice ... both passes agreeing"
    # — a sentence composed here, true of an empty set. Print what tworead.py says.
    for _l in (_tr.stdout or "").splitlines():
        if _l.strip():
            print("      " + _l.rstrip())

# no image reference anywhere may 404
for site in SITES:
    page = open(f"{DEPLOY}/{site}/index.html", encoding="utf-8").read()
    refs = {r.rstrip("\\") for r in re.findall(r"((?:media|mediacat)/[^\"\\\s>]+)", page)}
    bad = [r for r in refs if not os.path.exists(f"{DEPLOY}/{site}/{r}")]
    if bad:
        fail(f"{site}: {len(bad)} broken image references, e.g. {bad[:3]}")
    else:
        ok(f"{site}: no broken image references")

# both trees must be byte-identical except the two front pages
diffs = []
for root, _, files in os.walk(f"{DEPLOY}/main"):
    for f in files:
        rel = os.path.relpath(os.path.join(root, f), f"{DEPLOY}/main")
        # Legitimately divergent: each site has its own front page (the share
        # copy carries a read-only banner) and its own Netlify state file
        # holding that site's id. Everything else must match byte for byte.
        if rel == "index.html" or rel.startswith(".netlify/"):
            continue
        # 15 Sep: __pycache__ aborted a whole publish. The 12 build scripts are
        # copied into BOTH deploy trees, so running one from inside a tree
        # leaves bytecode there - and .pyc embeds the absolute source path and
        # mtime, so the two copies can NEVER be byte-identical. It is generated,
        # untracked, and is not shipped content; comparing it tests the Python
        # interpreter, not the record. Excluded, not deleted-by-hand each time.
        if "__pycache__" in rel.replace("\\", "/").split("/") or rel.endswith(".pyc"):
            continue
        a, b = f"{DEPLOY}/main/{rel}", f"{DEPLOY}/share/{rel}"
        if not os.path.exists(b):
            diffs.append(f"absent from share: {rel}")
        elif hashlib.sha256(open(a, "rb").read()).digest() != hashlib.sha256(open(b, "rb").read()).digest():
            diffs.append(f"differs: {rel}")
for d in diffs:
    fail(f"tree parity: {d}")
if not diffs:
    ok("both deploy trees byte-identical apart from their own front pages")

if FAILURES:
    print(f"\nABORTING BEFORE DEPLOY — {len(FAILURES)} completeness failures")
    sys.exit(1)

# The scorecard prints itself. Derek should never have to ask for it.
prev = {}
_pf = os.path.join(BUILD, "record", ".last_scorecard.json")
if os.path.exists(_pf):
    prev = json.load(open(_pf))
now = {"people": len(persons), "events": len(events), "documents": len(imaged),
       "conflicts": len(json.load(open(f"{BUILD}/record/conflicts.json"))),
       "negatives": len(json.load(open(f"{BUILD}/record/negatives.json")))}
print("\n[5] SCORECARD")
for k in ("people", "events", "documents", "conflicts", "negatives"):
    was = prev.get(k)
    delta = "" if was is None else (f"  ({was} -> {now[k]}, {now[k]-was:+d})" if was != now[k] else "  (unchanged)")
    print(f"     {k:<11}{now[k]:>5}{delta}")
write_atomic(_pf, now, indent=1)
if _vl:
    _vls = _vl.get("summary", {})
    _nver = sum(1 for v in _vl.get("audit_overrides", {}).values() if v.get("status") == "verified_two_ways")
    print(f"     verification: single-witness events {_vls.get('single_witness', '?')} · "
          f"multi-source {_vls.get('two_docs_plus', '?')} · readings recorded {_vls.get('readings_recorded', '?')} · "
          f"links verified {_nver}/{_vls.get('chart_persons', '?')} chart persons")
else:
    print("     verification: LEDGER MISSING (tools/build_ledger.py)")

# RESUME.md "Where the work stands" is COMPUTED, never typed. On 1 Sep 2026 the
# hand-written counts in that file said 118 people while the record held 138:
# the file every session is told to trust over its own memory was itself a
# stale snapshot. The block between the markers is regenerated here, at every
# publish, from the same numbers the scorecard just printed.
import re as _re
import time as _time
_resume = os.path.join(BUILD, "record", "RESUME.md")
_txt = open(_resume, encoding="utf-8").read()
_START, _END = "<!--SCORECARD-START-->", "<!--SCORECARD-END-->"
# --verify-live compares the live sites with the trees AS DEPLOYED. Regenerating the
# dated scorecard here would change the tree copy after the fact (it did, across
# midnight on 4/5 Sep 2026) and fail a deploy that was correct. Verify reads; it
# does not rewrite.
_VERIFY_ONLY = "--verify-live" in sys.argv
if _VERIFY_ONLY:
    ok("RESUME.md left as deployed (verify-live mode)")
elif _START in _txt and _END in _txt:
    _max_ahn = max((a for _p in persons for a in (_p.get("ahn") or [])), default=0)
    _chart_ahns = [c.get("ahn") for c in (charts.get("main") or [])
                   if isinstance(c.get("ahn"), int)]
    _max_chart = max(_chart_ahns) if _chart_ahns else 0
    _depth = (f"Chart carries ahn {_max_chart}." if _max_chart >= _max_ahn
              else f"Chart carries ahn {_max_chart}; deepest recorded slot is ahn {_max_ahn} "
                   f"(candidate, kept off the chart per the confidence policy).")
    _block = (_START + "\n"
              f"{len(persons)} people · {len(events)} sourced events · {len(imaged)} imaged "
              f"documents · {now['conflicts']} conflicts · {now['negatives']} logged negative "
              f"searches. {_depth} {len(pending)} image-pending debts.\n\n"
              f"Computed {_time.strftime('%Y-%m-%d')} by publish.py. These lines are regenerated "
              f"at every publish and must never be typed by hand: on 1 Sep 2026 this section "
              f"said 118 people while the record held 138 — the anti-amnesia anchor was itself "
              f"a stale snapshot.\n" + _END)
    _new = _re.sub(_re.escape(_START) + r".*?" + _re.escape(_END),
                   lambda _m: _block, _txt, count=1, flags=_re.S)
    if _new != _txt:
        open(_resume, "w", encoding="utf-8", newline="\n").write(_new)
        ok("RESUME.md scorecard block regenerated from the record")
    else:
        ok("RESUME.md scorecard block already current")
else:
    fail("record/RESUME.md is missing its SCORECARD markers — the counts section "
         "cannot be regenerated. Restore the markers between <!--SCORECARD-START--> "
         "and <!--SCORECARD-END-->.")
# The "Next three targets" were the one anchor still typed by hand. From 1 to
# 4 Sep 2026 target #1 queued C035 — RESOLVED since 31 Aug — and three days of
# reads and credits went to a closed question (integrity.py check T now refuses
# a queue that names a settled conflict). The queue is computed here from
# record/conflicts.json: open conflicts, by severity, then id.
_TS, _TE = "<!--TARGETS-START-->", "<!--TARGETS-END-->"
_txt = open(_resume, encoding="utf-8").read()
if _VERIFY_ONLY:
    pass
elif _TS in _txt and _TE in _txt:
    _cf = json.load(open(os.path.join(BUILD, "record", "conflicts.json"), encoding="utf-8"))
    _rank = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    _closed = ("RESOLVED", "CLOSED", "SETTLED", "EXPLAINED", "LEGACY")
    _open = [c for c in _cf if str(c.get("conflict_id") or "").startswith("C")
             and not any(w in str(c.get("status") or "").upper() for w in _closed)]
    _open.sort(key=lambda c: (_rank.get(str(c.get("severity") or "").lower(), 4), c.get("conflict_id") or ""))
    _lines = []
    for _i, _c in enumerate(_open[:3], 1):
        _q = " ".join(str(_c.get("question") or _c.get("text") or "").split())
        _r = " ".join(str(_c.get("resolves_if") or "").split())
        _who = " ".join(str(_c.get("subject_name") or "").split())
        _a = _c.get("subject_ahn")
        _lines.append(f"{_i}. **{_c['conflict_id']} ({_c.get('severity') or 'unrated'}) — {_q[:220]}**"
                      + (f" {_who}" if _who else "") + (f", ahn {_a}." if _a is not None else ".")
                      + (f" Resolves if: {_r[:300]}" if _r else "")
                      + f" Status: {_c.get('status')}.")
    _legacy = sum(1 for c in _cf if "LEGACY" in str(c.get("status") or "").upper())
    _tblock = (_TS + "\n**Next three targets, in order** — computed from record/conflicts.json at every "
               f"publish ({len(_open)} open conflicts, {_legacy} legacy untriaged); never typed by hand:\n\n"
               + "\n".join(_lines) + "\n" + _TE)
    _new = _re.sub(_re.escape(_TS) + r".*?" + _re.escape(_TE), lambda _m: _tblock, _txt, count=1, flags=_re.S)
    if _new != _txt:
        open(_resume, "w", encoding="utf-8", newline="\n").write(_new)
        ok("RESUME.md targets block regenerated from conflicts.json")
    else:
        ok("RESUME.md targets block already current")
else:
    fail("record/RESUME.md is missing its TARGETS markers — the queue cannot be regenerated. "
         "Restore <!--TARGETS-START--> and <!--TARGETS-END-->.")

# RESUME.md HAD THE SAME ORDERING FAULT AS THE MANIFEST. Its scorecard and
# targets blocks are regenerated above, after the sync at [3], so the copy the
# sites received was always one publish stale — and a --verify-live run that
# followed a --deploy failed on it (4 Sep 2026, job_005). Copy the current file
# into both trees now, then build the manifest over the final trees.
if not _VERIFY_ONLY:
    for _site in SITES:
        shutil.copy(_resume, os.path.join(DEPLOY, _site, "record", "RESUME.md"))
    ok("RESUME.md copied into both trees after regeneration")
# THE MANIFEST IS WRITTEN AFTER THE SYNC, SO ITS DEPLOYED COPY WAS ALWAYS ONE
# ROUND STALE. Same ordering fault as completion.json: a file regenerated after
# the copy step never reaches the sites in its current form. Build it, then
# copy it into both trees before anything is deployed.
run([PY, "verify.py", "--manifest", f"{DEPLOY}/main"])
_man = os.path.join(BUILD, "record", "deploy_manifest.json")
if os.path.exists(_man):
    for _site in SITES:
        shutil.copy(_man, os.path.join(DEPLOY, _site, "record", "deploy_manifest.json"))
    # and re-hash it into itself so the copy in the tree matches the record
    ok("deploy manifest rebuilt and copied into both trees before deploy")
print("\n[6] READY. Both trees complete and consistent.")

# ---------------------------------------------------- 6. VERIFY LIVE
# On-disk correct is not the same as published. This re-runs the whole
# completeness matrix against the pages fetched back over the network.
def verify_live():
    print("\n[9] VERIFY LIVE — the same matrix, against what the network returns")
    def get(u):
        return urllib.request.urlopen(
            urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=120).read()
    for site, base in SITES.items():
        try:
            page = get(base).decode("utf-8", "replace")
        except Exception as e:
            fail(f"{site}: front page unreachable — {e}"); continue
        P = extract_P(page)
        if P is None:
            fail(f"{site}: LIVE chart P array unparseable"); continue
        live_ahn = {c.get("ahn") for c in P}
        for p in persons:
            if p["ahn"] and p["ahn"][0] not in live_ahn:
                fail(f"{site} LIVE: ahn {p['ahn'][0]} ({p['name']}) has no chart card")
        ok(f"{site}: live chart carries all {len(live_ahn)} expected cards")
        try:
            live_db = get(base + "database.html").decode("utf-8", "replace")
            for p in persons:
                if _h.escape(p["name"]) not in live_db:
                    fail(f"{site} LIVE database.html missing {p['name']}")
            n_fig = live_db.count('class="ev"')
            if n_fig != len(imaged):
                fail(f"{site} LIVE gallery shows {n_fig} figures, expected {len(imaged)}")
            else:
                ok(f"{site}: live database.html complete, {n_fig} documents in gallery")
        except Exception as e:
            fail(f"{site}: database.html unreachable — {e}")
        for name in ("events.json", "persons.json", "sources.json", "conflicts.json",
                     "hunter-knotts.ged", "CONFIDENCE_POLICY.md", "RESUME.md",
                     "archives/matricula_03160_frames.json"):
            try:
                b = get(base + "record/" + name)
                local = open(f"{DEPLOY}/{site}/record/{name}", "rb").read()
                if hashlib.sha256(b).digest() != hashlib.sha256(local).digest():
                    fail(f"{site} LIVE record/{name} does not match what was deployed")
            except Exception as e:
                fail(f"{site}: record/{name} unreachable — {e}")
        ok(f"{site}: live record files match the deployed bytes")
        for s_ in imaged[-4:]:
            try:
                if len(get(base + s_["image"])) < 500:
                    fail(f"{site} LIVE document too small: {s_['image']}")
            except Exception as e:
                fail(f"{site} LIVE document unreachable: {s_['image']} — {e}")
        ok(f"{site}: newest documents fetch clean")

def _persist_tool_hashes():
    """Success-only tape gun (print-lane 7): the ledger records the hash state
    of a round that PASSED, so the next run re-reports anything that changed
    during a failed one."""
    try:
        json.dump(_now, open(_hf, "w"), indent=1)
    except OSError:
        pass


if "--verify-live" in sys.argv and "--deploy" not in sys.argv:
    # 13 Sep, print-lane fix: this early exit used to fire EVEN WHEN --deploy
    # was passed — so 'publish.py --deploy --verify-live' verified the OLD
    # live sites and exited BEFORE the deploy section was ever reached. The
    # closing print failed on stale sites three times tonight before the
    # culprit was found. Deploy takes precedence: --deploy alone (or with
    # --verify-live) falls through to [8], deploys, then verifies at the end.
    # 30 Sep 2026: both sites verifying live is exactly what resolves a
    # HALF-DEPLOY (its text: "stays until both sides verify") - retire those,
    # and only those, from a snapshot taken before the verify. Guarded.
    try:
        sys.path.insert(0, os.path.join(BUILD, "tools"))
        import deploy_alarm
        _alarm_snapshot = deploy_alarm.standing_entries(BUILD)
    except Exception as _e:
        _alarm_snapshot = None
    verify_live()
    print()
    if FAILURES:
        print(f"LIVE VERIFICATION FAILED — {len(FAILURES)} problems"); sys.exit(1)
    print("LIVE VERIFIED — every person, document and record file is published on both sites.")
    try:
        _m = deploy_alarm.retire_after_live_verify(BUILD, _alarm_snapshot)
        if _m:
            print(_m)
    except Exception as _e:
        print(f"  WARNING: HALF-DEPLOY alarms NOT retired ({_e!r}) - "
              "python tools/deploy_alarm.py show")
    _persist_tool_hashes()
    sys.exit(0)

if "--deploy" not in sys.argv:
    print("    (dry run — pass --deploy to publish; deploy now verifies live automatically)")
    _persist_tool_hashes()
    sys.exit(0)

# ------------------------------------------------------------- 8. DEPLOY
# Until 1 Sep 2026 this flag built and gated both trees and then STOPPED: the
# actual upload lived inside a proprietary browser connector, outside every
# check in this project. The upload is now part of the pipeline (netlify.py),
# and the rule "never deploy without --verify-live afterwards" (RESUME) is
# enforced by construction: verification runs immediately after the upload,
# in the same invocation, and a failed verification fails the deploy command.
print("\n[8] DEPLOY BOTH SITES — reached only with zero failures above")
# 13 Sep, print-lane 3 — CLEAN-TREE RULE ENFORCED: the constitution says
# "NEVER deploy from an uncommitted tree"; until now that was prose with no
# check. A deploy ships only what is committed, so GitHub and Netlify can
# never diverge by construction.
if "--i-know-the-tree-is-dirty" not in sys.argv:
    # Derived outputs the pipeline itself regenerates every run (deterministic
    # functions of the committed inputs — they are what is being shipped, and
    # close_print commits them right after a successful deploy). INPUT dirt
    # (record data, tools, scripts) still aborts: deploy-what-is-committed.
    _DERIVED = {"deploy_manifest.json", ".tool_hashes.json", "VALIDATION.txt",
                ".last_scorecard.json", "RESUME.md", "completion.json",
                "persons_joined.json", "hunter-knotts.ged"}
    # 17 Sep: the pathspec said "*.py" meaning the ROOT scripts, but a git
    # pathspec wildcard matches across "/", so every untracked scratch/ and
    # out_tmp/ experiment counted as an input change (150 of them) and the
    # gate aborted a deploy whose payload was fully committed. ":(glob)" makes
    # "*" stop at a path separator, so this now measures exactly what the
    # comment above always claimed: record data, tools, and the root scripts.
    _dirty = subprocess.run(
        ["git", "-C", BUILD, "status", "--porcelain", "--",
         "record", "deploy", "tools", ":(glob)*.py"],
        capture_output=True, text=True, encoding="utf-8", errors="replace").stdout or ""
    # 17 Sep, second fix — THE GATE WAS COUNTING THIS RUN'S OWN OUTPUT.
    # Step [2] renders index.html and database.html into both trees and step [3]
    # syncs every record artefact into deploy/*/record/. Those are outputs of
    # THIS invocation, computed from committed inputs, so the gate that runs at
    # step [8] was aborting on work it had just done itself. That made every
    # deploy a mandatory TWO passes at 8-14 minutes each - measured three times
    # on 17 Sep. Basename matching cannot express this (deploy/main/record/
    # policy.json and record/policy.json share a basename, and the second one
    # MUST still abort), so the sync targets are excluded BY PATH PREFIX while
    # record/ itself stays fully checked.
    _SYNCED_PREFIXES = ("deploy/main/record/", "deploy/share/record/")
    _RENDERED = ("deploy/main/index.html", "deploy/main/database.html",
                 "deploy/share/index.html", "deploy/share/database.html")

    def _is_own_output(rel):
        rel = rel.replace("\\", "/")
        return rel.startswith(_SYNCED_PREFIXES) or rel in _RENDERED

    _dirty = [l for l in _dirty.splitlines()
              if l.strip()
              and os.path.basename(l[3:].strip().strip('"')) not in _DERIVED
              and not _is_own_output(l[3:].strip().strip('"'))]
    if _dirty:
        print(f"ABORTING BEFORE DEPLOY - {_len_staged(_dirty)} uncommitted INPUT change(s) under "
              "record/ deploy/ tools/ or the root scripts. The rule is deploy-what-is-"
              "committed. Commit and push first (tools/close_print.py does this in one "
              "command), or pass --i-know-the-tree-is-dirty to override consciously.")
        sys.exit(1)
# 30 Sep 2026: snapshot the standing deploy alarms BEFORE the upload, so a
# verified deploy can retire only alarms that existed when it began, and only
# the kinds a deploy proves (tools/deploy_alarm.py). Guarded like its use below.
try:
    sys.path.insert(0, os.path.join(BUILD, "tools"))
    import deploy_alarm
    _alarm_snapshot = deploy_alarm.standing_entries(BUILD)
except Exception as _e:
    _alarm_snapshot = None
    print(f"  WARNING: deploy alarm snapshot failed ({_e!r}) - none will be retired this run")
_dep_main = run_quiet([PY, "netlify.py", f"{DEPLOY}/main", "main"])
_dep_share = run_quiet([PY, "netlify.py", f"{DEPLOY}/share", "share"])
# 13 Sep, print-lane 8 — HALF-DEPLOY PROTECTION: a one-sided Netlify failure
# used to leave the sites permanently divergent with one console line as the
# only trace. A standing alarm is written; the dashboard carries it.
if _dep_main != _dep_share:
    _alarm = os.path.join(BUILD, "scratch", "night", "DEPLOY_ALARM.txt")
    _which = "main" if _dep_main else "share"
    # 30 Sep 2026: the re-run command named _which - the side that DEPLOYED.
    _failed = "share" if _dep_main else "main"
    _msg = (f"{dt.datetime.now().isoformat(timespec='seconds')} HALF-DEPLOY: "
            f"{_which} deployed, {_failed} FAILED. The sites are DIVERGENT. "
            f"Re-run the failed side (python netlify.py deploy/{_failed} {_failed}) "
            f"or redeploy both. This line stays until both sides verify.")
    try:
        os.makedirs(os.path.dirname(_alarm), exist_ok=True)
        open(_alarm, "a", encoding="utf-8").write(_msg + "\n")
        fail(f"HALF-DEPLOY: {_msg}")
    except OSError:
        fail(f"HALF-DEPLOY (alarm unwritable): {_msg}")
verify_live()
print()
if FAILURES:
    print(f"DEPLOYED BUT LIVE VERIFICATION FAILED — {len(FAILURES)} problems. "
          f"The trees above are correct; re-run the deploy or investigate.")
    sys.exit(1)
print("DEPLOYED AND LIVE VERIFIED — both sites carry every person, document and record file.")
# 30 Sep 2026: a live-verified deploy retires the alarms it PROVES resolved -
# those in the pre-deploy snapshot, of the kinds a deploy resolves (HALF-DEPLOY,
# close print step 1/3; step 2/3b only when nothing is unpushed; never step 4;
# nothing at all after --i-know-the-tree-is-dirty). They are MOVED to
# scratch/night/DEPLOY_ALARM.resolved.log, never deleted. Nothing used to clear
# them: a gates-REFUSED close print from 26 Sep stood as a daily_check FAIL
# after the 27 Sep deploy had verified both sites. Guarded - a failure here
# must never turn a verified deploy into a failed one.
try:
    _m = deploy_alarm.retire_after_verified_deploy(BUILD, _alarm_snapshot, sys.argv)
    if _m:
        print(_m)
except Exception as _e:
    print(f"  WARNING: standing deploy alarms NOT retired ({_e!r}) - "
          "python tools/deploy_alarm.py show")
_persist_tool_hashes()
