"""Third capture batch, 5 Sep 2026 afternoon: the 1850 census of Davie Co., N.C. (George W. Graves 50, Margaret 56,
Jacob 22, dwelling 555 - the candidate parents of ahn 94) and the two Davie County marriage documents of Jacob Graves
x Patience Casey, 7 Sep 1850 (Ancestry 60548, N.C. Marriage Records 1741-2011, two images). Reuses anc_batch_n2."""
import sys
sys.path.insert(0, 'scratch')
import anc_batch_n2 as b
b.ITEMS = [
    ("n2_1850_census_davie_nc_graves_hh555",
     "https://www.ancestry.com/imageviewer/collections/8054/images/4181075_00386?pId=12699960"),
    ("n2_1850_marriage_davie_nc_graves_casey_a",
     "https://www.ancestry.com/imageviewer/collections/60548/images/42091_331566-00197?pId=307834"),
    ("n2_stephens_william_h_1910_death_cert",
     "https://www.ancestry.com/imageviewer/collections/60716/images/44494_350225-01490?pId=3447271"),
    ("n2_1850_marriage_davie_nc_graves_casey_b",
     "https://www.ancestry.com/imageviewer/collections/60548/images/42091_331568-00033?pId=3946301"),
]
sys.argv = [sys.argv[0]]
b.main()
