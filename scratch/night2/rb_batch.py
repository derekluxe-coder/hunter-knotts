# rb_batch.py <collection> <mediabase> <outprefix> <img> [<img> ...]
# Night 2 (6 Sep 2026): navigate the RESEARCH browser to each Ancestry image of a browse volume
# and capture it at native resolution with the anc_capture tile routine, one after another.
#   python rb_batch.py 9066 007646920 madison_ob_EG 2 3 4
# -> scratch/madison_ob_EG_img002.jpg ...   Each image: navigate, wait for the viewer, capture.
import sys, time, json, os, importlib
sys.path.insert(0, r"C:\Users\derek\hunter-knotts\tools")
sys.path.insert(0, r"C:\Users\derek\hunter-knotts\scratch")
import browser_worker as bw
import anc_capture as AC
coll, media, prefix = sys.argv[1], sys.argv[2], sys.argv[3]
imgs = [int(x) for x in sys.argv[4:]]
st = bw.status()
if not (isinstance(st, dict) and st.get("up")):
    print("start:", bw.start()); time.sleep(8)
for n in imgs:
    url = f"https://www.ancestry.com/imageviewer/collections/{coll}/images/{media}_{n:05d}?usePUB=true"
    print(f"=== image {n}: {url}")
    bw.navigate(url, wait=8.0)
    # wait until the viewer has requested tiles (descriptor present), up to 40 s
    for i in range(20):
        time.sleep(2)
        u = AC.perf_urls() or {}
        if u.get("json"):
            break
    AC.OUT = f"{prefix}_img{n:03d}"
    sys.argv = ["anc_capture.py", AC.OUT]
    try:
        AC.main()
    except Exception as e:
        print("CAPTURE ERROR", n, repr(e)[:200])
print("=== batch done")
