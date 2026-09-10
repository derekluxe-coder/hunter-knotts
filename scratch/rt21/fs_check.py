"""Standing dig - check whether the research browser still has a FamilySearch
session (RT0018 stalled on 8 Sep because it had expired) and whether Ancestry's
Kentucky deed holdings are reachable."""
import sys

sys.path.insert(0, "tools")
import browser_worker as bw

bw.connect_to("ancestry.com")
print(bw.navigate("https://www.familysearch.org/search/catalog/results?q.text=Jessamine%20County%20Kentucky%20deeds", wait=8))
t = bw.read_text("body", limit=2500)
print("chars:", t["chars"])
print(t["text"][:2200])
