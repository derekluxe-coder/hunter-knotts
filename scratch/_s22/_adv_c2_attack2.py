import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nafc5

OUT = os.path.dirname(os.path.abspath(__file__))
B = {"ps": 200, "pg": 0, "ip": 1, "op[q]": "and", "ob": "date", "o": "asc"}
W = {"q[sf3][operator]": "within"}


def pid_dump(tag, params):
    url, code, js = nafc5.g(params)
    open(os.path.join(OUT, "_adv_c2_%s.json" % tag), "w", encoding="utf-8").write(js)
    d = json.loads(js)
    print("=" * 78)
    print("TAG:", tag, "HTTP:", code, "TOTAL:", d.get("totalResults"))
    print("URL:", url)
    for r in d.get("results", []):
        md = r.get("metadata", {})
        pm = []
        for e in md.get("people_mentioned", []):
            v = e.get("value")
            v = v if isinstance(v, list) else [v]
            for x in v:
                if isinstance(x, dict):
                    pm.append("%s(id=%s)" % (x.get("name"), x.get("id")))
        notes = "; ".join("%s=%s" % (e.get("fieldName"), e.get("value")) for e in md.get("notes", []))
        summ = ""
        for e in md.get("description", []) + md.get("summary", []):
            summ = str(e.get("value"))
        print("  id=%s | %s | %s | %s" % (r.get("id"), r.get("date"), r.get("title"), notes))
        print("      PERSONS:", ", ".join(pm))
        if summ:
            print("      SUMMARY:", summ[:400])
    time.sleep(2)
    return d


# 1. everything indexed on 22 Jul 1889 - with person IDs
pid_dump("G_all_1889_07_22", dict(B, **W, **{"q[sf3][start]": "1889-07-22", "q[sf3][end]": "1889-07-22"}))

# 2. every item tagged with the EXACT person "Moore, Harriet" pid 763558 - use exact-ish phrase
pid_dump("H_moore_harriet_1885_1895", dict(B, **W, **{"q[sf6]": "Moore, Harriet",
                                                      "q[sf3][start]": "1885-01-01", "q[sf3][end]": "1895-12-31"}))

# 3. does the exact summary string "27 years, consumption" exist anywhere?
pid_dump("I_kw_27yrs_consumption", dict(B, **{"q[sf4]": "\"27 years, consumption\""}))

# 4. Obituary index for Moore across 1889 (is there an obit for Harriet Moore at all?)
pid_dump("J_obits_1889_moore", dict(B, **W, **{"q[sf2]": "Obituaries", "q[sf6]": "Moore",
                                               "q[sf3][start]": "1889-01-01", "q[sf3][end]": "1889-12-31"}))
