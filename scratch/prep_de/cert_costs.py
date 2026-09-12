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
  only a frame needing a fresh/complete HTR pass costs (~2 cr).

Reads real vs shell: pile (c) was classified content-aware (HANDOFF section 8
method: tiny right-page table reads are REAL). Shell detection here is only a
guard: <20 lines AND <400 chars flags 'sparse read - judge before certifying'.

Twins: ledger items 'X' and 'X.jpg' are the same read under two naming
passes; the twin line points at the first item and adds no cost.

Output: scratch/prep_de/cert_costs_lines.txt (one line per item, ledger order)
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
OUT = os.path.join(ROOT, "scratch", "prep_de", "cert_costs_lines.txt")


def best_read(stem):
    """Best local transcript for a stem: (label, lines, chars) or None."""
    cands = []
    for suf in ("", ".jpg", "_titan", "_deathindex", "_deathindex7783"):
        for ext, isxml in ((".txt", False), (".page.xml", True)):
            p = os.path.join(TKR, stem + suf + ext)
            if not os.path.exists(p):
                continue
            try:
                txt = open(p, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            if isxml:
                lines = txt.count("<TextLine")
            else:
                lines = sum(1 for l in txt.splitlines() if l.strip())
            cands.append((stem + suf + ext, lines, len(txt)))
    if not cands:
        return None
    cands.sort(key=lambda c: (c[1], c[2]), reverse=True)
    return cands[0]


def frame_on_disk(frame):
    for d in (MAT, os.path.join(ROOT, "scratch", "calibration")):
        if os.path.exists(os.path.join(d, frame + ".jpg")):
            return True
    return False


def main():
    draft = json.load(open(DRAFT, encoding="utf-8"))
    items = draft["c"]
    assert len(items) == 193, f"expected 193 pile-(c) items, got {len(items)}"

    # twins: same read keyed 'X' and 'X.jpg' -> first occurrence is primary
    primary = {}
    for it in items:
        k = it["key"]
        base = k[:-4] if k.endswith(".jpg") else k
        primary.setdefault(base, it["id"])

    lines = []
    n_twin = n_sparse = n_crop = n_fetch = n_fresh = 0
    for it in items:
        wid, key, typ = it["id"], it["key"], it["type"]
        notes = []
        if typ == "crop":
            n_crop += 1
            m = re.search(r"(03\d{3}_[0-9A-Za-z_]+?)[ ,.]", it["why"] + " ")
            frame = m.group(1) if m else "?"
            frame = frame.rstrip("_")
            notes.append("crop already cut")
            read = best_read(frame)
            disk = frame_on_disk(frame)
        else:
            base = key[:-4] if key.endswith(".jpg") else key
            frame = base
            if key.endswith(".jpg") and primary.get(base) != wid:
                n_twin += 1
                notes.append(f"TWIN of {primary.get(base)} - certify jointly, no extra cost")
            read = best_read(base)
            disk = frame_on_disk(base)
        if "PROMOTE" in it.get("why", ""):
            notes.append("promotes to (a) if the 1779 marriage certifies")
        if "4b caveat" in it.get("why", ""):
            notes.append("4a-negative; blind sweep to restore costs a fresh read ~2 cr")
            n_fresh += 1

        if read is None:
            rtxt = "NO local read"
            n_fresh += 1
            credits = 2
        else:
            _, ln, ch = read
            if ln < 20 and ch < 400:
                rtxt = f"sparse read ({ln} ln) - judge before certifying"
                n_sparse += 1
            else:
                rtxt = f"read local ({ln} ln)"
            credits = 2 if (ln < 20 and ch < 400) else 0
        if not disk:
            n_fetch += 1
            disktxt = "frame FETCH (free)"
        else:
            disktxt = "frame disk"

        readers = "blind pair opus+fable"
        line = (f"- {wid} {frame}: {rtxt}, {disktxt} | certify: 1 same-hand ctrl "
                f"+ cell crops (free) -> {readers} | est {credits} cr"
                + (f" | {', '.join(notes)}" if notes else ""))
        lines.append(line)

    hdr = [
        "### pile (c) certification costs — one line per item (staging breadth",
        "pass, 12 Sep; regenerate: scratch/prep_de/cert_costs.py). Cost model:",
        "fresh HTR ~2 cr/frame (4a/6p), frame fetch / control cut / crops /",
        "blind pair all free. A frame with its read already local certifies",
        "for 0 cr; readers are per policy one cowork-opus + one cowork-fable",
        f"blind pair per target. Totals: {len(lines)} items — {n_crop} crops,",
        f"{n_twin} twins (no extra cost), {n_sparse} sparse reads to judge,",
        f"{n_fetch} frames to fetch (free), {n_fresh} possible fresh reads",
        "(~2 cr each, worst case).",
        "",
    ]
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(hdr))
        f.write("\n".join(lines) + "\n")
    print(f"wrote {len(lines)} lines -> {OUT}")
    print(f"totals: crops={n_crop} twins={n_twin} sparse={n_sparse} "
          f"fetch={n_fetch} fresh-possible={n_fresh}")


if __name__ == "__main__":
    sys.exit(main())
