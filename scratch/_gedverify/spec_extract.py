import fitz, re, sys

p = r"C:\Users\derek\.claude\projects\C--users-derek-hunter-knotts\c491f378-7ae0-45c9-b7af-7c28bbc1da56\tool-results\webfetch-1789961498801-s9zoni.pdf"
d = fitz.open(p)
print("pages:", d.page_count)
print("meta:", {k: v for k, v in d.metadata.items() if v})
full = []
for i in range(d.page_count):
    full.append(d[i].get_text())
txt = "\n".join(full)
open(r"C:\users\derek\hunter-knotts\scratch\_gedverify\ged551_text.txt", "w", encoding="utf-8").write(txt)
print("chars:", len(txt))
for i, pg in enumerate(full):
    if "NAME_TEXT" in pg:
        print("=== NAME_TEXT appears on page index", i, "(printed page label", d[i].get_label() or "?", ")")
