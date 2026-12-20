import re, sys, io, os, html

root = r"C:\users\derek\hunter-knotts"
live = os.path.join(root, "scratch", "_s22", "_verify_INN19000210_p20.html")
local_html = os.path.join(root, "scratch", "_s22", "inobits", "INN19000210_p20_text.html")
local_txt = os.path.join(root, "scratch", "_s22", "inobits", "INN19000210_p20_text.plain.txt")

def strip(h):
    h = re.sub(r"(?is)<script.*?</script>", " ", h)
    h = re.sub(r"(?is)<style.*?</style>", " ", h)
    h = re.sub(r"(?s)<[^>]+>", " ", h)
    h = html.unescape(h)
    h = re.sub(r"[ \t\r\f\v]+", " ", h)
    h = re.sub(r"\n\s*\n+", "\n", h)
    return h

for label, p in [("LIVE", live), ("LOCAL_HTML", local_html), ("LOCAL_TXT", local_txt)]:
    if not os.path.exists(p):
        print(label, "MISSING", p)
        continue
    raw = open(p, "rb").read()
    print("=" * 70)
    print(label, p, "bytes=", len(raw))
    t = raw.decode("utf-8", "replace")
    if p.endswith(".html"):
        t = strip(t)
    # find title-ish
    m = re.search(r"(?i)<title>(.*?)</title>", raw.decode("utf-8","replace"))
    if m:
        print("TITLE:", m.group(1).strip()[:200])
    for kw in ["Gilman", "GILMAN", "gilman", "Delaware", "encampment", "Encampment", "Fulton", "Richmond", "Odd Fellow", "I. O. O. F"]:
        idxs = [mm.start() for mm in re.finditer(re.escape(kw), t)]
        if idxs:
            print("  KW", repr(kw), "count", len(idxs))
    # dump all Gilman contexts
    for mm in re.finditer(r"(?i)gilman", t):
        s = max(0, mm.start() - 400)
        e = min(len(t), mm.end() + 400)
        print("---- GILMAN CONTEXT ----")
        print(repr(t[s:e]))
