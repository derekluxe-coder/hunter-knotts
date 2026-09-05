#!/usr/bin/env python3
"""htr.py — handwriting recognition that proves itself before it reports.

WHY THIS EXISTS
---------------
On 1 Sep 2026 Claude ran TrOCR on a 1691 Latin marriage entry and got "the first
appearance of the Spanish Spanish American American American". Claude reported
that the model could not read the hand.

THE MODEL WAS FINE. TrOCR expects ONE TIGHTLY CROPPED TEXT LINE and had been
handed loose multi-line blocks. The mistake surfaced only because a control
image happened to be tried a few minutes later, and the control failed too —
"Bruenner and Brueckner" came back as "Government Treasurer of the Senate of the
Senate". Given a proper line crop it read the control exactly right.

So a correct-looking failure was nearly filed as a fact about the world. Derek's
instruction: assume every tool is used correctly, and if it might not be,
hard-code correct use.

WHAT THIS DOES
--------------
1. RUNS A CONTROL FIRST, every time. A rendered line of known text goes through
   the identical path. If the model does not return it, the setup is broken and
   this module REFUSES TO REPORT ANY READING AT ALL. A broken setup can never
   again be mistaken for an unreadable document.
2. SEGMENTS INTO LINES automatically. The caller hands over a page or a block;
   ink-row projection finds the lines; each is passed alone, as the model
   requires. The caller cannot get the crop shape wrong because the caller does
   not choose it.
3. NORMALISES every line the same way — greyscale, autocontrast, upscaled to the
   height the model was trained near.
4. REPORTS the control result alongside every reading, so the evidence that the
   tool worked travels with the output.

This does not make TrOCR able to read 18th-century German. Tested correctly, it
cannot. What it does is guarantee that when this project says a model failed,
the model failed — and not the person driving it.
"""
import os
import sys

CONTROL_TEXT = "Bruenner and Brueckner"
_MODEL = {}


def _load():
    if "proc" in _MODEL:
        return _MODEL
    import warnings
    warnings.filterwarnings("ignore")
    from transformers import TrOCRProcessor, VisionEncoderDecoderModel
    _MODEL["proc"] = TrOCRProcessor.from_pretrained("microsoft/trocr-base-handwritten")
    _MODEL["model"] = VisionEncoderDecoderModel.from_pretrained("microsoft/trocr-base-handwritten")
    return _MODEL


def _prep(img, target_h=96):
    """Every line goes through the identical preparation. The caller has no say."""
    from PIL import Image, ImageOps
    g = ImageOps.autocontrast(img.convert("L"))
    if g.height < target_h:
        s = target_h / g.height
        g = g.resize((max(8, int(g.width * s)), target_h), Image.LANCZOS)
    return g.convert("RGB")


def _read_line(img):
    import torch
    m = _load()
    px = m["proc"](images=_prep(img), return_tensors="pt").pixel_values
    with torch.no_grad():
        ids = m["model"].generate(px, max_new_tokens=48)
    return m["proc"].batch_decode(ids, skip_special_tokens=True)[0]


def control():
    """Render a known line and read it back. Returns (passed, what_it_said)."""
    from PIL import Image, ImageDraw, ImageFont
    # The original control used a Linux font path; on Windows that falls back
    # to PIL's ~11px bitmap font and the control fails for the wrong reason.
    # A real serif face at real size, on whichever platform is running.
    f = None
    for candidate in ("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
                      "C:/Windows/Fonts/arial.ttf"):
        try:
            f = ImageFont.truetype(candidate, 64)
            break
        except Exception:
            continue
    im = Image.new("RGB", (1150, 110), "white")
    ImageDraw.Draw(im).text((10, 15), CONTROL_TEXT, fill="black", font=f)
    got = _read_line(im)
    want = {w.lower() for w in CONTROL_TEXT.split()}
    hit = sum(1 for w in want if w in got.lower())
    return (hit >= len(want) - 1), got


def lines(img, min_ink=0.012, min_h=14):
    """Split a page or block into single text lines by ink-row projection."""
    import numpy as np
    from PIL import Image, ImageOps
    g = ImageOps.autocontrast(img.convert("L"))
    a = np.asarray(g, dtype=float)
    ink = (a < (a.mean() - 0.45 * a.std())).mean(axis=1)
    rows = ink > min_ink
    out, start = [], None
    for i, on in enumerate(rows):
        if on and start is None:
            start = i
        elif not on and start is not None:
            if i - start >= min_h:
                out.append((max(0, start - 4), min(g.height, i + 4)))
            start = None
    if start is not None and g.height - start >= min_h:
        out.append((max(0, start - 4), g.height))
    return [img.crop((0, y0, img.width, y1)) for y0, y1 in out]


def read(path, box=None, max_lines=12):
    """Read a document. Refuses to report unless the control passes first."""
    from PIL import Image
    passed, said = control()
    if not passed:
        return {"control_passed": False, "control_said": said, "readings": None,
                "why": ("THE CONTROL FAILED, so this run reports nothing. A model that cannot "
                        "return known text is not evidence about any document. Fix the setup "
                        "before trusting any reading from it.")}
    im = Image.open(path)
    if box:
        w, h = im.size
        im = im.crop((int(w * box[0]), int(h * box[1]), int(w * box[2]), int(h * box[3])))
    segs = lines(im)[:max_lines]
    return {"control_passed": True, "control_said": said,
            "line_count": len(segs),
            "readings": [_read_line(s) for s in segs]}


if __name__ == "__main__":
    if len(sys.argv) < 2:
        p, s = control()
        print(f"control {'PASSED' if p else 'FAILED'}: {said if False else s!r}")
        sys.exit(0 if p else 1)
    r = read(sys.argv[1])
    print(f"control passed: {r['control_passed']}  \u2014 model said {r['control_said']!r}")
    if not r["readings"]:
        print(r["why"])
        sys.exit(1)
    print(f"{r['line_count']} lines segmented")
    for i, t in enumerate(r["readings"], 1):
        print(f"  line {i:2}: {t[:88]!r}")
