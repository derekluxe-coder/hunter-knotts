# rb_nav.py <url> [wait_s] - open a URL in the RESEARCH browser (tools/browser-profile, CDP 9333),
# starting it if needed; prints status, title and the first 400 chars of body text. Night 2, 6 Sep 2026.
import sys, time, json
sys.path.insert(0, r"C:\Users\derek\hunter-knotts\tools")
import browser_worker as bw
url = sys.argv[1]; wait = float(sys.argv[2]) if len(sys.argv) > 2 else 12.0
st = bw.status(); print("status:", json.dumps(st)[:300])
if not (isinstance(st, dict) and st.get("up")):
    print("start:", bw.start()); time.sleep(8); print("status:", json.dumps(bw.status())[:300])
print("navigate:", bw.navigate(url, wait=8.0))
time.sleep(wait)
print("where:", bw.evaluate("document.title + ' || ' + location.href"))
t = str(bw.read_text("body", 2000) or "").replace("\n", " | ")
print("text:", t[:400])
