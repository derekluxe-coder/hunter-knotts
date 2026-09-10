# anc_search.py - drive the RESEARCH browser to an Ancestry search URL and dump the
# result rows as text.  Lane A, serial: one navigation at a time, Derek's own login.
import sys, time, re
sys.path.insert(0, r"C:\Users\derek\hunter-knotts\tools")
import browser_worker as bw

url = sys.argv[1]
wait = float(sys.argv[2]) if len(sys.argv) > 2 else 9.0
st = bw.status()
if not (isinstance(st, dict) and st.get("up")):
    print("browser down:", st); sys.exit(1)
bw.navigate(url, wait=wait)
time.sleep(2.0)
txt = bw.read_text("body", limit=30000)
txt = re.sub(r"\n{3,}", "\n\n", txt)
print(txt)
