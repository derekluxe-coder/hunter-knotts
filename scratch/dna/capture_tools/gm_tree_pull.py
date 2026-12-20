"""gm_tree_pull — pull a GEDmatch-hosted GEDCOM through the tree search.

ROUTE (excavated 20 Sep 2026 from the page's own source, then MEASURED live):
  POST https://app.gedmatch.com/GEDCOM/gen_search2.php   (multipart/form-data)
  fields: primary_ged_search_id=<ged>, primary_name_last=<term>, searchsubmit=Search,
          every other field present and blank.
  Evidence for the route: scratch/dna/pagesrc/gen_search1.html:554 + the INDEX.json
  form dump. Evidence for the RULES below: scratch/dna/tree_probe_results.json,
  measured 20 Sep — an earlier "automatic trailing wildcard, 26 single letters
  enumerate the tree" assumption was WRONG and is recorded here so nobody retries it.

MEASURED RULES (not assumed):
  * A last name is REQUIRED. Blank / '%' / '*' all return
    "ERROR: You must specify a last name for the primary individual."
    So there is NO blank-enumeration route.
  * Matching is by PREFIX, and needs 2+ characters to behave as a prefix:
      'Jo' -> 168 rows, 'Jon' -> 42, 'Jones' -> 42, but 'J' -> 3.
    So the alphabet sweep must use TWO-letter prefixes (aa..zz), not single letters.
  * '*' and '%' are not wildcards; they are rejected as a missing last name.
  * Individual ids are NOT always 'I<n>' — tree 8014119 uses 'P<n>'. The reference
    regex must accept any short alpha prefix, or that tree silently reads as empty.
  * Omitting primary_ged_search_id searches EVERY GEDCOM on the site and does not
    return within 180s. Always pass the ged id.

Per-individual detail (Union with / Children), if needed afterwards:
  POST https://app.gedmatch.com/GEDCOM/individual_detail.php  with id_family + id_ged
  Evidence: scratch/dna/pagesrc/gen_search1.inline.js:53-69.

Requests go through the LIVE PAGE so session cookies ride along. One request in
flight, human-paced, checkpointed after every term: a dropped session or a stalled
request never costs more than the term in flight.

Run:
  tools/venv/Scripts/python.exe scratch/dna/capture_tools/gm_tree_pull.py surnames
  tools/venv/Scripts/python.exe scratch/dna/capture_tools/gm_tree_pull.py enumerate
  tools/venv/Scripts/python.exe scratch/dna/capture_tools/gm_tree_pull.py build
"""
import json
import os
import re
import sys
import time

TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))), "tools")
sys.path.insert(0, TOOLS)
import browser_worker as bw  # noqa: E402

REPO = os.path.dirname(TOOLS)
OUTDIR = os.path.join(REPO, "dna", "gedmatch")
CKPT = os.path.join(REPO, "scratch", "dna", "tree_ckpt")
os.makedirs(CKPT, exist_ok=True)

GEDS = ["6214816", "8014119"]   # Currie/RIC (R-M167, 39.2 cM), Eloie/LE (R-M167, 20.8 cM)

# PACING — do not lower these. On 20 Sep 2026 a 3.5 s pace over ~130 POSTs in ~15 minutes
# tripped GEDmatch's bot detection and got the whole account 403'd site-wide, mid paid month
# (scratch/INFRASTRUCTURE_DEBTS.md, DEBT-09). A person submits this form once every minute or
# two. The ceiling is a constant here, not a habit in a session, so it survives the next run.
PACE = 25.0          # seconds between requests
MAX_REQUESTS = 120   # hard ceiling per invocation; run again tomorrow rather than raising it

# Accept I123, P3, INDI7 ... — NOT only 'I'. Tree 8014119 uses P-prefixed ids.
REF_RE = re.compile(r"(\d{5,9})\s*:\s*([A-Za-z]{1,4}\d+)")

BLANKS = ['primary_sex', 'primary_name_suffix', 'primary_name_first',
          'primary_birth_date', 'primary_birth_place', 'primary_death_date',
          'primary_death_place',
          'father_name_first', 'father_name_suffix', 'father_name_last',
          'father_birth_date', 'father_birth_place', 'father_death_date',
          'father_death_place',
          'mother_name_first', 'mother_name_suffix', 'mother_name_last',
          'mother_birth_date', 'mother_birth_place', 'mother_death_date',
          'mother_death_place']

JS = r"""
(async () => {
  const GED = %s, TERM = %s, BLANKS = %s;
  try {
    const fd = new FormData();
    BLANKS.forEach(f => fd.append(f, ''));
    fd.append('primary_ged_search_id', GED);
    fd.append('primary_name_last', TERM);
    fd.append('searchsubmit', 'Search');
    const ctl = new AbortController();
    const kill = setTimeout(() => ctl.abort(), 90000);
    const r = await fetch('https://app.gedmatch.com/GEDCOM/gen_search2.php',
                { method: 'POST', credentials: 'include', body: fd, signal: ctl.signal });
    clearTimeout(kill);
    const html = await r.text();
    const doc = new DOMParser().parseFromString(html, 'text/html');
    const trs = doc.querySelectorAll('tr');
    const txt = trs.length
      ? [...trs].map(tr => [...tr.querySelectorAll('th,td')]
          .map(c => (c.textContent||'').trim()).join('\t')).join('\n')
      : (doc.body ? doc.body.textContent : '');
    return JSON.stringify({ ok: r.ok, status: r.status, html_bytes: html.length,
      login: /auth\.gedmatch\.com|Log in to continue/i.test(html),
      nolast: /must specify a last name/i.test(txt),
      nomatch: /No matches/i.test(txt), text: txt });
  } catch (e) {
    return JSON.stringify({ ok:false, status:-1, text:'', err:String(e) });
  }
})()
"""


def _reset_tab():
    try:
        bw.navigate("about:blank", wait=1.5)
        bw.navigate("https://app.gedmatch.com/GEDCOM/gen_search1.php", wait=5.0)
        return True
    except Exception as e:
        print("   reset failed:", type(e).__name__, e)
        return False


def pull_term(ged, term, tries=2):
    js = JS % (json.dumps(ged), json.dumps(term), json.dumps(BLANKS))
    for attempt in range(tries):
        try:
            raw = bw.evaluate_await(js, timeout=150)
            if raw:
                return json.loads(raw)
            return {"ok": False, "status": -2, "text": "", "err": "empty result"}
        except Exception as e:
            print(f"   [{ged}] '{term}' attempt {attempt+1} failed: {type(e).__name__} — resetting tab")
            _reset_tab()
            time.sleep(3.0)
    return {"ok": False, "status": -3, "text": "", "err": "timed out twice"}


def parse_rows(text):
    return [ln.rstrip() for ln in text.split("\n") if REF_RE.search(ln)]


def split_row(line):
    """Structure one result row. Never invent a field: absent stays None."""
    m = REF_RE.search(line)
    ref_ged, ref_id = (m.group(1), m.group(2)) if m else (None, None)
    tail = line[m.end():].strip(" \t,") if m else line
    father = mother = None
    fm = re.search(r"FATHER:\s*(.*?)(?:,\s*MOTHER:|$)", tail)
    mm = re.search(r"MOTHER:\s*(.*)$", tail)
    if fm:
        father = (fm.group(1).strip(" ,\t") or None)
    if mm:
        mother = (mm.group(1).strip(" ,\t") or None)
    head = re.split(r",?\s*FATHER:", tail)[0].strip(" ,\t")
    name = (re.split(r",\s*b\.|,\s*d\.", head)[0].strip(" ,\t") or None)
    birth = death = None
    bm = re.search(r"\bb\.\s*(.*?)(?:,\s*d\.|$)", head)
    dm = re.search(r"\bd\.\s*(.*)$", head)
    if bm:
        birth = (bm.group(1).strip(" ,\t") or None)
    if dm:
        death = (dm.group(1).strip(" ,\t") or None)
    hidden = (name or "").upper().startswith("HIDDEN") or not name
    for k in ("father", "mother"):
        pass
    return {"ref_ged": ref_ged, "ref_id": ref_id, "name": name, "birth": birth,
            "death": death, "father": father, "mother": mother,
            "living_hidden": hidden, "raw": line}


def _ck(ged):
    return os.path.join(CKPT, f"ged_{ged}.json")


def load_state(ged):
    p = _ck(ged)
    if os.path.exists(p):
        try:
            return json.load(open(p, encoding="utf-8"))
        except Exception:
            pass
    return {"ged": ged, "terms": {}, "rows": []}


def save_state(st):
    json.dump(st, open(_ck(st["ged"]), "w", encoding="utf-8"))


def answered(v):
    """A term counts as ANSWERED only if the site really replied 200.

    THE THIRD TIME OF ASKING (20 Sep 2026). sweep() was fixed to stop on
    401/403/429/503 and bank nothing, but two paths downstream still turned a
    refusal into an absence:

      (a) RESUME SKIPPED IT FOREVER. `todo` was "terms not in st['terms']", so a
          term already banked with status 403 was treated as done and never
          re-tried. That is why the first 107 poisoned records had to be deleted
          BY HAND; nothing in the tool could recover them.
      (b) build() PUBLISHED IT AS COVERAGE. `terms_searched` dumped every key in
          st['terms'] with no status filter, so 14 terms that were refused
          (9x403, 5x429) were published as searched, and their absence from the
          results read as "not in the tree". A reader cannot tell "they said no"
          from "they never answered" once that file is written.

    A transport error (negative status) is likewise not an absence.
    """
    return isinstance(v, dict) and v.get("status") == 200


def sweep(ged, terms, label):
    st = load_state(ged)
    # NOT "t not in st['terms']": a term banked with a refusal status is NOT done.
    # Re-trying it is the whole point — see answered() case (a).
    todo = [t for t in terms if not answered(st["terms"].get(t))]
    retries = [t for t in todo if t in st["terms"]]
    if retries:
        print(f"  [{ged}] {len(retries)} previously REFUSED term(s) will be re-tried: "
              f"{', '.join(sorted(retries)[:8])}{' ...' if len(retries) > 8 else ''}")
    print(f"  [{ged}] {label}: {len(todo)} to do ({len(terms)-len(todo)} already done)")
    if len(todo) > MAX_REQUESTS:
        print(f"  [{ged}] CEILING: only the first {MAX_REQUESTS} will run this invocation. "
              f"{len(todo)-MAX_REQUESTS} terms deferred — re-run later; the checkpoint resumes.")
        todo = todo[:MAX_REQUESTS]
    for i, term in enumerate(todo, 1):
        r = pull_term(ged, term)
        if r.get("login"):
            print(f"  [{ged}] '{term}': SESSION DROPPED — stopping, checkpoint kept.")
            save_state(st)
            return False
        # A BLOCK IS NOT A ZERO. On 20 Sep the alphabet sweep recorded 107 consecutive
        # HTTP 403s as "0 rows" and looked like a tree with no people in it. Any
        # throttle/deny response must stop the run loudly, never be banked as absence.
        if r.get("status") in (401, 403, 429, 503):
            print(f"  [{ged}] '{term}': HTTP {r.get('status')} — THROTTLED/DENIED. "
                  f"Stopping; nothing banked for this term. Back off before resuming.")
            save_state(st)
            return False
        rows = parse_rows(r.get("text", "")) if r.get("ok") else []
        st["terms"][term] = {"status": r.get("status"), "rows": len(rows),
                             "nomatch": r.get("nomatch"), "err": r.get("err")}
        st["rows"].extend(rows)
        save_state(st)
        if rows or r.get("status", 0) < 0:
            print(f"  [{ged}] {i:4d}/{len(todo)} '{term}': status={r.get('status')} "
                  f"rows={len(rows)}  (total {len(st['rows'])})")
        time.sleep(PACE)
    return True


def dedupe(st):
    seen, people = set(), []
    for line in st["rows"]:
        rec = split_row(line)
        key = (rec["ref_ged"], rec["ref_id"])
        if key in seen:
            continue
        seen.add(key)
        people.append(rec)
    people.sort(key=lambda r: (r["ref_id"] or "")[:1] + str(
        int(re.sub(r"\D", "", r["ref_id"] or "0") or 0)).zfill(7))
    return people


def build(ged):
    st = load_state(ged)
    people = dedupe(st)
    named = [p for p in people if not p["living_hidden"]]
    out = {
        "ged": ged,
        "captured": "2026-09-20",
        "method": ("POST /GEDCOM/gen_search2.php through the live authenticated session. "
                   "A last name is required and matching is by 2+ character PREFIX "
                   "(measured, see scratch/dna/tree_probe_results.json). Coverage is the "
                   "union of the search terms listed in terms_searched — this is a SEARCH "
                   "SWEEP, not a GEDCOM export, and completeness is bounded by those terms. "
                   "terms_searched lists ONLY terms the site actually answered (HTTP 200). "
                   "Any term in terms_unanswered was REFUSED or errored and was never "
                   "answered at all: its absence from the results is NOT evidence of "
                   "absence from the tree, and it must not be read as one."),
        "terms_searched": sorted(t for t, v in st["terms"].items() if answered(v)),
        "terms_unanswered": {t: (v or {}).get("status")
                             for t, v in sorted(st["terms"].items()) if not answered(v)},
        "terms_with_hits": sorted([t for t, v in st["terms"].items()
                                   if answered(v) and v.get("rows")]),
        "individuals_total": len(people),
        "individuals_named": len(named),
        "individuals_living_hidden": len(people) - len(named),
        "people": people,
    }
    path = os.path.join(OUTDIR, f"TREE_{ged}_20260920.json")
    # A REBUILD MUST NOT SILENTLY EAT HAND-WRITTEN ANNOTATION. On 20 Sep a rebuild of
    # TREE_6214816 deleted a hand-added VOID_NEGATIVE_WARNING block — the note recording
    # that 'Knotts' could never have matched 'Knott', i.e. the very kind of warning this
    # tool exists to stop losing. Any top-level key this function does not itself generate
    # is carried forward and named on stdout.
    if os.path.exists(path):
        try:
            prior = json.load(open(path, encoding="utf-8"))
        except (OSError, ValueError):
            prior = {}
        carried = [k for k in prior if k not in out]
        for k in carried:
            out[k] = prior[k]
        if carried:
            print(f"  [{ged}] carried forward {len(carried)} hand-added key(s): "
                  f"{', '.join(sorted(carried))}")
    json.dump(out, open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    unanswered = out["terms_unanswered"]
    print(f"  [{ged}] -> {path}  total={len(people)} named={len(named)} "
          f"hidden={len(people)-len(named)} answered={len(out['terms_searched'])} "
          f"unanswered={len(unanswered)}")
    if unanswered:
        # Loud, every build. A silent coverage hole is how this defect shipped twice.
        print(f"  [{ged}] *** COVERAGE HOLE: {len(unanswered)} term(s) never answered — "
              f"their absence is NOT evidence of absence. Re-run to re-try them. ***")
        for t, s in sorted(unanswered.items()):
            print(f"        {t:<16} HTTP {s}")
    return out


def chart_terms():
    raw = json.load(open(os.path.join(REPO, "scratch", "dna", "chart_surnames.json"),
                        encoding="utf-8"))
    out = []
    for s in raw:
        # Order matters. An earlier version stripped punctuation BEFORE removing "(s)",
        # which turned the chart surname "Knott(s)" into "Knott(s" — the alphabetic filter
        # then dropped it silently, and the 20 Sep sweep never searched Knott at all. Knott
        # is the live open question in GEDCOM 6214816 (a Robert Knott b.~1850 Ontario sits
        # in it). Remove the optional-plural marker FIRST, and emit BOTH forms: prefix
        # matching means "Knotts" does not find "Knott".
        s = s.strip()
        forms = [s.replace("(s)", ""), s.replace("(s)", "s")] if "(s)" in s else [s]
        for f in forms:
            f = f.strip().strip("[]()?.")
            if len(f) < 3 or not re.fullmatch(r"[A-Za-zÄÖÜäöüßé' -]+", f):
                continue
            if f.lower() in {"jr", "sr", "elder", "father", "shepherd", "humprechtshausen"}:
                continue
            out.append(f)
    return sorted(set(out))


def alphabet_terms():
    L = "abcdefghijklmnopqrstuvwxyz"
    return [a + b for a in L for b in L]


def main():
    mode = (sys.argv[1] if len(sys.argv) > 1 else "surnames").lower()
    if mode == "build":
        for g in GEDS:
            build(g)
        return
    bw.connect_to("gedmatch") or bw.connect_to("")
    if "app.gedmatch.com" not in (bw.evaluate("location.href") or ""):
        bw.navigate("https://app.gedmatch.com/GEDCOM/gen_search1.php", wait=5.0)
    print("driving from:", bw.evaluate("location.href"))
    terms = chart_terms() if mode == "surnames" else alphabet_terms()
    print(f"mode={mode}  terms={len(terms)}")
    for g in GEDS:
        print(f"\n=== GEDCOM {g} ({mode}) ===")
        if not sweep(g, terms, mode):
            print("  stopped: session dropped. Re-run gm_login.py then this command.")
            break
        build(g)


if __name__ == "__main__":
    main()
