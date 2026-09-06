# rb_urls.py <outname> <url> [<outname> <url> ...]
# Night 2 (6 Sep 2026): navigate the RESEARCH browser to each full Ancestry image-viewer URL
# and capture it at native resolution with the anc_capture tile routine.
#   python rb_urls.py knotts_1900 https://www.ancestry.com/imageviewer/collections/7602/images/4118637_00405
# -> scratch/knotts_1900.jpg
import sys, time, json, os
sys.path.insert(0, r"C:\Users\derek\hunter-knotts\tools")
sys.path.insert(0, r"C:\Users\derek\hunter-knotts\scratch")
import browser_worker as bw
import anc_capture as AC
args = sys.argv[1:]
pairs = [(args[i], args[i+1]) for i in range(0, len(args)-1, 2)]
st = bw.status()
if not (isinstance(st, dict) and st.get("up")):
    print("start:", bw.start()); time.sleep(8)
for name, url in pairs:
    if "?" not in url:
        url = url + "?usePUB=true"
    print(f"=== {name}: {url}")
    bw.navigate(url, wait=8.0)
    for i in range(20):
        time.sleep(2)
        u = AC.perf_urls() or {}
        if u.get("json"):
            break
    AC.OUT = name
    sys.argv = ["anc_capture.py", AC.OUT]
    try:
        AC.main()
    except Exception as e:
        print("CAPTURE ERROR", name, repr(e)[:200])
print("=== batch done")
