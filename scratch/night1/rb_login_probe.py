# Probe: is the RESEARCH browser (tools/browser-profile, CDP 9333) signed in to FamilySearch and Ancestry?
import sys, time, json
sys.path.insert(0, r"C:\Users\derek\hunter-knotts\tools")
import browser_worker as bw
st = bw.status(); print("status:", json.dumps(st)[:600])
if not (isinstance(st, dict) and st.get("up")):
    print("start:", bw.start()); time.sleep(8); print("status:", json.dumps(bw.status())[:600])
for name, url, probe in [
    ("familysearch", "https://www.familysearch.org/en/home/portal/", "document.title + ' || ' + location.href"),
    ("ancestry", "https://www.ancestry.com/account/signin", "document.title + ' || ' + location.href"),
]:
    try:
        print(name, "navigate:", bw.navigate(url, wait=6.0))
        time.sleep(6)
        print(name, "where:", bw.evaluate(probe))
        t = (bw.read_text("body", 3000) or "").replace("\n", " | ")
        print(name, "text:", t[:400])
    except Exception as ex:
        print(name, "ERROR", repr(ex)[:200])
