import json, time, urllib.parse, requests

UA = {"User-Agent": "Mozilla/5.0 research/1.0"}
API = "https://www.googleapis.com/books/v1/volumes"

QUERIES = [
    '"Madison County" Kentucky "order book"',
    '"Madison County, Kentucky" guardian bond',
    '"Madison County" Kentucky "county court order"',
    'intitle:"Madison County" intitle:Kentucky court order',
    '"Inventory of the county archives of Kentucky" Madison',
    '"county archives of Kentucky"',
    '"Madison County" Kentucky Hunter guardian orphan',
    '"Thomas Hunter" "Madison County" Kentucky',
    'Rentfroe "Madison County" Kentucky',
    '"Madison County" Kentucky "settlement of estate" abstracts',
]

out = {}
for q in QUERIES:
    url = API + "?q=" + urllib.parse.quote(q) + "&maxResults=20&country=US"
    try:
        r = requests.get(url, headers=UA, timeout=60)
        j = r.json()
        total = j.get("totalItems")
        items = j.get("items", []) or []
        out[q] = {"total": total, "url": url, "items": []}
        print("=" * 78)
        print("Q:", q, "| HTTP", r.status_code, "| totalItems:", total, "| returned:", len(items))
        if "error" in j:
            print("   API ERROR:", json.dumps(j["error"])[:300])
        for it in items:
            v = it.get("volumeInfo", {})
            acc = it.get("accessInfo", {})
            rec = {
                "title": v.get("title"), "sub": v.get("subtitle"),
                "authors": v.get("authors"), "date": v.get("publishedDate"),
                "viewability": acc.get("viewability"), "publicDomain": acc.get("publicDomain"),
                "link": v.get("previewLink"), "id": it.get("id"),
                "snippet": (it.get("searchInfo") or {}).get("textSnippet"),
            }
            out[q]["items"].append(rec)
            print("   -", rec["title"], "|", rec["date"], "|", rec["viewability"], "| id", rec["id"])
            if rec["snippet"]:
                print("       snip:", rec["snippet"][:220])
    except Exception as e:
        out[q] = {"error": repr(e), "url": url}
        print("=" * 78); print("Q:", q, "ERROR", repr(e)[:200])
    time.sleep(1.2)

with open("scratch/_s22/gbooks_results.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1)
print("\nwrote scratch/_s22/gbooks_results.json")
