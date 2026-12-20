import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nafc5

OUT = os.path.dirname(os.path.abspath(__file__))


def val(e):
    v = e.get("value")
    if isinstance(v, list):
        return "; ".join(x.get("name", "") for x in v if isinstance(x, dict))
    if isinstance(v, dict):
        return v.get("name", "")
    return v


def run(tag, params, limit=60):
    url, code, js = nafc5.g(params)
    d = json.loads(js)
    print("=" * 76)
    print("TAG:", tag, "  HTTP", code)
    print("URL:", url)
    print("TOTAL:", d.get("totalResults"))
    for r in d.get("results", [])[:limit]:
        md = r.get("metadata", {})
        g = lambda k: "; ".join(str(val(e)) for e in md.get(k, []))
        print("  - %s | %s | %s | p%s c%s | P: %s | S: %s" % (
            r.get("date"), r.get("title"), g("publisher"),
            "; ".join(str(e.get("value")) for e in md.get("notes", []) if e.get("fieldName") == "Page"),
            "; ".join(str(e.get("value")) for e in md.get("notes", []) if e.get("fieldName") == "Column"),
            g("people_mentioned"), g("description")[:200]))
    time.sleep(2)


B = {"ps": 60, "pg": 0, "ip": 1, "op[q]": "and", "ob": "date", "o": "asc"}
for name in ["Felinda", "Filinda", "Phelinda", "Felindia", "Malinda", "Belinda"]:
    run("person_" + name, dict(B, **{"q[sf6]": name}))
run("person_Stephens_Mrs", dict(B, **{"q[sf6]": "Stephens, Mrs"}))
run("desc_Felinda_any", dict(B, **{"q[sf4]": "Felinda"}))
run("q_free_felinda", dict(B, **{"q": "Felinda"}))
run("q_free_filinda", dict(B, **{"q": "Filinda"}))
