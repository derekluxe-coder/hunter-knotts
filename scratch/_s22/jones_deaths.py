import os, sys, re, time
sys.path.insert(0, os.path.join("scratch", "_s22"))
import requests
from wv2 import BASE, HDRS, OUT, strip

s = requests.Session()
IDS = ["5611497", "5614233", "5614234", "5623851", "5607223", "5607224"]

for rid in IDS:
    url = BASE + "va_dcdetail.aspx?Id=" + rid
    r = s.get(url, headers=HDRS, timeout=60)
    print("=" * 66)
    print(url, "HTTP", r.status_code)
    for rm in re.finditer(r"<tr[^>]*>(.*?)</tr>", r.text, re.S | re.I):
        cc = [strip(c.group(1)) for c in
              re.finditer(r"<t[dh][^>]*>(.*?)</t[dh]>", rm.group(1), re.S | re.I)]
        line = " | ".join(c for c in cc if c)
        if line and "Calendar of Events" not in line and "Home |" not in line \
           and "Records maintained" not in line:
            print("  ", line[:220])
    time.sleep(0.8)
