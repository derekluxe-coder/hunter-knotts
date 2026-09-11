"""Cut the RT0029 candidate crops in NATIVE coordinates and lay them out so every
one can be proved by eye BEFORE any reader sees it.

Three sessions running, a blind reader caught a clipped crop of the orchestrator's
(sections 19 and 20). The standing fix is: place boxes from native coordinates, never
from an overview, and look at every crop before dispatch.
"""
import os
import sys

from PIL import Image

SRC = "scratch/rt26/rush_marriage_1871.jpg"
OUT = "out/_tmp/rt29cuts"

# name -> (x, y, w, h) in NATIVE pixels of the full 4908x4119 page
# Round 2. Round 1's three controls were all multi-word or mis-placed ("Husband ana",
# "Circuit Cou", "shall be his s") and t6 merged two lines, the upper of which carries
# the groom's name that commit f358fef has already leaked into every subagent's
# context. All boundaries below are read off a native-coordinate ruler
# (scratch/rt26/ruler.py), not off an overview.
BOXES = {
    # targets
    "t1_margin_bride":  (2540, 2404, 570, 104),   # margin index, bride line
    "t2_body_bride":    (3650, 2698, 570, 104),   # licence body: "and <bride>"
    "t3_return_bride":  (2565, 3492, 615, 112),   # return: "and <bride>"
    "t4_date_return":   (3270, 3496, 1150, 88),   # return: ", on the __ day of ____ 18__"
    "t5_officiant":     (3680, 3594, 590, 100),   # the minister's signature
    # Single-word controls, same hand, from lines that are NOT targets. Rounds 1 and 2
    # were both clipped or multi-word by eye; these three x-extents come from a COLUMN
    # INK PROFILE above the baseline (scratch/rt26/words.py), where each is separated
    # from its neighbours by a gap far wider than any intra-word pen lift.
    "c1_empowered":     (3066, 2652, 230,  68),   # profile run 3073..3288
    "c2_authorized":    (3919, 2652, 217,  68),   # profile run 3926..4128
    "c3_marriage":      (3165, 3424, 152,  66),   # profile run 3172..3309
}


def main():
    os.makedirs(OUT, exist_ok=True)
    im = Image.open(SRC)
    print("page:", im.size)
    sheet_rows = []
    for name, (x, y, w, h) in BOXES.items():
        c = im.crop((x, y, x + w, y + h))
        scale = 3
        c3 = c.resize((c.size[0] * scale, c.size[1] * scale), Image.LANCZOS)
        p = os.path.join(OUT, name + ".jpg")
        c3.save(p, quality=95)
        print("%-18s native %4d,%4d %4dx%-4d -> %s %s" % (name, x, y, w, h, p, c3.size))
        sheet_rows.append((name, c3))

    # one contact sheet so all nine can be judged in a single look
    pad = 14
    W = max(c.size[0] for _, c in sheet_rows) + pad * 2
    H = sum(c.size[1] + pad for _, c in sheet_rows) + pad
    sheet = Image.new("RGB", (W, H), "white")
    yy = pad
    for name, c in sheet_rows:
        sheet.paste(c, (pad, yy))
        yy += c.size[1] + pad
    if sheet.size[1] > 3400:
        sheet = sheet.resize((int(sheet.size[0] * 3400 / sheet.size[1]), 3400), Image.LANCZOS)
    sheet.save("out/_tmp/rt29_contact.jpg", quality=92)
    print("contact sheet: out/_tmp/rt29_contact.jpg", sheet.size)


if __name__ == "__main__":
    main()
