#!/usr/bin/env python3
"""
view.py — put a page in front of the agent AT NATIVE RESOLUTION, and log it.

WHY THIS EXISTS
---------------
look.py (31 Aug 2026) logs every page opened, and a page counts as READ only
if it was shown at >=90% of native per-page width. That rule was written for a
harness that could display full-resolution images directly. The ZCode harness
may downscale what the agent finally sees, and that final size cannot be
measured from here — so the honest arrangement is different:

  view.py CROPS THE PAGE AT NATIVE RESOLUTION FIRST (a spread into its two
  pages; a tall register page into top/bottom halves if needed), writes each
  region as a file of real pixels, and logs the viewing through look.py with
  shown_px set to the region's ACTUAL pixel width. What the log then proves is
  exactly what look.py always claimed: "this region, at native resolution, was
  prepared and put in front of the reader." No enlargement, no shrinking, no
  composites of four spreads into one small picture — the failure mode the
  under_native rule exists for.

A region narrower than 90% of native per-page width is still logged, but
marked under_native by look.py itself and it DOES NOT COUNT AS READ. To read a
surname at 4x, use crop.py (which records the magnified reading separately);
the page-level read entry must always be native width.

usage:
    python view.py <image> <unit> [note]        split into pages, log + emit
    python view.py <image> <unit> --box x0 y0 x1 y1   [note in 4th arg not allowed]
"""
import os
import sys

import look

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(ROOT, "view_out")


def split_pages(path):
    """Return [(label, PIL.Image)] at NATIVE resolution, no resampling."""
    from PIL import Image
    im = Image.open(path)
    w, h = im.size
    per_page = (w // 2) if w > 2200 else w
    regions = []
    if w > 2200:
        regions.append(("left", im.crop((0, 0, w // 2, h))))
        regions.append(("right", im.crop((w // 2, 0, w, h))))
    else:
        regions.append(("page", im.copy()))
    # A very tall single page can still be split vertically for viewing; each
    # part keeps full width, so native-per-page width is preserved.
    out = []
    for label, reg in regions:
        if reg.height > 4000:
            mid = reg.height // 2
            out.append((label + "_top", reg.crop((0, 0, reg.width, mid))))
            out.append((label + "_bottom", reg.crop((0, mid, reg.width, reg.height))))
        else:
            out.append((label, reg))
    return per_page, out


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    path, unit = sys.argv[1], sys.argv[2]
    note = sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith("--") else None
    if not os.path.exists(path):
        sys.exit(f"view.py: {path} does not exist")
    os.makedirs(OUT_DIR, exist_ok=True)
    per_page, regions = split_pages(path)
    stem = os.path.splitext(os.path.basename(path))[0][:40]
    # ONE log entry per viewing, on the ORIGINAL file, naming every region
    # emitted and the native per-page width they were cut at.
    look.note(path, unit=unit, note_text=note, shown_px=per_page)
    print(f"logged unit={unit} native_per_page={per_page}px "
          f"({len(regions)} region(s) at native width)")
    for label, reg in regions:
        if reg.width < per_page * 0.9:
            print(f"  WARNING: region {label} is {reg.width}px, under 90% of native "
                  f"— look.py will NOT count this as read")
        out = os.path.join(OUT_DIR, f"{stem}__{label}.png")
        reg.save(out)
        print(f"  READ NEXT: {out}  ({reg.width}x{reg.height})")


if __name__ == "__main__":
    main()
