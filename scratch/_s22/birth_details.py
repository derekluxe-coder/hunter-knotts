import os, sys, re, json, time
sys.path.insert(0, os.path.join("scratch", "_s22"))
import requests
from wv2 import BASE, HDRS, OUT, strip, save

s = requests.Session()
H = json.load(open(os.path.join(OUT, "harvest.json"), encoding="utf-8"))

targets = []
for key in ("b_stephens_ohio", "b_stevens_ohio"):
    for row in H[key]["rows"]:
        cells = row["cells"]
        # cells: [idx, name, year, county, size]
        yr = cells[2] if len(cells) > 2 else ""
        m = re.search(r"(18\d\d)", yr)
        if m and 1853 <= int(m.group(1)) <= 1880:
            targets.append((key, row["id"], cells))

print("in-range targets:", len(targets))
out = []
for key, rid, cells in targets:
    url = BASE + "va_bcdetail.aspx?Id=" + rid
    try:
        r = s.get(url, headers=HDRS, timeout=60)
    except Exception as e:
        print(rid, "ERR", e); continue
    f = {}
    for rm in re.finditer(r"<tr[^>]*>(.*?)</tr>", r.text, re.S | re.I):
        cc = [strip(c.group(1)) for c in
              re.finditer(r"<t[dh][^>]*>(.*?)</t[dh]>", rm.group(1), re.S | re.I)]
        if len(cc) >= 2 and cc[0].endswith(":"):
            f[cc[0][:-1]] = cc[1]
        elif len(cc) == 1 and cc[0].endswith(":"):
            f[cc[0][:-1]] = ""
    parents = {k: v for k, v in f.items() if
               any(w in k for w in ("Mother", "Father", "Grand")) and v}
    rec = {"id": rid, "name": f.get("Name", ""), "date": f.get("Birth Date", ""),
           "place": f.get("Birth Place", ""), "sex": f.get("Sex", ""),
           "parents": parents, "url": url}
    out.append(rec)
    flag = "  <<< PARENTS" if parents else ""
    print("%-9s %-28s %-12s %-8s %s%s" % (rid, rec["name"][:28], rec["date"],
                                          rec["place"], parents if parents else "(parent fields empty)", flag))
    time.sleep(0.8)

with open(os.path.join(OUT, "birth_details.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, indent=1)
withp = [r for r in out if r["parents"]]
print("\nTOTAL %d checked; %d had ANY parent field populated" % (len(out), len(withp)))
