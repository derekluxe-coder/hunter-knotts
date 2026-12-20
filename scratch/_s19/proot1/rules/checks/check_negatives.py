#!/usr/bin/env python3
"""check_negatives.py — a "not there" is COMPUTED from controlled strong reads, never written (check R).

Derek, 5 Sep 2026, on a cheap model's wrong "nothing in this band" closing a lead forever:
"We 100% have to avoid this." The record already held the failure: N020's coverage object
honestly marks every frame not_read, while its result text says "NO HEINLEIN CELL EXISTS".
Prose overclaimed what the ledger supported, and a Sonnet scan that FAILED its controls was
the only thing that had looked at the unflagged cells.

For every negative after record/policy.json cutoffs.negative_id_after this check demands:

  1. coverage.kind is "images" or "queries" and coverage.units is not empty;
  2. every unit has status read / scanned / not_read / not_applicable.
     images: a unit is READ only if its read_by lists engine runs (scratch/vision_test/engine/
     runs.json) with status OK (controls passed) by readers in policy.negatives.strong_readers,
     whose target_spec names the unit's image (or IIIF base) and whose regions together cover at
     least policy.negatives.min_area_fraction of the unit's declared roi [x,y,w,h]. A Sonnet or
     OCR pass makes a unit SCANNED at most - it can point, never rule out;
  3. the verdict is computed: STRONG (every unit read by >= min_strong_readers_per_unit
     distinct strong readers), WEAK (some units only scanned), PARTIAL (some not read),
     NONE (nothing read). result MUST begin with the computed header
     (tools/negative.py stamp writes it), so the prose cannot say more than the ledger;
  4. categorical phrases (policy.negatives.categorical_phrases) are refused unless STRONG;
  5. reopen_when is a non-empty list of concrete conditions - a negative is a bounded
     statement about what was read, never a closed door;
  6. closes_slot (an ahn) is allowed only when STRONG with >= min_strong_readers_closing
     distinct strong readers on every unit.

Negatives at or before the cutoff are grandfathered: their strength is computed and reported;
a categorical result without STRONG support is returned as a legacy overclaim (warning + debt).

    python check_negatives.py <negatives.json> <runs.json> <policy.json> [<events.json>]
  (with events.json: an absence claim inside an event after the cutoff must cite an N0xx)
exit 1 and the offending ids on a violation; exit 0 when clean.
"""
import json, os, re, sys

STATUSES = ("read", "scanned", "not_read", "not_applicable")
HEADER_RE = re.compile(r"^\[(STRONG|WEAK|PARTIAL|NONE|UNSTRUCTURED)[^\]]*\]\s*")


def _neg_no(nid):
    m = re.fullmatch(r"N(\d+)", str(nid or ""))
    return int(m.group(1)) if m else None


def _union_area(rects):
    """Area of the union of axis-aligned rectangles [x,y,w,h] (coordinate compression)."""
    rects = [r for r in rects if r and len(r) == 4 and r[2] > 0 and r[3] > 0]
    if not rects:
        return 0
    xs = sorted({r[0] for r in rects} | {r[0] + r[2] for r in rects})
    ys = sorted({r[1] for r in rects} | {r[1] + r[3] for r in rects})
    area = 0
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            cx, cy = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            if any(r[0] <= cx <= r[0] + r[2] and r[1] <= cy <= r[1] + r[3] for r in rects):
                area += (xs[i + 1] - xs[i]) * (ys[j + 1] - ys[j])
    return area


def _clip(r, roi):
    x1, y1 = max(r[0], roi[0]), max(r[1], roi[1])
    x2, y2 = min(r[0] + r[2], roi[0] + roi[2]), min(r[1] + r[3], roi[1] + roi[3])
    return [x1, y1, x2 - x1, y2 - y1] if x2 > x1 and y2 > y1 else None


def unit_reads(unit, runs_by_id, pol):
    """-> (strong_reader_names, problems, fraction_covered) for one image unit."""
    strong = set(pol.get("strong_readers") or [])
    problems, readers, rects = [], set(), []
    ref_img, ref_base = unit.get("image") or unit.get("evidence_file"), unit.get("base")
    roi = unit.get("roi")
    for rid in unit.get("read_by") or []:
        r = runs_by_id.get(rid)
        if not r:
            problems.append(f"run {rid} is not on the engine ledger"); continue
        if r.get("status") != "OK" or not r.get("controls_ok"):
            problems.append(f"run {rid} did not pass its controls (status {r.get('status')}) - no read"); continue
        if r.get("reader") not in strong:
            problems.append(f"run {rid} is by {r.get('reader')}, not a strong reader - scanned at best, never read"); continue
        spec = r.get("target_spec") or {}
        if not spec.get("region"):
            problems.append(f"run {rid} carries no target_spec/region - it cannot prove what it covered"); continue
        same = (ref_img and spec.get("image") and os.path.basename(str(spec["image"])) == os.path.basename(str(ref_img))) \
            or (ref_base and spec.get("base") == ref_base)
        if not same:
            problems.append(f"run {rid} read {spec.get('image') or spec.get('base')}, not this unit's {ref_img or ref_base}"); continue
        readers.add(r["reader"])
        rects.append(spec["region"])
    frac = None
    if roi and len(roi) == 4 and roi[2] > 0 and roi[3] > 0:
        clipped = [c for c in (_clip(r, roi) for r in rects) if c]
        frac = _union_area(clipped) / float(roi[2] * roi[3])
    elif unit.get("status") == "read":
        problems.append("unit declares no roi [x,y,w,h]; coverage of the unit cannot be computed")
    return readers, problems, frac


def strength(neg, runs_by_id, pol):
    cov = neg.get("coverage") or {}
    units = cov.get("units") or {}
    kind = cov.get("kind") or ("images" if any(isinstance(u, dict) and (u.get("read_by") or u.get("roi")) for u in units.values()) else None)
    min_per = int(pol.get("min_strong_readers_per_unit", 1))
    min_frac = float(pol.get("min_area_fraction", 0.98))
    counts = {"read": 0, "scanned": 0, "not_read": 0, "not_applicable": 0, "total": 0}
    problems, per_unit_readers = [], {}
    for u, rec in units.items():
        if not isinstance(rec, dict):
            problems.append(f"unit {u} is not a record"); continue
        st = rec.get("status")
        if st not in STATUSES:
            problems.append(f"unit {u} has status {st!r}; must be one of {STATUSES}"); continue
        if st == "not_applicable":
            counts["not_applicable"] += 1; continue
        counts["total"] += 1
        if st == "read" and kind is None:
            # legacy negatives (before check R): a unit "read" means the drafting session looked at
            # it through look.py - uncontrolled, no strong reader on the ledger. That is a scan.
            st = "scanned"
        if st == "read" and kind == "images":
            readers, probs, frac = unit_reads(rec, runs_by_id, pol)
            problems += [f"unit {u}: {p}" for p in probs]
            if frac is not None and frac < min_frac:
                problems.append(f"unit {u}: strong reads cover {frac:.0%} of its roi, below {min_frac:.0%} - not read")
                st = "scanned" if readers else "not_read"
            elif len(readers) < min_per:
                problems.append(f"unit {u}: {len(readers)} strong reader(s), {min_per} required - not read")
                st = "scanned" if readers else "not_read"
            per_unit_readers[u] = readers
        counts[st] += 1
    if not units:
        label = "UNSTRUCTURED"   # legacy negatives written before the coverage law: no unit ledger at all
    elif counts["total"] == 0:
        label = "NONE"
    elif counts["read"] == counts["total"]:
        label = "STRONG"
    elif counts["read"] == 0 and counts["scanned"] == 0:
        label = "NONE"
    elif counts["not_read"] > 0:
        label = "PARTIAL"
    else:
        label = "WEAK"
    how = "queries run and every hit read" if kind == "queries" else "read by a strong reader"
    parts = [f"{counts['read']}/{counts['total']} units {how}"]
    if counts["scanned"]:
        parts.append(f"{counts['scanned']} scanned only" + (" (legacy uncontrolled looks count as scans)" if kind is None else ""))
    if counts["not_read"]:
        parts.append(f"{counts['not_read']} not read")
    header = f"[{label}: " + "; ".join(parts) + "]" if units else "[UNSTRUCTURED: no unit ledger - a lead, not a closure]"
    return {"label": label, "header": header, "counts": counts, "kind": kind, "problems": problems,
            "per_unit_readers": per_unit_readers}


def evaluate(negatives, runs, policy):
    pol = (policy or {}).get("negatives") or {}
    cut = _neg_no((policy or {}).get("cutoffs", {}).get("negative_id_after")) or 0
    runs_by_id = {r.get("run_id"): r for r in runs or []}
    cat = re.compile("|".join(f"(?:{p})" for p in (pol.get("categorical_phrases") or [])), re.I) if pol.get("categorical_phrases") else None
    errors, warnings, report = [], [], {}
    for n in negatives or []:
        nid = n.get("negative_id")
        no = _neg_no(nid)
        st = strength(n, runs_by_id, pol)
        report[nid] = st
        result = str(n.get("result") or "")
        gated = no is not None and no > cut
        if not gated:
            if cat and cat.search(HEADER_RE.sub("", result)) and st["label"] != "STRONG":
                warnings.append(f"{nid}: LEGACY OVERCLAIM - result asserts a categorical negative but the ledger supports only {st['label']} ({st['header']}); reopen it as a route")
            continue
        cov = n.get("coverage") or {}
        if st["kind"] not in ("images", "queries"):
            errors.append(f"{nid}: coverage.kind must be 'images' or 'queries'")
        if not (cov.get("units") or {}):
            errors.append(f"{nid}: coverage.units is empty - a negative with nothing enumerated is prose")
        for p in st["problems"]:
            errors.append(f"{nid}: {p}")
        if not result.startswith(st["header"]):
            errors.append(f"{nid}: result does not begin with the computed verdict {st['header']} - run tools/negative.py stamp --id {nid}")
        if cat and st["label"] != "STRONG" and cat.search(HEADER_RE.sub("", result)):
            m = cat.search(HEADER_RE.sub("", result))
            errors.append(f"{nid}: says '{m.group(0)}' but the ledger supports only {st['label']}; a negative may not claim more than its strong reads")
        rw = n.get("reopen_when")
        if not (isinstance(rw, list) and rw and all(isinstance(x, str) and x.strip() for x in rw)):
            errors.append(f"{nid}: reopen_when must list the concrete conditions that reopen this search (a negative is never a closed door)")
        if n.get("closes_slot") is not None:
            need = int(pol.get("min_strong_readers_closing", 2))
            weak_units = [u for u, rs in st["per_unit_readers"].items() if len(rs) < need]
            if st["label"] != "STRONG" or weak_units:
                errors.append(f"{nid}: closes_slot {n.get('closes_slot')} needs STRONG coverage with >= {need} strong readers on every unit; short on {weak_units[:6] if weak_units else 'coverage'}")
    return errors, warnings, report


ABSENCE = re.compile(r"\b(no other \w+|no record of|does not appear|not found|absent from|no entry for|no mention of|"
                     r"nowhere in|no \w+ (?:household|entry|record|row) (?:in|for|on)|only \w+ (?:household|entry) in)\b", re.I)
NEG_REF = re.compile(r"\bN\d{3,}\b")


def evaluate_event_claims(events, negatives, policy):
    """The side door: an absence claim written into an EVENT ("no other Hunter household in the
    county") is a negative search in disguise. After the cutoff, any such phrase in an event's
    basis/note/text must cite a negative id (N0xx) that carries the coverage ledger, and that
    negative must exist. Otherwise the claim is refused - it belongs in negatives.json, where
    check R can weigh it."""
    cut = _neg_no((policy or {}).get("cutoffs", {}).get("negative_id_after")) or 0
    ecut = str((policy or {}).get("cutoffs", {}).get("event_id_after") or "E0000")
    known = {n.get("negative_id") for n in negatives or []}
    errors = []
    for e in events or []:
        eid = str(e.get("event_id") or "")
        if not re.fullmatch(r"E\d{4,}", eid) or eid <= ecut:
            continue
        for field in ("basis", "note", "text", "quote_note", "single_source_reason"):
            txt = str(e.get(field) or "")
            m = ABSENCE.search(txt)
            if not m:
                continue
            refs = NEG_REF.findall(txt)
            if not refs:
                errors.append(f"{eid}.{field}: says '{m.group(0)}' - an absence claim - without citing a negative (N0xx) that carries the coverage ledger; record the search in negatives.json first")
            else:
                for r in refs:
                    if r not in known:
                        errors.append(f"{eid}.{field}: cites {r}, which is not in negatives.json")
    return errors


def main(argv):
    if len(argv) not in (4, 5):
        print(__doc__); return 2
    negatives = json.load(open(argv[1], encoding="utf-8"))
    runs = json.load(open(argv[2], encoding="utf-8")) if os.path.exists(argv[2]) else []
    policy = json.load(open(argv[3], encoding="utf-8"))
    errors, warnings, report = evaluate(negatives, runs, policy)
    if len(argv) == 5:
        events = json.load(open(argv[4], encoding="utf-8"))
        errors += evaluate_event_claims(events, negatives, policy)
    for w in warnings:
        print("[R-legacy] " + w)
    for e in errors:
        print("[R] " + e)
    labels = {}
    for nid, st in report.items():
        labels[st["label"]] = labels.get(st["label"], 0) + 1
    print(f"NEGATIVES: {len(report)} checked; strength " + ", ".join(f"{k} {v}" for k, v in sorted(labels.items())))
    if errors:
        print(f"NEGATIVES: {len(errors)} violation(s) - a negative may not claim more than its strong controlled reads; nothing publishes")
        return 1
    print("NEGATIVES: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
