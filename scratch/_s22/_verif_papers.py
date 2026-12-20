import json, subprocess, urllib.parse, re, html

def grab(url, out, hdr=None):
    cmd = ["curl","-s","-L","-o",out,"-w","%{http_code}"]
    if hdr: cmd += ["-H", hdr]
    cmd.append(url)
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.stdout.strip(), open(out, encoding="utf-8", errors="replace").read()

# --- 1. LOC Chronicling America: is the New Albany Ledger Standard digitized? ---
u = "https://www.loc.gov/collections/chronicling-america/?q=%22New+Albany%22&fa=location_state%3Aindiana&fo=json&c=100"
code, raw = grab(u, "scratch/_s22/_verif_loc_na.json")
print("LOC newspapers search HTTP", code, "len", len(raw))
try:
    j = json.loads(raw)
    titles = set()
    for r in j.get("results", []):
        t = r.get("title","")
        if "Albany" in str(t):
            titles.add(str(t))
    print("LOC titles containing 'Albany':")
    for t in sorted(titles): print("   ", t)
except Exception as e:
    print("LOC parse fail:", e, raw[:300])

# --- 2. Hoosier State Chronicles: search for Ledger Standard / New Albany ---
q = ("https://newspapers.library.in.gov/?a=q&hs=1&r=1&results=1"
     "&txq=%22Ledger+Standard%22&dafdq=&dafmq=&dafyq=1875&datdq=&datmq=&datyq=1875"
     "&puq=&txf=txIN&ssnip=txt&e=-------en-20--1--txt-txIN----------")
code, raw = grab(q, "scratch/_s22/_verif_hsc.html")
print("\nHSC search HTTP", code, "len", len(raw))
t = re.sub(r"<[^>]+>"," ", raw)
t = re.sub(r"\s+"," ", html.unescape(t))
m = re.search(r"(\d[\d,]*)\s+(?:matching|results|articles)", t, re.I)
print("HSC count hint:", m.group(0) if m else "none")
print("HSC mentions 'New Albany':", t.count("New Albany"))
for kw in ["Ledger Standard","New Albany Ledger"]:
    print("  contains %r:" % kw, kw in t)

# --- 3. HSC list of titles: does it hold any New Albany paper? ---
code, raw = grab("https://newspapers.library.in.gov/?a=cl&cl=CL1&sp=&e=-------en-20--1--txt-txIN----------",
                 "scratch/_s22/_verif_hsc_titles.html")
print("\nHSC titles page HTTP", code, "len", len(raw))
t2 = re.sub(r"\s+"," ", html.unescape(re.sub(r"<[^>]+>"," ", raw)))
idx = [m.start() for m in re.finditer("New Albany", t2)]
print("HSC titles page 'New Albany' hits:", len(idx))
for i in idx[:10]:
    print("   ...", t2[max(0,i-90):i+90])
