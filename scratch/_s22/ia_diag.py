import json, urllib.parse, requests

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) research/1.0"}
S = requests.Session(); S.headers.update(UA)

for item in ["kentuckypioneerc0000mrsh", "kentuckygenealog0000glen", "kentuckyrecordse0001arde"]:
    m = S.get("https://archive.org/metadata/" + item, timeout=60).json()
    print("=" * 78)
    print(item, "server=", m.get("server"), "dir=", m.get("dir"), "is_dark=", m.get("is_dark"))
    md = m.get("metadata", {})
    print("  title:", md.get("title"))
    print("  access-restricted-item:", md.get("access-restricted-item"), "| collection:", md.get("collection"))
    print("  imagecount:", md.get("imagecount"), "| year:", md.get("year"), "| publisher:", md.get("publisher"))
    files = [f["name"] for f in m.get("files", []) if f["name"].endswith((".txt", "_djvu.txt", ".xml", "_chocr.html.gz", "_hocr_searchtext.txt.gz"))]
    print("  textfiles:", files[:12])
    u = ("https://" + str(m.get("server")) + "/fulltext/inside.php?item_id=" + item +
         "&doc=" + item + "&path=" + urllib.parse.quote(str(m.get("dir"))) + "&q=Hunter")
    r = S.get(u, timeout=90)
    print("  inside status", r.status_code, "ctype", r.headers.get("content-type"))
    print("  body:", r.text[:400].replace("\n", " "))
