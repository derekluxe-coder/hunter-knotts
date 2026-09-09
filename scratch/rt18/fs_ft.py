# -*- coding: utf-8 -*-
"""fs_ft.py - FamilySearch FULL-TEXT search in the research browser (RT0018, 8 Sep 2026).
Queries are built and URL-encoded HERE, not in a .cmd: cmd.exe eats % signs, which turned
%22 into 22 and produced a malformed query on the first attempt.

  python fs_ft.py "heirs of Samuel Hunter" [state] [county]
Prints the result body text. Nothing is captured or written to record/.
"""
import sys, time, json, urllib.parse
sys.path.insert(0, r"C:\Users\derek\hunter-knotts\tools")
import browser_worker as bw

def run(q, state="Kentucky", county=None, quoted=True, wait=30):
    text = '"%s"' % q if quoted else q
    params = {"q.text": text, "f.recordCountry": "United States", "f.recordState": state}
    if county:
        params["f.recordCounty"] = county
    url = "https://www.familysearch.org/search/full-text/results?" + urllib.parse.urlencode(params)
    print("=" * 70)
    print("QUERY:", text, "| state:", state, "| county:", county)
    print("URL:", url)
    bw.navigate(url, wait=8.0)
    body = ""
    for _ in range(int(wait / 3)):
        time.sleep(3)
        body = str(bw.read_text("body", 12000) or "")
        low = body.lower()
        if "results" in low and ("view" in low or "image" in low):
            if "something went wrong" not in low:
                break
        if "no results" in low or "0 results" in low:
            break
    print("TITLE:", bw.evaluate("document.title"))
    print("--- body ---")
    print(body[:6000].replace("\n\n", "\n"))

if __name__ == "__main__":
    q = sys.argv[1]
    st = sys.argv[2] if len(sys.argv) > 2 else "Kentucky"
    co = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != "-" else None
    run(q, st, co)
