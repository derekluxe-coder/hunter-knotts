import sys, time, os
sys.path.insert(0, 'tools')
import browser_worker as bw

PAGES = [
    ("n026_reclaimtherecords_menu", "https://www.reclaimtherecords.org/records/"),
    ("n027_hoosier_titles", "https://newspapers.library.in.gov/?a=cl&cl=CL1"),
    ("n028_rootsweb_redirect", "http://ssdi.rootsweb.com/"),
    ("n029_fs_catalog_madison_in", "https://www.familysearch.org/search/catalog/results?count=50&query=%2Bplace%3A%22Madison%2C%20Indiana%2C%20United%20States%22"),
    ("n030_kdla_research_guides", "https://kdla.ky.gov/Archives-and-Reference/Pages/Research-Guides.aspx"),
]
for name, url in PAGES:
    try:
        t = bw.navigate(url, wait=8)
        time.sleep(5)
        title = ""
        try:
            title = bw.read_text("title", limit=200)
        except Exception:
            pass
        shot = bw.screenshot(name)
        print(name, "->", str(shot)[:120], "| title:", str(title)[:80])
    except Exception as e:
        print(name, "FAILED", repr(e)[:150])
    time.sleep(2)
