import re, html, os

root = r"C:\users\derek\hunter-knotts"
p = os.path.join(root, "scratch", "_s22", "_adv_live_text.html")
raw = open(p, encoding="utf-8", errors="replace").read()

m = re.search(r"(?i)<title>(.*?)</title>", raw)
print("TITLE:", html.unescape(m.group(1)).strip() if m else None)

# masthead / date / page confirmations
for pat in [r"(?i)Indianapolis News[^<\n]{0,60}", r"(?i)Page\s*20", r"(?i)10 February 1900"]:
    hits = set(x.strip() for x in re.findall(pat, re.sub(r"(?s)<[^>]+>", " ", raw)))
    print("PAT", pat, "->", list(hits)[:6])

t = re.sub(r"(?is)<script.*?</script>", " ", raw)
t = re.sub(r"(?is)<style.*?</style>", " ", t)
t = re.sub(r"(?s)<[^>]+>", " ", t)
t = html.unescape(t)
t = re.sub(r"[ \t]+", " ", t)

print("HAS_GILMAN:", "Gilman" in t, "| count", t.count("Gilman"))
for mm in re.finditer(r"(?i)gilman", t):
    s = max(0, mm.start() - 900)
    e = min(len(t), mm.end() + 500)
    print("======== LIVE CONTEXT ========")
    print(t[s:e])

# character-level exactness around the key phrase
i = t.find("New encampment")
if i >= 0:
    print("======== RAW BYTES OF KEY SENTENCE ========")
    print(repr(t[i:i + 200]))

# how many distinct Gilman / Delaware mentions
print("Delaware count:", t.count("Delaware"))
