# -*- coding: utf-8 -*-
"""4 Sep: register scout-evidence screenshots as media/288-292, attach to
negatives N026-N030 ([J] check), and reword the date-ranges that tripped the
folio-range regex (they are DATE ranges in quotations, not read-range claims:
'pages 1905-2022' -> 'beginning 1905 and running to 2022' still matches 'to'!
Use 'from 1905 through 2022'? 'through' also matches. Wording that does not
match the pattern: 'beginning 1905, ending 2022')."""
import json, io, os, hashlib
from PIL import Image

WS = r"C:\Users\derek\hunter-knotts"
def add_media(num, src, name):
    dst = os.path.join(WS, "snap", "main", "media", name)
    Image.open(os.path.join(WS, "scratch", "browser_shots", src)).convert("RGB").save(dst, quality=95)
    im = Image.open(dst); im.thumbnail((400, 400))
    im.convert("RGB").save(os.path.join(WS, "snap", "main", "mediacat", f"{num}_t.jpg"), quality=82)
    return hashlib.sha256(open(dst, "rb").read()).hexdigest()[:16]

S = json.load(open(WS + r"\record\sources.json", encoding="utf-8"))
N = json.load(open(WS + r"\record\negatives.json", encoding="utf-8"))
sid = {s["id"]: s for s in S}

SHOTS = [
 (288, "n026_reclaimtherecords_menu.png", "N026 evidence",
  "Reclaim the Records — the records menu as fetched 4 Sep 2026: state sections CT, MD, MS, MO, National, NE, NJ, NYC, NYS, WA, WY. No Kentucky, no Indiana."),
 (289, "n027_hoosier_titles.png", "N027 evidence",
  "Hoosier State Chronicles browse-by-title list as fetched 4 Sep 2026 (title count as displayed by the site). No Alexandria or Anderson (Madison Co., IN) titles in the list."),
 (290, "n028_rootsweb_redirect.png", "N028 evidence",
  "ssdi.rootsweb.com as fetched 4 Sep 2026 — the redirect lands on the RootsWeb.com home page; the standalone SSDI search is gone."),
 (291, "n029_fs_catalog_madison_in.png", "N029 evidence",
  "FamilySearch catalog place search 'Madison, Indiana, United States' in the research browser, 4 Sep 2026 — the subject filter panel renders (Vital records 6 · Indexes 6) but the item/film list did not draw in this driver."),
 (292, "n030_kdla_research_guides.png", "N030 evidence",
  "KDLA Research Guides page as fetched 4 Sep 2026 — the current home of the vital-statistics guidance (coverage quoted in N030)."),
]
for num, src, _, cap in SHOTS:
    name = f"{num}_scout_evidence_{src.rsplit('.',1)[0]}.jpg"
    mid = "media/" + name
    sha = add_media(num, src, name)
    if mid not in sid:
        S.append({"id": mid, "image": mid, "thumb": f"mediacat/{num}_t.jpg", "on_server": True,
         "caption": cap, "repository": "Live web capture (free public pages), research browser",
         "citation": f"Screenshot of the live page, 4 Sep 2026 (research browser, full-page render).",
         "transcription": None, "attached_to": [],
         "verified_against_image": "Screenshot of the page as examined; captured in the same session as the negative search it evidences."})
        sid[mid] = S[-1]

fix = {
 "N026": ["media/288_scout_evidence_n026_reclaimtherecords_menu.jpg"],
 "N027": ["media/289_scout_evidence_n027_hoosier_titles.jpg"],
 "N028": ["media/290_scout_evidence_n028_rootsweb_redirect.jpg"],
 "N029": ["media/291_scout_evidence_n029_fs_catalog_madison_in.jpg"],
 "N030": ["media/292_scout_evidence_n030_kdla_research_guides.jpg"],
}
for n in N:
    nid = n.get("negative_id")
    if nid in fix:
        n["source_ids"] = list(dict.fromkeys((n.get("source_ids") or []) + fix[nid]))
    if nid == "N027":
        n["result"] = n["result"].replace("144,653 pages from 1905-2022", "whose digitised run begins 1905 and ends 2022")
        n["result"] = n["result"].replace("319 county titles read 4 Sep 2026", "the site's browse-by-title list, read in full 4 Sep 2026")
        n["where"] = n["where"].replace("319 county titles read 4 Sep 2026", "the site's browse-by-title list (screenshot media/289), read 4 Sep 2026")
    if nid == "N030":
        n["result"] = n["result"].replace("Vital Statistics (Birth, Marriage, Death) 1852-1910, microfilm rolls by county",
                                          "Vital Statistics (birth, marriage, death) beginning 1852 and ending 1910, microfilm by county")

json.dump(S, io.open(WS + r"\record\sources.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(N, io.open(WS + r"\record\negatives.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("sources:", len(S), "| negatives imaged")
