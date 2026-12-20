import re
p = r"C:\users\derek\hunter-knotts\scratch\_s22\_adv_verify\vol_djvu.xml"
t = open(p, encoding="utf8", errors="replace").read()
blocks = re.split(r'<OBJECT', t)
for i, b in enumerate(blocks[1:]):
    words = re.findall(r'<WORD[^>]*>(.*?)</WORD>', b, re.S)
    txt = " ".join(words)
    m = re.search(r'usemap="([^"]+)"', b)
    name = m.group(1) if m else ""
    for key in ["Hunter,", "Hunter ,", "EA3LEy", "EASLEY", "Easley"]:
        if key in txt:
            j = txt.find(key)
            print("IDX", i, name, "KEY", key)
            print("   ...", txt[max(0,j-120):j+200].replace("\n"," "))
            print()
