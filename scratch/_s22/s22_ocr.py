"""Fetch LOC Chronicling America page OCR full text and show context around a term.

python scratch/_s22/s22_ocr.py <resource_url> <term> [saveslug]
"""
import sys, json, re, os, time, urllib.request, urllib.parse

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124.0 Safari/537.36"


def fetch(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=180) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:
            if i == tries - 1:
                return "ERROR: %s" % e
            time.sleep(5)


def page_text(resource_url):
    u = resource_url.replace("http://", "https://")
    u = u + ("&" if "?" in u else "?") + "fo=json"
    t = fetch(u)
    if t.startswith("ERROR"):
        return None, t
    try:
        d = json.loads(t)
    except Exception as e:
        return None, "json fail %s" % e
    ft = (d.get("resource") or {}).get("fulltext_file") or d.get("fulltext_service")
    if not ft:
        return None, "no fulltext_file in json"
    raw = fetch(ft)
    if raw.startswith("ERROR"):
        return None, raw
    try:
        j = json.loads(raw)
        for k, v in j.items():
            if isinstance(v, dict) and "full_text" in v:
                return v["full_text"], ft
    except Exception:
        pass
    return raw, ft


def main():
    url = sys.argv[1]
    term = sys.argv[2] if len(sys.argv) > 2 else None
    slug = sys.argv[3] if len(sys.argv) > 3 else None
    txt, src = page_text(url)
    print("RESOURCE: %s" % url)
    print("FULLTEXT_SRC: %s" % src)
    if not txt:
        print("FAILED")
        return
    print("CHARS: %d" % len(txt))
    if slug:
        os.makedirs("scratch/_s22/inobits", exist_ok=True)
        fn = "scratch/_s22/inobits/%s.txt" % slug
        open(fn, "w", encoding="utf-8").write(txt)
        print("SAVED: %s" % os.path.abspath(fn))
    if term:
        flat = txt
        found = 0
        for m in re.finditer(re.escape(term), flat, re.I):
            found += 1
            a = max(0, m.start() - 700)
            b = min(len(flat), m.end() + 900)
            print("--- OCCURRENCE %d (char %d) ---" % (found, m.start()))
            print(flat[a:b])
        if not found:
            print("TERM %r NOT PRESENT in this page's OCR" % term)


if __name__ == "__main__":
    main()
