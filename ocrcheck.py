#!/usr/bin/env python3
"""ocrcheck.py — verify a transcription against the machine's own reading.

WHY
---
On 1 Sep 2026 Claude transcribed a gravestone as "JULY 15, 1839" when it says
1829. Asked to build a check, Claude ran OCR on the hardest possible sample —
weathered carving in raking light — watched it fail, and declared OCR useless
for the whole record. Derek called that hedging. He was right: it was
generalizing from one sample to avoid work.

Tested properly across document types, tesseract:
  * READS printed book pages well (65 real words from Gwathmey p.118, including
    the page number, the running head, and the Bybee entries)
  * READS printed form labels partially (PLACE OF DEATH, County of,
    REGISTRATION CARD)
  * READS carved capitals partially (WALKER, MOTHER off the Walker stone)
  * CANNOT read cursive hand — the 1832 declaration and the German parish
    registers come back as noise

So the honest gate is not "OCR everything" and not "OCR is useless". It is:
WHERE THE MACHINE CAN READ THE SOURCE, ITS READING MUST AGREE WITH CLAUDE'S.

WHAT IT DOES
------------
For each source, OCR the image, then check what fraction of the distinctive
tokens in Claude's transcription actually appear in the machine's reading.
A source whose OCR is legible (enough real words) but whose agreement is poor
is flagged: either the transcription is wrong, or it describes a different
image.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.abspath(__file__))
# The flat bootstrap workspace keeps media inside it; the older layout kept the
# workspace in a subdir. Search both, workspace layout first.
BASES = (os.path.join(ROOT, "deploy", "main"),
         os.path.join(ROOT, "snap", "main"),
         os.path.join(os.path.dirname(ROOT), "deploy", "main"))


def find_image(rel):
    for b in BASES:
        p = os.path.join(b, rel)
        if os.path.exists(p):
            return p
    return None


def tesseract_cmd():
    """TESSERACT_EXE wins, then a copy bundled in the workspace, then PATH."""
    env = os.environ.get("TESSERACT_EXE")
    if env and os.path.exists(env):
        return env
    bundled = os.path.join(ROOT, "tesseract", "tesseract.exe")
    if os.path.exists(bundled):
        return bundled
    for cand in ("tesseract", "tesseract.exe"):
        from shutil import which
        if which(cand):
            return cand
    sys.exit("ocrcheck.py: no tesseract found. Set TESSERACT_EXE, put a copy in "
             "<workspace>/tesseract/tesseract.exe, or install it on PATH.")


def ocr(path):
    from PIL import Image, ImageOps, ImageFilter
    im = Image.open(path).convert("L")
    if im.width < 1200:
        im = im.resize((im.width * 3, im.height * 3), Image.LANCZOS)
    im = ImageOps.autocontrast(im).filter(ImageFilter.SHARPEN)
    # 17 Sep 2026 — THIS WAS A FIXED SHARED FILENAME AND IT MADE THE GATE LIE.
    # Every call wrote os.path.join(gettempdir(), "_ocrcheck.png"). publish.py
    # OCRs ~290 sources in a loop, so ANY second process running this check at
    # the same time overwrote the file between one call's save and its
    # tesseract run - and the gate then scored image A against image B's text.
    # Caught in the act: a source that scores 0.9451 measured alone was
    # reported by the gate as 0.0549, failing the publish, because a hand-run
    # check in another shell had replaced the temp file mid-sweep. A flaky gate
    # is worse than a missing one: it fails the wrong source, and the obvious
    # response is to "fix" a record that was never broken.
    # One temp file per call, removed afterwards.
    fd, tmp = tempfile.mkstemp(prefix="_ocrcheck_", suffix=".png")
    os.close(fd)
    try:
        im.save(tmp)
        r = subprocess.run([tesseract_cmd(), tmp, "stdout", "--psm", "6"],
                           capture_output=True, text=True)
        return " ".join((r.stdout or "").split())
    finally:
        try:
            os.remove(tmp)
        except OSError:
            pass


def tokens(text):
    """Distinctive tokens: words of 4+ letters, and 4-digit years."""
    words = {w.lower() for w in re.findall(r"[A-Za-z\u00c0-\u017f]{4,}", text or "")}
    years = set(re.findall(r"\b1[5-9]\d\d\b", text or ""))
    return words, years


def check(source):
    """Returns (legible, agreement, detail) for one source."""
    img = source.get("image")
    if not img:
        return None
    p = find_image(img)
    if not p:
        return None
    # A CAPTION IS NOT A TRANSCRIPTION. The first Windows run of this check
    # compared OCR against captions for six certificates that have no
    # transcription on file, and flagged them as disagreements. There was
    # nothing to disagree WITH: the caption is a description, not a claim about
    # the text on the page. The machine check applies to transcriptions only;
    # missing transcriptions are a separate, already-tracked debt (sweep.py).
    tr = source.get("transcription") or ""
    if len(tr) < 40:
        return None
    machine = ocr(p)
    # LEGIBILITY MUST MEAN THE MACHINE READ WORDS, NOT THAT IT EMITTED LETTERS.
    # A first version counted any 4-letter alphabetic token as a "real word", so
    # cursive noise like "Apeince liae Legs" scored as legible and every
    # handwritten source was flagged as a transcription mismatch. Real reading
    # produces COMMON words; noise does not.
    COMMON = {"the", "and", "for", "was", "with", "that", "this", "from", "county",
              "state", "born", "died", "name", "date", "place", "year", "years",
              "age", "his", "her", "son", "daughter", "wife", "husband", "father",
              "mother", "married", "death", "birth", "record", "certificate",
              "registration", "card", "township", "city", "town", "street",
              "revolution", "war", "pension", "soldier", "private", "regiment",
              "der", "und", "von", "die", "das", "ist", "sind", "anno", "annus"}
    low = [w.lower().strip(".,;:") for w in machine.split()]
    common_hits = sum(1 for w in low if w in COMMON)
    real = [w for w in machine.split() if len(w) > 3 and w.isalpha()]
    # 219 slipped through at six common-word hits on pure noise, so the bar is
    # raised and the ratio of common words to total words must also hold up.
    ratio = common_hits / max(1, len(low))
    legible = common_hits >= 8 and ratio >= 0.03
    mw, my = tokens(tr)
    ow, oy = tokens(machine)
    # ignore very common words
    STOP = {"the", "and", "that", "with", "this", "from", "were", "which", "their",
            "have", "been", "said", "county", "state", "name", "date", "place"}
    mw = {w for w in mw if w not in STOP}
    hit = len(mw & ow)
    agree = hit / max(1, len(mw))
    yhit = len(my & oy)
    return legible, agree, {"ocr_words": len(real), "claimed_tokens": len(mw),
                            "matched": hit, "years_claimed": len(my), "years_matched": yhit,
                            "ocr_sample": machine[:110]}


if __name__ == "__main__":
    sources = json.load(open(os.path.join(ROOT, "record", "sources.json"), encoding="utf-8"))
    legible_n = illegible_n = 0
    flags = []
    rows = []
    for s in sources:
        r = check(s)
        if r is None:
            continue
        legible, agree, d = r
        if legible:
            legible_n += 1
            rows.append((s["id"], agree, d))
            # A legible source whose OCR reading shares almost nothing with the
            # transcription is either mis-transcribed or describes a different
            # image. Below 25% agreement, say so.
            if agree < 0.25:
                flags.append((s["id"], agree, d))
        else:
            illegible_n += 1
    print(f"OCR CROSS-CHECK \u2014 {legible_n} sources the machine can read, "
          f"{illegible_n} it cannot (hand-written)\n")
    for sid, agree, d in sorted(rows, key=lambda x: x[1], reverse=True):
        mark = "ok " if agree >= 0.25 else "LOW"
        print(f"  {mark} {agree*100:5.1f}%  {d['matched']}/{d['claimed_tokens']} tokens, "
              f"years {d['years_matched']}/{d['years_claimed']}  {sid[:56]}")
    if flags:
        print(f"\n  {len(flags)} legible source(s) where the machine's reading does NOT "
              f"support the transcription:")
        for sid, agree, d in flags:
            print(f"     {sid}")
            print(f"        machine saw: {d['ocr_sample']}")
    sys.exit(0)
