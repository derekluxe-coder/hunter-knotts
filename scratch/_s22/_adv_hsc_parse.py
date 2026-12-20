import re, html, sys, os

p = sys.argv[1]
raw = open(p, encoding="utf-8", errors="replace").read()

t = re.sub(r"(?is)<script.*?</script>", " ", raw)
t = re.sub(r"(?is)<style.*?</style>", " ", t)
t = re.sub(r"(?s)<[^>]+>", " ", t)
t = html.unescape(t)
t = re.sub(r"[ \t]+", " ", t)
t = re.sub(r"\n\s*\n+", "\n", t)

m = re.search(r"(?i)(matching|of about|results?)[^\n]{0,160}", t)
print("HITLINE:", m.group(0).strip() if m else "none")

for mm in re.finditer(r"(?i)\b\d+\s*(?:-\s*\d+)?\s*of\s*(?:about\s*)?\d+", t):
    print("COUNT:", mm.group(0))

# print snippets
for mm in re.finditer(r"(?i)gilman", t):
    s = max(0, mm.start() - 260)
    e = min(len(t), mm.end() + 260)
    print("  ~~~~", t[s:e].replace("\n", " "))

print("----- first 1500 of stripped text -----")
print(t[:1500])
