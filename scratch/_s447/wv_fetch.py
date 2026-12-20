"""Fetch a WV VRR record image: detail page -> its viewer link -> the <img> src -> the JPG.
Retries 503s with backoff, tries https then http, and accepts the file ONLY if PIL decodes it.
usage: python scratch/_s447/wv_fetch.py <Id> <Type: Marriage|Birth|Death> <out.jpg>"""
import html, io, re, sys, time
from urllib.parse import urljoin
import requests
from PIL import Image

BASE = "https://archive.wvculture.org/vrr/"
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) research/genealogy"}
DETAIL = {"Marriage": "va_mcdetail.aspx", "Birth": "va_bcdetail.aspx", "Death": "va_dcdetail.aspx"}

def get(s, url, tries=6):
    for i in range(tries):
        r = s.get(url, headers=H, timeout=90)
        if r.status_code == 200:
            return r
        print("  %s -> HTTP %d (try %d)" % (url, r.status_code, i + 1))
        time.sleep(4 * (i + 1))
    return r

def main(rid, typ, out):
    s = requests.Session()
    d = get(s, BASE + DETAIL[typ] + "?Id=" + rid)
    print("detail:", d.url, d.status_code, len(d.text), "chars")
    # every link and img on the detail page, as the page itself gives them
    hrefs = re.findall(r'(?:href|src)\s*=\s*["\']([^"\']+)["\']', d.text, re.I)
    view = [h for h in hrefs if "view" in h.lower()]
    print("detail links mentioning 'view':", view)
    # the page writes its link with an HTML entity (&amp;); decode it before requesting
    vurl = urljoin(d.url, html.unescape(view[0])) if view else BASE + "va_view.aspx?Id=%s&Type=%s" % (rid, typ)
    v = get(s, vurl)
    print("viewer:", v.url, v.status_code)
    imgs = re.findall(r'<img[^>]+src\s*=\s*["\']([^"\']+)["\']', v.text, re.I)
    print("viewer <img> srcs:", imgs)
    # the viewer may carry the JPG outside an <img> tag (a link or a script string)
    anyjpg = re.findall(r'(https?://[^"\'\s<>]+?\.jpe?g)', v.text, re.I)
    print("viewer JPG URLs anywhere in the HTML:", anyjpg)
    cands = [urljoin(v.url, html.unescape(u)) for u in imgs + anyjpg if re.search(r'\.jpe?g', u, re.I)]
    if not cands:
        sys.exit("NO JPG <img> ON THE VIEWER PAGE")
    src = cands[0]
    variants = [src.replace("http://", "https://"), src.replace("https://", "http://")]
    for u in dict.fromkeys(variants):
        r = get(s, u)
        ctype = r.headers.get("Content-Type", "")
        print("image try:", u, r.status_code, ctype, len(r.content), "bytes")
        try:
            im = Image.open(io.BytesIO(r.content)); im.load()
        except Exception as e:
            print("  not an image:", repr(r.content[:120]))
            continue
        open(out, "wb").write(r.content)
        print("SAVED", out, im.size, im.mode, len(r.content), "bytes, from", u)
        return
    sys.exit("FAILED: no variant returned a decodable image")

if __name__ == "__main__":
    main(*sys.argv[1:4])
