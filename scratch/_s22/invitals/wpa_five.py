import re, sys

raw = open("scratch/_s22/invitals/wpa_djvu.xml", encoding="utf-8", errors="replace").read()
parts = re.split(r"(?i)<OBJECT\b", raw)
pages = []
for p in parts[1:]:
    words = re.findall(r"<WORD[^>]*>([^<]*)</WORD>", p)
    pages.append(" ".join(words))
print("pages:", len(pages))

GROUPS = {
    "Hutson/Hudson (Enos d.1906)": ["Hutson", "Hudson", "Hutsen", "Butson"],
    "Garner (Malvina d.1906)": ["Garner", "Gamer", "Garaer"],
    "Hatton (Eli d.1919)": ["Hatton", "Hatten", "Haton"],
    "McDermott (Myra d.1926 - out of range)": ["McDermott", "Mcdermott", "MoDermott", "Dermott"],
    "Ray (Mattie d.1933 - out of range)": ["Ray Mattie", "Ray Martha", "Rea Martha"],
}
for label, terms in GROUPS.items():
    print("=" * 92)
    print("GROUP: %s" % label)
    found = 0
    for t in terms:
        rx = re.compile(re.escape(t), re.I)
        for n, txt in enumerate(pages):
            for m in rx.finditer(txt):
                j = m.start()
                found += 1
                if found <= 40:
                    print("  leaf %-4d [%s] ...%s..." % (n, t, txt[max(0, j - 90):j + 130]))
    print("  total hits: %d" % found)
