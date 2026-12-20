import re, os, requests, urllib3
urllib3.disable_warnings()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"}
S = requests.Session(); S.headers.update(UA); S.verify = False
OUT = "scratch/_s22/jess"
u = "https://archive.org/download/jessaminecountyk17991826slsn/jessaminecountyk17991826slsn_djvu.xml"
p = os.path.join(OUT, "ia_djvu.xml")
if not os.path.exists(p):
    r = S.get(u, timeout=300)
    open(p, "wb").write(r.content)
    print("downloaded", r.status_code, len(r.content))
x = open(p, encoding="utf-8", errors="replace").read()
objs = re.findall(r'<OBJECT\b.*?</OBJECT>', x, re.S)
print("OBJECT pages:", len(objs))
for i, o in enumerate(objs):
    words = re.findall(r'<WORD[^>]*>([^<]*)</WORD>', o)
    txt = " ".join(words)
    if re.search(r'A-304|A-345|A-347', txt):
        mfile = re.search(r'value="([^"]*\.(?:djvu|jp2|tif))"', o)
        print("=" * 70)
        print("OBJECT idx %d (0-based leaf)" % i, mfile.group(1) if mfile else "")
        for m in re.finditer(r'.{0,300}(A-304|A-345|A-347).{0,420}', txt):
            print("   ...", m.group(0))
