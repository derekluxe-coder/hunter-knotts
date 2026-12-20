import os, sys, json, time, re
sys.path.insert(0, os.path.join("scratch", "_s22"))
import requests
from wv2 import query, count_found, rows_with_ids, save, BASE, HDRS, strip

s = requests.Session()

# All Ohio County marriages 1855 (blank names)
r = query(s, "marriage", county="Ohio", year="1855", numrec="RadioButton3")
n = count_found(r.text)
rows = rows_with_ids(r.text)
save("res_m_ohio_1855.html", r.text)
print("Ohio Co marriages year=1855 -> RecLbl=%s rows=%d" % (n, len(rows)))
for row in rows:
    print("   ", row["id"], row["cells"][1:])

# check image ids of a few to see if a register page exists (different image prefix)
print("\n--- image folder per record (first 8) ---")
for row in rows[:8]:
    rid = row["id"]
    rv = s.get(BASE + "va_view.aspx?Id=%s&Type=Marriage" % rid, headers=HDRS, timeout=60)
    m = re.search(r'https?://images\.wvculture\.org/[^\s"\'<>]+', rv.text, re.I)
    print("   %-10s %-34s %s" % (rid, " ".join(row["cells"][1:3])[:34], m.group(0) if m else "NONE"))
    time.sleep(0.8)
