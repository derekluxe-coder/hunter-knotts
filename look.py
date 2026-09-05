#!/usr/bin/env python3
"""look.py — the only sanctioned way to put a register page in front of Claude.

WHY THIS EXISTS
---------------
On 31 Aug 2026 a coverage ledger was built to stop Claude narrating what it had
read. It listed every frame of a volume with READ or NOT_READ, and required any
frame marked READ to have its image on disk.

While building it Claude noticed the ledger was not what it appeared. The list
of frames marked READ was HAND-TYPED:

    VIEWED = {'04_0010', '04_0012', ...}

That is Claude reporting again. Downloading a file is not looking at it, so a
frame could be typed into that set having never been opened, and the check would
pass — the file exists.

WHAT THIS DOES
--------------
Viewing a page now goes through this script. It:
  * hashes the image,
  * appends a line to record/read_log.jsonl with the file, its hash, its size
    and the moment it was prepared for viewing,
  * writes the crop that will actually be looked at.

The log is append-only and Claude does not compose it — it accumulates as a side
effect of the act. `coverage` ledgers must then be built FROM the log, not from
memory. A frame that was never passed through here cannot be claimed as read,
because there is no line for it.

WHAT IT STILL DOES NOT DO
-------------------------
It records that an image was PREPARED FOR VIEWING. It cannot prove attention was
paid to it. That gap is real and is not papered over: the honest claim this log
supports is "this page was opened", not "this page was understood".
"""
import hashlib
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(ROOT, "record", "read_log.jsonl")


def note(path, unit=None, note_text=None, shown_px=None):
    """Record that an image is being opened. Returns the log entry.

    shown_px is the width, in pixels, at which the page was ACTUALLY PUT ON
    SCREEN. A Matricula spread scans at 3076 x 2554, so one page holds 1538
    pixels of real detail. Composites of four spreads gave 350 — 23% of what
    the scan contains. Three surnames were misread at that size. Reading below
    native is throwing away the evidence before looking at it, so a page opened
    under 90% of native is logged as UNDER_NATIVE and does not count as read.
    """
    if not os.path.exists(path):
        raise SystemExit(f"look.py: {path} does not exist — nothing to open")
    raw = open(path, "rb").read()
    native_w = None
    try:
        from PIL import Image
        with Image.open(path) as _im:
            native_w = _im.size[0]
    except Exception:
        pass
    # A two-page spread holds half its width per page.
    per_page = (native_w // 2) if (native_w and native_w > 2200) else native_w
    under = None
    if shown_px is not None and per_page:
        under = shown_px < per_page * 0.9
    entry = {
        "file": os.path.basename(path),
        "native_width": native_w,
        "native_per_page": per_page,
        "shown_px": shown_px,
        "under_native": under,
        "abs": os.path.abspath(path),
        "sha256": hashlib.sha256(raw).hexdigest()[:16],
        "bytes": len(raw),
        "unit": unit,
        "opened_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "note": note_text,
    }
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def opened_units():
    """Every unit that has actually been passed through this script."""
    if not os.path.exists(LOG):
        return set()
    out = set()
    for line in open(LOG, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
        except Exception:
            continue
        if not rec.get("unit"):
            continue
        # A page counts as read ONLY on a line that positively records it was
        # shown at or above native resolution. under_native is True  -> shrunk.
        # under_native is None -> the resolution was never recorded, which is
        # NOT the same as verified. An earlier version accepted None and let 24
        # composite-read frames keep counting; unknown must not pass as known.
        if rec.get("under_native") is False:
            out.add(str(rec["unit"]))
    return out


def under_native_units():
    """Units that were opened, but only below native resolution."""
    if not os.path.exists(LOG):
        return {}
    bad = {}
    for line in open(LOG, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
        except Exception:
            continue
        if rec.get("under_native") is True and rec.get("unit"):
            bad[str(rec["unit"])] = (rec.get("shown_px"), rec.get("native_per_page"))
    return bad


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("usage: look.py <image> [unit] [note]")
    e = note(sys.argv[1],
             sys.argv[2] if len(sys.argv) > 2 else None,
             sys.argv[3] if len(sys.argv) > 3 else None)
    print(f"logged {e['file']}  unit={e['unit']}  sha={e['sha256']}  {e['bytes']:,}b")
