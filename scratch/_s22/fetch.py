import sys, time, urllib.request, urllib.error, gzip, io

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) genealogy-research-scout/1.0"

def get(url, out=None, tries=4, timeout=120):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={
                "User-Agent": UA,
                "Accept": "*/*",
                "Accept-Encoding": "gzip",
            })
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = r.read()
                if r.headers.get("Content-Encoding") == "gzip":
                    data = gzip.decompress(data)
                code = r.getcode()
            if out:
                open(out, "wb").write(data)
            return code, data
        except Exception as e:
            last = e
            sys.stderr.write("attempt %d failed: %r\n" % (i + 1, e))
            time.sleep(3 + 3 * i)
    raise last

if __name__ == "__main__":
    url = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else None
    code, data = get(url, out)
    print("HTTP", code, "bytes", len(data))
    if not out:
        sys.stdout.write(data.decode("utf-8", "replace")[:4000])
