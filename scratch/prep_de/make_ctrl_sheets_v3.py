#!/usr/bin/env python3
"""prep_de 12 Sep: contact sheets for the v3 control-card batches
(ctrl_20260912_1705*, 1709*, 1710*), mirroring ctrl_sheet_v2_*.png.
Rows = cards (RAW | CLAHE witness), caption = batch_nn + expect. Output:
scratch/prep_de/ctrl_sheet_v3_<n>.png"""
import datetime
import json
import os
from PIL import Image, ImageDraw

SCRATCH = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CROPS = os.path.join(SCRATCH, "mcp_crops")
OUT = os.path.join(SCRATCH, "prep_de")

BATCHES = [
    ("03168_04_0002R", [("170525_00", "Joseph")]),
    ("03168_04_0006R", [("170526_00", "Maria")]),
    ("03168_01_0033R", [("170907_00", "Ullrich"), ("170907_01", "Barbara"),
                        ("170908_00", "Ullrich"), ("170908_01", "Barbara")]),
    ("03168_03_0006R", [("170909_00", "Juni"), ("170909_01", "Georg"),
                        ("170909_02", "Johannes"), ("170909_03", "Adam"),
                        ("170909_04", "Sebastian"), ("170909_05", "Mai")]),
    ("03168_03_0019R", [("170910_00", "Nicolaus"), ("170910_01", "Jan"),
                        ("170910_02", "Maria"), ("170910_03", "Apr")]),
    ("03168_03_0021R", [("170911_00", "Kaspar"), ("170911_01", "Jan"),
                        ("170911_02", "Maria")]),
    ("03168_04_0006L", [("170912_00", "der"), ("170912_01", "Alter"),
                        ("170912_02", "eltern"), ("170912_03", "Barbara")]),
    ("03168_03_0022R", [("171015_00", "Peter"), ("171015_01", "Margar"),
                        ("171015_02", "Schöffner"), ("171015_03", "haspar"),
                        ("171015_04", "grünner"), ("171015_05", "Anna"),
                        ("171015_06", "Baunlein"), ("171015_07", "Joh")]),
    ("03168_04_0009R", [("171016_00", "Nov"), ("171016_01", "Franz"),
                        ("171016_02", "Engelbrösel"), ("171016_03", "Margar"),
                        ("171016_04", "Werb"), ("171016_05", "Michael"),
                        ("171016_06", "Engelbrecht")]),
    ("08_0025_folios44-45", [("170528_00", "Parocho"), ("170528_01", "Sub"),
                             ("170528_02", "eodem"), ("170528_03", "Ibidem"),
                             ("170528_04", "sua"), ("170528_05", "sie")]),
    ("08_0027_folios48-49", [("170529_00", "Aprilis"), ("170529_01", "annorum"),
                             ("170529_02", "aetatis"), ("170529_03", "erat"),
                             ("170529_04", "munita")]),
    ("08_0028_folios50-51", [("170530_00", "filius"), ("170530_01", "Aprilis"),
                             ("170530_02", "annorum"), ("170530_03", "ibidem"),
                             ("170530_04", "Catharina"), ("170530_05", "Georgii")]),
    ("03161_03_0009_kurrent27457", [("170531_00", "Mich"), ("170531_01", "berth"),
                                    ("170531_02", "Burth"), ("170531_03", "Joh"),
                                    ("170531_04", "Mach"), ("170531_05", "Namen")]),
]

VIEW_H = 240       # per-view normalized height
PAD = 14
CAP_H = 30
COL_W = 760
PER_SHEET = 8      # max card rows per sheet


def norm(im, h):
    w = int(im.width * h / im.height)
    return im.resize((min(w, COL_W - 2 * PAD), h), Image.LANCZOS)


def main():
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    sheet, rows = 0, []
    for stem, cards in BATCHES:
        for cid, expect in cards:
            raw = Image.open(os.path.join(CROPS, f"ctrl_20260912_{cid}.jpg"))
            wit = Image.open(os.path.join(CROPS, f"ctrl_20260912_{cid}_clahe.jpg"))
            rows.append((f"ctrl_20260912_{cid}  expect~{expect}  [{stem}]", raw, wit))
    made = []
    i = 0
    while i < len(rows):
        chunk = rows[i:i + PER_SHEET]
        H = PAD + sum(CAP_H + VIEW_H + PAD for _ in chunk)
        sheet_img = Image.new("RGB", (COL_W * 2, H), "white")
        d = ImageDraw.Draw(sheet_img)
        y = PAD
        for cap, raw, wit in chunk:
            d.text((PAD + 4, y + 6), cap, fill="black")
            y += CAP_H
            for k, im in enumerate((raw, wit)):
                v = norm(im, VIEW_H)
                sheet_img.paste(v, (COL_W * k + PAD, y))
                d.rectangle([COL_W * k + PAD, y, COL_W * k + PAD + v.width,
                             y + v.height], outline=(180, 180, 180))
            y += VIEW_H + PAD
        fn = os.path.join(OUT, f"ctrl_sheet_v3_{stamp}_{sheet}.png")
        sheet_img.save(fn)
        made.append(os.path.basename(fn))
        sheet += 1
        i += PER_SHEET
    print("sheets:", len(made))
    for m in made:
        print(" ", m)


if __name__ == "__main__":
    main()
