"""Second capture batch, 5 Sep 2026 afternoon: Rebecca (Birkinbine) Stephens' 1927 certificate and
the 1860 census of David Birkinbine's household (Lafayette Twp., Madison Co.). Reuses anc_batch_n2."""
import sys
sys.path.insert(0, 'scratch')
import anc_batch_n2 as b
b.ITEMS = [
    ("n2_stephens_rebecca_1927_death_cert",
     "https://www.ancestry.com/imageviewer/collections/60716/images/44494_350052-02424?pId=4934988"),
    ("n2_1860_census_lafayette_madison_birkinbine",
     "https://www.ancestry.com/imageviewer/collections/7667/images/4217608_00310?pId=228323"),
]
sys.argv = [sys.argv[0]]
b.main()
