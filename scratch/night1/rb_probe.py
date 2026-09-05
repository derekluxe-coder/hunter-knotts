import sys, time, json
sys.path.insert(0, r"C:\Users\derek\hunter-knotts\tools")
import browser_worker as bw
st = bw.status()
print("status0:", st)
if not (isinstance(st, dict) and st.get("up")):
    print("start:", bw.start()); time.sleep(8)
print("status:", bw.status())
url = "https://www.ancestry.com/imageviewer/collections/60716/images/44494_350163-02103?pid=4990676&usePUB=true&usePUBJs=true"
print("navigate:", bw.navigate(url))
time.sleep(15)
print("status2:", bw.status())
t = bw.read_text("body") or ""
print("text:", t[:500].replace("\n", " | "))
