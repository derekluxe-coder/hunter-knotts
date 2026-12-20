import os, re, json, requests, urllib3
urllib3.disable_warnings()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"}
S = requests.Session(); S.headers.update(UA); S.verify = False
OUT = "scratch/_s22/jess"
os.makedirs(OUT, exist_ok=True)

def show(tag, url, params=None, maxlen=1200):
    try:
        r = S.get(url, params=params, timeout=120)
        ct = r.headers.get("content-type", "")
        print("=" * 72)
        print(tag, "HTTP", r.status_code, ct, "len", len(r.text))
        print("final:", r.url)
        t = r.text
        open(os.path.join(OUT, "probe_%s.txt" % tag), "w", encoding="utf-8", errors="replace").write(t)
        if "json" in ct:
            print(t[:maxlen])
        else:
            s = re.sub(r"(?is)<(script|style).*?</\1>", " ", t)
            s = re.sub(r"(?s)<[^>]+>", " ", s)
            print(" ".join(s.split())[:maxlen])
        return r
    except Exception as e:
        print("=" * 72); print(tag, "ERROR", repr(e)[:250]); return None

# HathiTrust full-text search
show("hathi_idx_estates",
     "https://babel.hathitrust.org/cgi/ls",
     {"q1": '"Jessamine County" "index to estates"', "anyall1": "phrase", "a": "srchls", "athtype": "all", "lmt": "ft"})
show("hathi_catalog_jess",
     "https://catalog.hathitrust.org/Search/Home",
     {"lookfor": "Jessamine County Kentucky wills", "type": "all"})

# Kentucky Digital Library
show("kdl_home", "https://kdl.kyvl.org/")
show("kdl_search", "https://kdl.kyvl.org/catalog", {"q": "Jessamine estates"})

# KDLA (Ky Dept for Libraries & Archives) county records catalogue
show("kdla_jess", "https://kdla.ky.gov/researchers/Pages/countyrecords.aspx")
