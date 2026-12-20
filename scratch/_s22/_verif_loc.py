import json, subprocess, time, re

UA = ("User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
      "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36")

def grab(url, out, tries=4):
    for i in range(tries):
        r = subprocess.run(["curl","-s","-L","--compressed","-H",UA,
                            "-o",out,"-w","%{http_code}",url],
                           capture_output=True, text=True)
        code = r.stdout.strip()
        raw = open(out, encoding="utf-8", errors="replace").read()
        if code == "200" and raw.lstrip().startswith(("{","[")):
            return code, raw
        print("   attempt %d -> HTTP %s (len %d), retrying" % (i+1, code, len(raw)))
        time.sleep(8 * (i + 1))
    return code, raw

# LOC newspaper TITLE directory for Indiana, looking for New Albany papers
url = ("https://www.loc.gov/collections/chronicling-america/"
       "?q=New+Albany+Indiana&fo=json&c=50&at=results")
code, raw = grab(url, "scratch/_s22/_verif_loc_titles.json")
print("LOC HTTP", code, "len", len(raw))
if raw.lstrip().startswith("{"):
    j = json.loads(raw)
    res = j.get("results", j.get("content", {}).get("results", []))
    print("results:", len(res))
    seen = set()
    for r in res:
        t = str(r.get("title", ""))
        d = str(r.get("date", ""))
        if "Albany" in t and "IN" in str(r.get("location_state", "")) or "Albany" in t:
            k = (t,)
            if k not in seen:
                seen.add(k)
                print("  TITLE:", t[:120], "| date", d[:20],
                      "| state", r.get("location_state"))
else:
    print("NON-JSON body head:", raw[:200])
