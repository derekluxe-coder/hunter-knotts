import json, os, urllib.parse, urllib.request, time

OUT = os.path.dirname(os.path.abspath(__file__))
BASE = "https://researchindiana.iara.in.gov/solr/DigitalRecords/DigitalRecords"

DROP = {"All", "AllWords", "_version_", "score", "searchSuggest", "searchSuggestNgram",
        "searchSuggestEdge", "nameSearch", "nameLastBoostBump", "timestamp",
        "nameFirstLast", "nameLastFirst", "nameLastFirstMiddle", "sortByLastName",
        "sortByFirstName"}


def run(label, query, rows=25):
    p = {"q": query, "rows": str(rows), "wt": "json", "facet": "false", "hl": "off"}
    url = BASE + "?" + urllib.parse.urlencode(p)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research)"})
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            d = json.loads(r.read().decode("utf-8", "replace"))
    except Exception as e:
        print("### %-42s ERROR %r" % (label, e))
        print("    " + url)
        return
    n = d["response"]["numFound"]
    print("### %-42s numFound=%d" % (label, n))
    print("    " + url)
    for doc in d["response"]["docs"][:rows]:
        keep = {k: v for k, v in doc.items() if k not in DROP}
        keep.pop("description", None)
        keep.pop("remarks", None)
        print("    " + json.dumps(keep, ensure_ascii=False)[:600])
    print()
    time.sleep(1.0)


PEOPLE = [
    ("Enos Hutson", 'nameLast:(HUTSON OR HUDSON OR HUTCHISON OR HUTSEN) AND nameFirst:(ENOS OR ENOCH)'),
    ("Hutson surname all", 'nameLast:HUTSON'),
    ("Malvina Garner", 'nameLast:(GARNER OR GARDNER) AND nameFirst:(MALVINA OR MELVINA OR MALVINIA OR MALVINE)'),
    ("Garner MALVINA any field", 'MALVINA GARNER'),
    ("Eli Hatton", 'nameLast:(HATTON OR HATTEN OR HATON) AND nameFirst:(ELI OR ELIJAH OR ELIAS)'),
    ("Myra McDermott", 'nameLast:(MCDERMOTT OR MACDERMOTT OR MCDERMOT OR MCDIRMOTT) AND nameFirst:(MYRA OR MIRA OR MYRAH OR ALMYRA OR ELMYRA)'),
    ("McDermott surname all", 'nameLast:MCDERMOTT'),
    ("Mattie Ray", 'nameLast:(RAY OR REA OR WRAY OR RAE) AND nameFirst:(MATTIE OR MARTHA OR MATILDA)'),
    ("Felinda Stephens", 'nameLast:(STEPHENS OR STEVENS OR STEPHEN) AND nameFirst:(FELINDA OR MELINDA OR BELINDA OR FLINDA OR FALINDA)'),
    ("Stephens Floyd county", 'nameLast:STEPHENS AND county:Floyd'),
    ("Joseph Knott Rush", 'nameLast:(KNOTT OR KNOTTS OR NOTT) AND nameFirst:JOSEPH'),
    ("Susannah Sherry", 'nameLast:(SHERRY OR SHERREY OR SHERRIE) AND nameFirst:(SUSANNAH OR SUSAN OR SUSANNA)'),
]

for label, q in PEOPLE:
    run(label, q)
