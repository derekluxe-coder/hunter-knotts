"""HSC PHRASE sweep. Measured: quoting txq gives a true phrase search on Hoosier State
Chronicles ("double funeral" -> 4 hits vs 579 for the unquoted OR form)."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s22_hsc

JOBS = [
    ("ENOS HUTSON", '"Enos Hutson"', 1850, 1930),
    ("ENOS HUTSON", '"Enos Hutsen"', 1850, 1930),
    ("ENOS HUTSON", '"Enos Hudson"', 1850, 1930),
    ("ENOS HUTSON", '"Enos Hutchison"', 1850, 1930),
    ("ENOS HUTSON", '"E. Hutson"', 1890, 1920),

    ("MALVINA GARNER", '"Malvina Hutson"', 1850, 1930),
    ("MALVINA GARNER", '"Melvina Hutson"', 1850, 1930),
    ("MALVINA GARNER", '"Malvina Garner"', 1850, 1930),
    ("MALVINA GARNER", '"Melvina Garner"', 1850, 1930),
    ("MALVINA GARNER", '"Mrs. Enos Hutson"', 1850, 1930),

    ("ELI HATTON", '"Eli Hatton"', 1850, 1940),
    ("ELI HATTON", '"Eli Hatten"', 1850, 1940),
    ("ELI HATTON", '"E. Hatton"', 1890, 1930),

    ("MYRA McDERMOTT", '"Myra McDermott"', 1850, 1945),
    ("MYRA McDERMOTT", '"Myra McDermot"', 1850, 1945),
    ("MYRA McDERMOTT", '"Myra Dermott"', 1850, 1945),
    ("MYRA McDERMOTT", '"Myra MacDermott"', 1850, 1945),
    ("MYRA McDERMOTT", '"Mira McDermott"', 1850, 1945),

    ("MATTIE RAY", '"Mattie Ray"', 1850, 1945),
    ("MATTIE RAY", '"Martha Ray"', 1850, 1945),
    ("MATTIE RAY", '"Mattie Rae"', 1850, 1945),

    ("A.J. WALKER", '"Andy Walker"', 1850, 1945),
    ("A.J. WALKER", '"A. J. Walker"', 1850, 1945),
    ("ANNA DUNCAN", '"Anna Duncan"', 1850, 1945),
    ("ANNA DUNCAN", '"Annie Duncan"', 1850, 1945),

    ("GEORGE MEHLING", '"George Mehling"', 1850, 1930),
    ("GEORGE MEHLING", '"Geo. Mehling"', 1850, 1930),
    ("GEORGE MEHLING", '"George Mehlin"', 1850, 1930),
]


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else None
    for label, q, y1, y2 in JOBS:
        if only and only.lower() not in label.lower():
            continue
        print("=" * 76)
        print("PERSON: %s | HSC PHRASE %s | %s-%s" % (label, q, y1, y2))
        try:
            s22_hsc.do_search(q, y1, y2)
        except Exception as e:
            print("  EXCEPTION: %s" % e)
        print()
        time.sleep(2)


if __name__ == "__main__":
    main()
