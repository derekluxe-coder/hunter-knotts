import html, os, re, sys, time, urllib.parse, urllib.request

OUT = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36"
B = "https://newspapers.library.in.gov/"


def q(txq, y1, y2, tag):
    p = ("?a=q&hs=1&r=1&results=1&txq=%s&dafdq=&dafmq=&dafyq=%s&datdq=&datmq=&datyq=%s"
         "&puq=&txf=txIN&ssnip=txt&e=-------en-20--1--txt-txIN----------" %
         (urllib.parse.quote(txq), y1, y2))
    url = B + p
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=90) as r:
            t = r.read().decode("utf-8", "replace")
    except Exception as e:
        print("### %-42s ERROR %r" % (tag, e)); print("    " + url); return
    open(os.path.join(OUT, "hsc_%s.html" % tag), "w", encoding="utf-8").write(t)
    x = html.unescape(re.sub(r"(?s)<[^>]+>", "\n", re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", t)))
    x = re.sub(r"[ \t]+", " ", x); x = re.sub(r"\n\s*\n+", "\n", x)
    m = re.search(r"([\d,]+)\s+(?:matching )?(?:articles|results|items)", x, re.I)
    tot = re.search(r"of\s+about\s+([\d,]+)", x, re.I)
    print("### %-42s  count=%s" % (tag, (m.group(1) if m else (tot.group(1) if tot else "?"))))
    print("    " + url)
    i = x.lower().find("displaying")
    seg = x[i:i + 2200] if i != -1 else x[:2000]
    print("\n".join("      " + l.strip() for l in seg.split("\n") if l.strip())[:2600])
    print()
    time.sleep(2)


q('"Eli Hatton"', 1919, 1919, "elihatton_1919")
q('Hatton Alexandria', 1919, 1919, "hatton_alex_1919")
q('"Eli Hatton"', 1900, 1930, "elihatton_1900_1930")
