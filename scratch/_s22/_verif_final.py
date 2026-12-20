import os, hashlib, re, html, subprocess, urllib.parse, time

p = "scratch/_s22/nb1875/isl_moore_all.txt"
b = open(p, "rb").read()
print("LOCAL FILE:", os.path.abspath(p))
print("  bytes:", len(b), " sha256:", hashlib.sha256(b).hexdigest()[:24])
txt = b.decode("utf-8", errors="strict")
lines = txt.splitlines()
print("  decodes as UTF-8 strictly: YES")
print("  lines:", len(lines))
print("  header line 1:", lines[0])
print("  header line 2:", lines[1])
print("  header line 3:", lines[2])
print("  CLAIMED ROW (line 130):", lines[129])

BASE = "https://digital.statelib.lib.in.us/legacy/search.aspx"
def q(search, tag):
    u = BASE + "?" + urllib.parse.urlencode(
        {"index":4,"search":search,"results":1,"limit":100,"page":1})
    o = "scratch/_s22/_verif_%s.html" % tag
    subprocess.run(["curl","-s","-o",o,u], capture_output=True)
    raw = open(o, encoding="utf-8", errors="replace").read()
    out = []
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", raw, re.S|re.I):
        c = re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S|re.I)
        t = [re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>","",x))).strip() for x in c]
        if len(t)==4 and t[0]!="Subject" and not t[0].isdigit():
            out.append(t)
    return out

for s, tag in [("Moore James W New Albany","jw"),
               ("Moore Jas New Albany","jas"),
               ("Moore 1875 New Albany","m1875")]:
    print("\n=== query: %r ===" % s)
    for t in q(s, tag):
        print("   ", " | ".join(t))
    time.sleep(1)
