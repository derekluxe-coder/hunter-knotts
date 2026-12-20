"""Strip a Veridian dliv=none text page to plain OCR and show context around a term."""
import sys, re, html, os


def plain(path):
    p = open(path, encoding="utf-8", errors="replace").read()
    # isolate the text pane if present
    m = re.search(r'(<div[^>]*(?:id|class)="[^"]*(?:documenttext|textpane|pagetext)[^"]*"[^>]*>.*)',
                  p, re.S)
    seg = m.group(1) if m else p
    seg = re.sub(r"<script.*?</script>", " ", seg, flags=re.S | re.I)
    seg = re.sub(r"<style.*?</style>", " ", seg, flags=re.S | re.I)
    seg = re.sub(r"<br\s*/?>", "\n", seg, flags=re.I)
    seg = re.sub(r"</(p|div|h\d|li)>", "\n", seg, flags=re.I)
    seg = re.sub(r"<[^>]+>", " ", seg)
    seg = html.unescape(seg)
    seg = re.sub(r"[ \t]+", " ", seg)
    seg = re.sub(r"\n[ \t]*\n+", "\n", seg)
    return seg.strip()


if __name__ == "__main__":
    path = sys.argv[1]
    term = sys.argv[2] if len(sys.argv) > 2 else None
    before = int(sys.argv[3]) if len(sys.argv) > 3 else 1200
    after = int(sys.argv[4]) if len(sys.argv) > 4 else 2500
    t = plain(path)
    out = os.path.splitext(path)[0] + ".plain.txt"
    open(out, "w", encoding="utf-8").write(t)
    print("PLAIN_SAVED: %s (%d chars)" % (os.path.abspath(out), len(t)))
    if term:
        n = 0
        for m in re.finditer(re.escape(term), t, re.I):
            n += 1
            print("--- OCCURRENCE %d ---" % n)
            print(t[max(0, m.start() - before): m.end() + after])
            print()
        if not n:
            print("TERM %r not present" % term)
