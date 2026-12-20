import re, html, urllib.request

ids = re.findall(r'va_dcdetail\.aspx\?Id=(\d+)',
    open("scratch/_s22/results_Jones_Ohio_1855_5.html", encoding="utf-8", errors="replace").read())
ids = sorted(set(ids))
print("IDS:", ids)

FIELDS = ["NameLbl","SexLbl","DeathDateLbl","DeathPlaceLbl","AgeLbl","BirthPlaceLbl",
          "MotherLbl","FatherLbl","InformantLbl","OccupationLbl","ResidenceLbl",
          "MaritalStatusLbl","SpouseLbl"]

for i in ids:
    url = "https://archive.wvculture.org/vrr/va_dcdetail.aspx?Id=%s" % i
    req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=90) as r:
        t = r.read().decode("utf-8","replace")
        status = r.status
    open("scratch/_s22/det_%s.html" % i, "w", encoding="utf-8").write(t)
    print("\n===== Id=%s  HTTP=%s =====" % (i, status))
    # generic: pull every <span id="XxxLbl">value</span>
    got = dict(re.findall(r'<span id="(\w+Lbl)"[^>]*>([^<]*)</span>', t))
    for k in FIELDS:
        v = html.unescape(got.get(k, "<<no such field>>")).strip()
        print("  %-18s %s" % (k, v if v else "(EMPTY)"))
    img = re.search(r'href="(va_view\.aspx\?Id=\d+&amp;Type=Death)"', t)
    print("  image link:", html.unescape(img.group(1)) if img else "NONE")
