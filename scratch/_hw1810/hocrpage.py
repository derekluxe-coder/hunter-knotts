"""Find the exact scan leaf for each Henry Hunter entry, from the hOCR page map.

hOCR wraps every page in a div carrying its own leaf number, so this is a lookup
in the archive's own structure, not an inference from an assumed page offset.
"""
import re

html = open("scratch/_hw1810/vol.hocr", encoding="utf-8", errors="replace").read()

# Split on page divs; capture the ppageno / leaf id from each header.
parts = re.split(r"(<div class='ocr_page'[^>]*>)", html)
pages = []
for i in range(1, len(parts), 2):
    header = parts[i]
    body = parts[i + 1] if i + 1 < len(parts) else ""
    pages.append((header, body))

print("pages in hOCR:", len(pages))

NEEDLES = {
    "A-304 (the will)": re.compile(r"A[-~—]?\s?304"),
    "A-345 (the inventory)": re.compile(r"A[-~—]?\s?345"),
}

for idx, (header, body) in enumerate(pages):
    text = re.sub(r"<[^>]+>", " ", body)
    text = re.sub(r"\s+", " ", text)
    up = text.upper()
    if "HUNTER" not in up:
        continue
    ppage = re.search(r"ppageno (\d+)", header)
    imgm = re.search(r"image ['\"]?([^'\";]+)", header)
    found = [k for k, rx in NEEDLES.items() if rx.search(text)]
    print(f"\n=== hOCR page index {idx}  ppageno={ppage.group(1) if ppage else '?'} "
          f" image={imgm.group(1).split('/')[-1] if imgm else '?'}")
    print("    HUNTER count:", up.count("HUNTER"), "| markers:", found or "-")
    for m in re.finditer(r".{70}HUNTER.{110}", up):
        print("    ...", m.group(0).strip())
