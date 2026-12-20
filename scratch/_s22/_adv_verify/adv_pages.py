import re, io, sys
p = r"C:\users\derek\hunter-knotts\scratch\_s22\_adv_verify\vol_djvu.xml"
t = open(p, encoding="utf8", errors="replace").read()
# split into OBJECT blocks (one per page image)
blocks = re.split(r'<OBJECT', t)
print("blocks:", len(blocks)-1)
pages = []
for i, b in enumerate(blocks[1:]):
    # gather all word text
    words = re.findall(r'<WORD[^>]*>(.*?)</WORD>', b, re.S)
    txt = " ".join(words)
    m = re.search(r'usemap="([^"]+)"', b)
    pages.append((i, m.group(1) if m else "", txt))

for i, um, txt in pages:
    head = txt[:90].replace("\n", " ")
    has = "HUNT" in txt.upper()
    print("IDX %3d  map=%-14s hunter=%s | %s" % (i, um, has, head))
