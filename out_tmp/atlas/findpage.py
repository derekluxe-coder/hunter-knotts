import fitz

doc = fitz.open("c1880_14.pdf")
print("pages:", doc.page_count)
for i in range(doc.page_count):
    t = doc[i].get_text()
    if "TABLE X." in t and "WHERE BORN" in t.upper():
        print("PDF page index", i, "-> has TABLE X")
    head = t[:200].replace("\n", " ")
    if "482" in head or "483" in head or "480" in head or "481" in head:
        print("idx", i, "HEAD:", head[:120])
