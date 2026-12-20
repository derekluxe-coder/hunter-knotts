import re, os, html, sys
OUT = os.path.dirname(os.path.abspath(__file__))
fn = os.path.join(OUT, sys.argv[1])
s = open(fn, encoding="utf-8", errors="replace").read()
txt = html.unescape(re.sub(r"<script.*?</script>", " ", s, flags=re.S | re.I))
txt = re.sub(r"<style.*?</style>", " ", txt, flags=re.S | re.I)
txt = re.sub(r"<[^>]+>", "\n", txt)
lines = [re.sub(r"\s+", " ", l).strip() for l in txt.splitlines()]
lines = [l for l in lines if l]
# find area around 'result'
for i, l in enumerate(lines):
    if re.search(r"(matching|no results|results? (for|found)|Search results|did not match|Displaying)", l, re.I):
        print(i, "|", l[:300])
print("=== first 120 non-empty lines ===")
for l in lines[:120]:
    print("  ", l[:200])
