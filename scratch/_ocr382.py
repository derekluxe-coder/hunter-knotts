"""What does the machine actually read on media 382, and what did I claim?

The gate said my transcription scored 0.209 against tesseract, under its 0.25
bar. The gate is right and the fault is mine: I transcribed printed form text
partly from what an Indiana certificate of this era USUALLY says rather than
strictly from what is legible on THIS scan. That is supplying a plausible
value, which this record forbids anywhere.

So: print the intersection and the difference, and rebuild the transcription
from what can actually be corroborated.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import ocrcheck as oc  # noqa: E402

srcs = json.loads((ROOT / "record" / "sources.json").read_text(encoding="utf-8"))
s = [x for x in srcs if x["id"].startswith("media/382")][0]

legible, agree, detail = oc.check(s)
print(f"legible={legible}  agree={agree:.3f}")
print("detail:", {k: v for k, v in detail.items() if k != "ocr_sample"})
print()

p = oc.find_image(s["image"])
machine = oc.ocr(p)
mw, my = oc.tokens(s["transcription"])
ow, oy = oc.tokens(machine)
STOP = {"the", "and", "that", "with", "this", "from", "were", "which", "their",
        "have", "been", "said", "county", "state", "name", "date", "place"}
mw = {w for w in mw if w not in STOP}

print(f"claimed tokens (minus stopwords): {len(mw)}")
print(f"OCR tokens: {len(ow)}")
print(f"\nMATCHED ({len(mw & ow)}):")
print("  " + " ".join(sorted(mw & ow)))
print(f"\nCLAIMED BUT NOT CORROBORATED ({len(mw - ow)}):")
print("  " + " ".join(sorted(mw - ow)))
print(f"\nOCR SAW BUT I DID NOT CLAIM ({len(ow - mw)}):")
print("  " + " ".join(sorted(ow - mw))[:1200])
