import re, requests, os

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) research/1.0"}
item = "kentuckyrecordse0001arde"
url = "https://archive.org/download/%s/%s_djvu.txt" % (item, item)
r = requests.get(url, headers=UA, timeout=180)
print("status", r.status_code, "len", len(r.text))
os.makedirs("scratch/_s22", exist_ok=True)
p = "scratch/_s22/%s_djvu.txt" % item
with open(p, "w", encoding="utf-8") as f:
    f.write(r.text)
print("wrote", p)

t = r.text
# where does the Madison section start/end
for m in re.finditer(r"(?im)^.{0,80}\bMADISON\b.{0,80}$", t):
    print("MADISON-LINE @%d: %r" % (m.start(), m.group(0).strip()[:160]))
