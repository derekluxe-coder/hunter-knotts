import re, html, subprocess

def grab(url, out):
    subprocess.run(["curl","-s","-L","-o",out,url], capture_output=True)
    return open(out, encoding="utf-8", errors="replace").read()

def text(raw):
    raw = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)
    return re.sub(r"[ \t]+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))

for path, tag in [("indexlist.aspx","ilist"), ("index.aspx","iidx"),
                  ("indexes.aspx","ixs"), ("listindexes.aspx","li")]:
    url = "https://digital.statelib.lib.in.us/legacy/" + path
    raw = grab(url, "scratch/_s22/_verif_%s.html" % tag)
    print("="*60)
    print(url, "len", len(raw))
    if "New Albany" in raw:
        t = text(raw)
        for line in t.splitlines():
            s = line.strip()
            if "New Albany" in s or "Floyd" in s:
                print("   HIT:", s[:300])
    else:
        print("   no 'New Albany' in body")
