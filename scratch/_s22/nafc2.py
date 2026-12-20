import sys, os, re, json, time, html, gzip
import urllib.request, urllib.parse, http.cookiejar

OUT = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
BASE = "https://nafclibrary.historyit.com"

cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))


def read(r):
    d = r.read()
    if r.headers.get("Content-Encoding") == "gzip":
        d = gzip.decompress(d)
    return d.decode("utf-8", "replace")


def req(url, data=None, ajax=False, referer=None):
    hdr = {"User-Agent": UA, "Accept-Encoding": "gzip",
           "Accept": "*/*" if ajax else "text/html,application/xhtml+xml,*/*"}
    if ajax:
        hdr["X-Requested-With"] = "XMLHttpRequest"
    if referer:
        hdr["Referer"] = referer
        hdr["Origin"] = BASE
    if data is not None:
        hdr["Content-Type"] = "application/x-www-form-urlencoded"
        data = urllib.parse.urlencode(data).encode()
    r = urllib.request.Request(url, data=data, headers=hdr)
    with op.open(r, timeout=120) as resp:
        return resp.getcode(), read(resp), resp.geturl()


def strip(h):
    t = re.sub(r"<script.*?</script>", " ", h, flags=re.S | re.I)
    t = re.sub(r"<style.*?</style>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", " | ", t)
    t = html.unescape(t)
    t = re.sub(r"[ \t\xa0]+", " ", t)
    t = re.sub(r"( \| )+", " | ", t)
    return t


if __name__ == "__main__":
    # 1. plain browse ajax
    for path in ["/search-interfaces/results/newspapers/0/3",
                 "/search-interfaces/results/newspapers/0/2"]:
        try:
            c, h, u = req(BASE + path, ajax=True, referer=BASE + "/public-sites/section/newspapers/publications")
            print("### GET", path, "->", c, len(h))
            open(os.path.join(OUT, "nafc_ajax_%s.txt" % path.replace("/", "_")), "w", encoding="utf-8").write(h)
            print(strip(h)[:1500])
        except Exception as e:
            print("ERR", path, repr(e))
        time.sleep(2)
