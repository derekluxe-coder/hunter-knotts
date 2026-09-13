#!/usr/bin/env python3
"""crop.py — read a document, and leave behind the exact pixels you read.

WHY THIS EXISTS
---------------
On 1 Sep 2026 Claude read a gravestone as "JULY 15, 1839". The stone says 1829.
The error sat published on both sites until a magnification rule forced a
re-read.

The gates built that day made the error FINDABLE. They did not make it
CHECKABLE, because "read at 8x magnification" does not say WHERE. Derek could
not put his eye on the same pixels without asking Claude which pixels those
were — and asking Claude is the thing that fails.

OCR was tried as a cross-check and abandoned honestly: tesseract returned a
single character from that stone across five preprocessing variants and three
page-segmentation modes. It cannot read weathered carving or 18th-century German
hand. A gate built on it would be theatre.

WHAT THIS DOES INSTEAD
----------------------
Every reading records the image, the crop box in FRACTIONS of the image, the
scale, and the text claimed. `crop.py --check <id>` regenerates that exact crop
from the published image and writes it out to be looked at again — by Claude, by
Derek, or by anyone with the site.

It does not stop a misreading. It removes Claude from the position of being the
only one who can find it: the claim now carries the coordinates of its own
evidence, and checking takes one command instead of a conversation.
"""
import contextlib
import hashlib
import json
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.abspath(__file__))
READS = os.path.join(ROOT, "record", "readings.json")
# Where a published image may live. The flat bootstrap workspace keeps media in
# snap/main/ and deploy/main/ INSIDE the workspace; the older layout kept them
# beside it. Both are searched, workspace layout first.
BASES = (os.path.join(ROOT, "deploy", "main"),
         os.path.join(ROOT, "snap", "main"),
         os.path.join(os.path.dirname(ROOT), "deploy", "main"),
         ROOT)


def _load():
    if os.path.exists(READS):
        return json.load(open(READS, encoding="utf-8"))
    return []


def record(image, box, scale, text, reading_id, note=None, hand=None, engine_targets=None):
    """Record a reading with the exact pixels it came from.

    image     path to the published image, relative to a deploy tree
    box       (x0, y0, x1, y1) as FRACTIONS of width/height, 0-1
    scale     the factor the crop was enlarged by when read
    text      exactly what was read
    hand      5 Sep 2026 (check Q): "handwritten" | "typed" | "printed" | "mixed" - REQUIRED for
              readings registered after the policy cutoff; the gate cannot tell type from script
    engine_targets  list of reading_engine target ids whose blind controlled runs read this crop -
              REQUIRED when hand is handwritten or mixed (policy: cowork-opus + cowork-fable passing)

    13 Sep 2026, belt 3: this was the only record-writing tool without an atomic
    write or a lock — a crash or concurrent session here truncated readings.json,
    which feed build_ledger, review_pack, check R and publish. The write is now
    tmp+os.replace under an O_EXCL lock (the reading_engine _locked pattern).
    """
    src = None
    for base in BASES:
        p = os.path.join(base, image)
        if os.path.exists(p):
            src = p
            break
    if not src:
        raise SystemExit(f"crop.py: cannot find {image}")
    raw = open(src, "rb").read()
    import time as _time
    lock = READS + ".lock"
    deadline = _time.time() + 60
    while True:
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(os.getpid()).encode()); os.close(fd)
            break
        except FileExistsError:
            if _time.time() > deadline:
                raise SystemExit("crop.py: readings.json lock busy >60s - another recorder is active")
            _time.sleep(0.25)
    try:
        rows = _load()
        rows = [r for r in rows if r.get("reading_id") != reading_id]
        rows.append({
            "reading_id": reading_id,
            "image": image,
            "image_sha256": hashlib.sha256(raw).hexdigest()[:16],
            "box_fractional": list(box),
            "scale": scale,
            "text_read": text,
            "note": note,
        })
        if hand is not None:
            rows[-1]["hand"] = hand
        if engine_targets:
            rows[-1]["engine_targets"] = list(engine_targets)
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(READS), prefix=".readings.", suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            json.dump(rows, f, indent=1, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, READS)
        return rows[-1]
    finally:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(lock)


def regenerate(reading_id, out=None):
    """Rebuild the exact crop a reading came from, so it can be looked at again."""
    import tempfile
    if out is None:
        out = os.path.join(tempfile.gettempdir(), "recheck.png")
    from PIL import Image, ImageOps, ImageFilter
    rows = {r["reading_id"]: r for r in _load()}
    if reading_id not in rows:
        raise SystemExit(f"crop.py: no reading called {reading_id}")
    r = rows[reading_id]
    src = None
    for base in BASES:
        p = os.path.join(base, r["image"])
        if os.path.exists(p):
            src = p
            break
    if not src:
        raise SystemExit(f"crop.py: image {r['image']} is missing")
    raw = open(src, "rb").read()
    live = hashlib.sha256(raw).hexdigest()[:16]
    if live != r["image_sha256"]:
        print(f"  WARNING: the image has CHANGED since this reading "
              f"({r['image_sha256']} -> {live})")
    im = Image.open(src).convert("L")
    w, h = im.size
    x0, y0, x1, y1 = r["box_fractional"]
    c = im.crop((int(w * x0), int(h * y0), int(w * x1), int(h * y1)))
    s = r["scale"]
    c = ImageOps.autocontrast(c.resize((int(c.width * s), int(c.height * s)),
                                       Image.LANCZOS)).filter(ImageFilter.SHARPEN)
    c.thumbnail((3000, 3000))
    c.save(out)
    print(f"  reading   : {reading_id}")
    print(f"  image     : {r['image']}")
    print(f"  box       : {r['box_fractional']} at {s}x")
    print(f"  text read : {r['text_read']}")
    print(f"  written to: {out} \u2014 look at it and see whether the text is right")
    return out


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "--check":
        regenerate(sys.argv[2])
    else:
        for r in _load():
            print(f"  {r['reading_id']:28} {r['image'][:52]:54} {r['scale']}x  {r['text_read'][:40]}")
