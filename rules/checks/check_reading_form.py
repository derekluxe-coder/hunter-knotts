#!/usr/bin/env python3
"""Check for rule R10a/R5/NN-4: a reading is real text backed by a crop, or it
is 'illegible' with a reason. There is no third thing.

ADAPTED 4 Sep 2026 to accept EITHER readings envelope (do not weaken either):

  Compiler envelope (rules/fixtures/readings_fixture.json):
      {id, target, crop: {image, box}, text}

  Live pipeline envelope (crop.py record(), record/readings.json):
      {reading_id, image, image_sha256, box_fractional, scale, text_read}

Both envelopes must satisfy the SAME law:
  EITHER  crop coordinates (image + box / box_fractional) AND claimed text
  OR      status: "illegible" AND a reason

The live envelope is NOT weakened: an entry claiming text_read without
box_fractional fails exactly as a compiler-envelope entry claiming text
without crop fails. image_sha256 is reported when present (publish.py's
regeneration gate checks it separately); its absence here is a note, not a
pass condition, because this check is about FORM — crop.py/publish.py own
regeneration.

Usage: python check_reading_form.py <readings.json>
Exit 0 = clean. Exit 1 = at least one forbidden reading (printed).
"""
import json, sys


def _rid(r):
    return r.get("id") or r.get("reading_id") or "(no id)"


def reading_ok(r):
    # The one legal alternative in EITHER envelope: an honest gap.
    if r.get("status") == "illegible":
        return (bool(r.get("reason")), "illegible without reason")

    # Compiler envelope: {crop: {image, box}, text}
    crop = r.get("crop")
    if isinstance(crop, dict):
        if r.get("text") and crop.get("image") and crop.get("box"):
            return (True, "")

    # crop.py envelope: {image, box_fractional, text_read}
    if r.get("text_read") and r.get("image") and r.get("box_fractional"):
        return (True, "")

    return (False,
            "claimed text with no crop and no illegible marker - "
            "a plausible value is a lie with good manners")


def main(path):
    readings = json.load(open(path, encoding="utf-8"))
    failures = 0
    for r in readings:
        ok, why = reading_ok(r)
        if ok:
            if r.get("status") == "illegible":
                what = "illegible (finding recorded)"
            elif isinstance(r.get("crop"), dict):
                what = "crop-backed text (compiler envelope)"
            else:
                what = "crop-backed text (crop.py envelope%s)" % (
                    "" if r.get("image_sha256") else "; no image_sha256 — "
                    "publish.py regeneration gate will demand it")
            print("OK      %s  %s" % (_rid(r), what))
        else:
            failures += 1
            print("FORBIDDEN %s  (%s)" % (_rid(r), why))
    if failures:
        print("RESULT: %d reading(s) fail R10a/R5 - publish refuses" % failures)
        return 1
    print("RESULT: all %d readings in legal form" % len(readings))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
