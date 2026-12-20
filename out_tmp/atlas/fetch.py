import re, html, sys, urllib.request, time

IDS = [71865, 72843, 119492, 49568, 63638, 63644, 63645, 124026, 124101, 125675]
for pid in IDS:
    url = "https://digital.library.mcgill.ca/countyatlas/showrecord.php?PersonID=%d" % pid
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
    t = urllib.request.urlopen(req, timeout=45).read().decode("utf-8", "replace")
    rows = re.findall(
        r'<tr><td><font size="2" face="verdana">(.*?)</font></td>\s*<td><font size="2" COLOR="#663300" FACE="BOOKMAN OLD STYLE">(.*?)</font></td>',
        t, flags=re.S)
    print("=== PersonID", pid, "===")
    for k, v in rows:
        print("   ", html.unescape(k).strip(), "=", html.unescape(v).strip())
    lots = re.findall(r'BOOKMAN OLD STYLE">([IVXLC]+,\s*[0-9][^<]*)</font>', t)
    print("    LOTS =", lots)
    time.sleep(1.5)
