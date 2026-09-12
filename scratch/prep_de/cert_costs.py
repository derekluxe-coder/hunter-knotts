#!/usr/bin/env python3
"""cert_costs.py — STAGING breadth pass over pile (c) (193 items).

For every pile-(c) item in triage_draft.json, emit ONE line naming:
  which frame | what is already on disk (read + frame) | which readers |
  estimated credits to certify.

COST MODEL (constants measured in HANDOFF 4a/6p/7):
  - fresh HTR pass        ~2 credits per frame (~150 cr / 75 reads, 11 Sep)
  - Matricula frame fetch  free (fetch-only)
  - control cut + crops    free (tools/make_control.py, cut_row_crops.py)
  - blind pair             free (one cowork-opus + one cowork-fable subagent
                           pair per target; policy blind_reader_handwriting)
  So an item whose machine read is ALREADY local certifies for 0 credits;
  only a frame with NO local read costs a fresh pass (~2 cr).

TWINS: the same read is ledgered under several names ('X', 'X.jpg',
'X_titan', 'X_deathindex*', 'X_kurrent27457', 'X_household'). All twins of a
frame certify JOINTLY - one control + one blind pair covers every twin entry;
each twin line says so and adds no cost. A variant whose base has no own item
is itself the primary.

Frames on disk: exact <frame>.jpg, else the full-frame name with any L/R
half suffix stripped (halves are cut from the full frame), in
scratch/matricula/ then scratch/calibration/.

Output: scratch/prep_de/cert_costs_lines.txt (193 lines, ledger order).
"""
import json
import os
import re
import sys

os.environ["PYTHONUTF8"] = "1"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DRAFT = os.path.join(ROOT, "scratch", "prep_de", "triage_draft.json")
TKR = os.path.join(ROOT, "scratch", "tk_results")
MAT = os.path.join(ROOT, "scratch", "matricula")
CAL = os.path.join(ROOT, "scratch", "calibration")
OUT = os.path.join(ROOT, "scratch", "prep_de", "cert_costs_lines.txt")

SUFFIXES = (".jpg", "_titan", "_deathindex7783", "_deathindex",
            "_kurrent27457", "_household", "_baptism_index", "_b1783",
            "_index")
FRAME_RE = re.compile(r"^03\d{3}_\d{2}_\d{4}[LR]?$")


def base_key(key):
    k = key
    if k.startswith("matricula:"):
        k = k[len("matricula:"):]
    changed = True
    while changed:
        changed = False
        for suf in SUFFIXES:
            if k.endswith(suf) and len(k) > len(suf):
                k = k[: -len(suf)]
                changed = True
    return k


def best_read(stem):
    """Best local transcript for a stem: (file, lines, chars) or None."""
    cands = []
    for suf in ("", ".jpg", "_titan", "_deathindex", "_deathindex7783",
                "_kurrent27457", "_household"):
        for ext, isxml in ((".txt", False), (".page.xml", True)):
            p = os.path.join(TKR, stem + suf + ext)
            if not os.path.exists(p):
                continue
            try:
                txt = open(p, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            lines = txt.count("<TextLine") if isxml else \
                sum(1 for l in txt.splitlines() if l.strip())
            cands.append((os.path.basename(p), lines, len(txt)))
    if not cands:
        return None
    cands.sort(key=lambda c: (c[1], c[2]), reverse=True)
    return cands[0]


def frame_on_disk(frame):
    """(status, note): exact file, full-frame fallback, or missing."""
    halves = [frame]
    m = re.match(r"^(.*\d{4})([LR])$", frame)
    if m:
        halves.append(m.group(1))
    for d, tag in ((MAT, ""), (CAL, " (calibration/)")):
        for h in halves:
            if os.path.exists(os.path.join(d, h + ".jpg")):
                if h != frame:
                    return True, f"full frame {h}.jpg on disk{tag} - cut halves from it"
                return True, f"frame disk{tag}"
    return False, "frame FETCH (free, Matricula)"


def crop_file(garble_key):
    """First manifest crop file whose base_id matches, or None."""
    for l in open(os.path.join(ROOT, "scratch", "mcp_crops", "manifest.jsonl"),
                  encoding="utf-8"):
        if not l.strip():
            continue
        e = json.loads(l)
        if e.get("base_id") == garble_key and os.path.exists(
                os.path.join(ROOT, "scratch", "mcp_crops", e["file"])):
            return e["file"]
    return None


def main():
    draft = json.load(open(DRAFT, encoding="utf-8"))
    items = draft["c"]
    assert len(items) == 193, f"expected 193 pile-(c) items, got {len(items)}"

    # primary item per base frame (first occurrence in ledger order)
    primary = {}
    for it in items:
        b = base_key(it["key"])
        if b not in primary:
            primary[b] = it["id"]

    lines = []
    n_twin = n_crop = n_fetch = n_fresh = n_artifact = 0
    worst_cr = 0
    for it in items:
        wid, key, typ = it["id"], it["key"], it["type"]
        notes = []
        base = base_key(key)
        is_frame = bool(FRAME_RE.match(base))
        if typ == "crop":
            n_crop += 1
            cf = crop_file(key) or crop_file(base)
            notes.append("crop already cut"
                         + (f" ({cf}) - certify the crop as-is; blind pair on "
                            "the crop, re-cut from the frame only if a read "
                            "requests it" if cf else " - FILE NOT FOUND, re-cut"))
            # the crop's frame comes from its why-text
            m = re.search(r"03\d{3}_\d{2}_\d{4}[LR]?", it.get("why", ""))
            if m:
                base = m.group(0)
                is_frame = True
        if primary.get(base) not in (None, wid):
            if typ == "crop":
                notes.append(f"shares frame with {primary.get(base)} - may certify together")
            else:
                n_twin += 1
                notes.append(f"twin of {primary.get(base)} - certify jointly, no extra cost")
        if "PROMOTE" in it.get("why", ""):
            notes.append("promotes to (a) if the 1779 marriage certifies")
        if "4b caveat" in it.get("why", ""):
            notes.append("4a-negative; a blind sweep restoring it costs a fresh read ~2 cr")

        if not is_frame:
            n_artifact += 1
            notes.append("key is an artifact id, not a frame - locate its "
                         "frame from the ledger entry before certifying")

        if is_frame:
            read = best_read(base) or \
                best_read(key) or best_read(key.replace("matricula:", ""))
            disk, disktxt = frame_on_disk(base)
            if not disk:
                n_fetch += 1
            if read is None:
                rtxt = "NO local read - fresh HTR pass owed"
                if not disk:
                    notes.append("fetch the frame first (free)")
                n_fresh += 1
                credits = 2
            else:
                rtxt = f"read local ({read[1]} ln)"
                credits = 0
        else:
            read = best_read(key) or best_read(key.replace("matricula:", ""))
            disk = None
            disktxt = "frame n/a (artifact id)"
            if read is None:
                rtxt = "NO local read found"
                credits = 2
                n_fresh += 1
            else:
                rtxt = f"read local ({read[1]} ln)"
                credits = 0
        worst_cr += credits

        readers = "blind pair opus+fable"
        line = (f"- {wid} {base if is_frame else key}: {rtxt}, {disktxt} | "
                f"certify: same-hand ctrl + cell crops (free) -> {readers} | "
                f"est {credits} cr")
        if notes:
            line += " | " + "; ".join(notes)
        lines.append(line)

    hdr = [
        "### pile (c) certification costs — one line per item (staging breadth",
        "pass, 12 Sep; regenerate: scratch/prep_de/cert_costs.py). Cost model:",
        "fresh HTR ~2 cr/frame (measured 4a/6p); frame fetch, control cuts,",
        "cell crops and the blind pair are all free, so a frame whose read is",
        "already local certifies for 0 cr. Readers per policy: ONE",
        "cowork-opus + ONE cowork-fable blind pair per target (two votes;",
        "courier is an optional third, never required). Twin entries (same",
        "read re-ledgered as .jpg / _titan / _deathindex* / _kurrent27457 /",
        "_household) certify JOINTLY - one control + one blind pair covers",
        "them all.",
        "",
        f"Totals: {len(items)} items = {n_crop} crop items, {n_twin} twins",
        f"(no extra cost), {n_artifact} artifact-id keys to locate,",
        f"{n_fetch} frames to fetch (free), {n_fresh} reads needing a fresh",
        f"HTR pass. Base total: ~{worst_cr} credits. PLUS two CONDITIONAL",
        "items (03161_03_0016/0017, the 4a-negatives): ~2 cr EACH if a blind",
        "sweep restores them - so worst case ~"
        + str(worst_cr + 4)
        + " cr, well inside the ~170 remaining (Oct 1 adds 200).",
        "",
    ]
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(hdr))
        f.write("\n".join(lines) + "\n")
    print(f"wrote {len(lines)} lines -> {OUT}")
    print(f"totals: crops={n_crop} twins={n_twin} artifacts={n_artifact} "
          f"fetch={n_fetch} fresh={n_fresh} worst_cr={worst_cr}")


if __name__ == "__main__":
    sys.exit(main())
