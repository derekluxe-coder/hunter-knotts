import re, sys

P = "scratch/_s22/invitals/wpa_djvu.xml"
raw = open(P, encoding="utf-8", errors="replace").read()

# split on OBJECT tags = one per scanned page
parts = re.split(r"(?i)<OBJECT\b", raw)
print("OBJECT blocks (pages):", len(parts) - 1)

pages = []
for i, p in enumerate(parts[1:]):
    words = re.findall(r"<WORD[^>]*>([^<]*)</WORD>", p)
    pages.append(" ".join(words))

terms = sys.argv[1:] or ["Felinda", "Stephens Felinda"]
for t in terms:
    print("=" * 90)
    print("TERM: %r" % t)
    for n, txt in enumerate(pages):
        if t.lower() in txt.lower():
            j = txt.lower().find(t.lower())
            print("  PAGE(leaf) index %d  (0-based)" % n)
            print("     ...%s..." % txt[max(0, j - 300):j + 300])
