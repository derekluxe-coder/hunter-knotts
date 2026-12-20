"""Standing dig, slot 128/129: FamilySearch FULL-TEXT search for a Madison Co. KY
guardian appointment naming Thomas Hunter.

Human-paced by construction: one query at a time, long settle, long gap.
Read-only. Nothing is written to record/ from here.
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), "tools"))
import browser_worker as bw  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
BASE = "https://www.familysearch.org/en/search/full-text/results?q.text="


def one(label, phrase, gap=9.0):
    import urllib.parse
    url = BASE + urllib.parse.quote(phrase)
    bw.navigate(url, wait=6.0)
    # full-text results render client-side; let the DOM settle
    for _ in range(14):
        t = bw.read_text("body", limit=40000)["text"]
        if "result" in t.lower() or "no results" in t.lower():
            break
        time.sleep(2.0)
    t = bw.read_text("body", limit=40000)["text"]
    path = os.path.join(OUT, "ft_%s.txt" % label)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("PHRASE: %s\nURL: %s\n\n%s" % (phrase, url, t))
    head = t[:1500]
    print("=" * 70)
    print("[%s] %s" % (label, phrase))
    print(head)
    time.sleep(gap)
    return t


if __name__ == "__main__":
    st = bw.status()
    print("browser:", json.dumps(st)[:300])
    which = bw.connect_to("familysearch.org/en/search/full-text")
    print("connected to:", which)
    probe = bw.read_text("body", limit=3000)["text"]
    print("--- current tab text (login check) ---")
    print(probe[:1200])
