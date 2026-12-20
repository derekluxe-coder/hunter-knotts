"""Batch Hoosier State Chronicles sweep. NOTE (measured): HSC multi-word txq behaves as OR,
not phrase - so single distinctive tokens + snippet scan is the reliable form."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s22_hsc

JOBS = [
    ("ENOS HUTSON",    "Hutson",   1905, 1907),
    ("ENOS HUTSON",    "Hutson",   1906, 1906),
    ("ENOS HUTSON",    "Hutsen",   1900, 1910),
    ("ENOS HUTSON",    "Enos",     1906, 1906),
    ("MALVINA GARNER", "Garner",   1906, 1906),
    ("MALVINA GARNER", "Malvina",  1905, 1907),
    ("MALVINA GARNER", "Melvina",  1905, 1907),
    ("ELI HATTON",     "Hatton",   1918, 1920),
    ("ELI HATTON",     "Hatten",   1918, 1920),
    ("MYRA McDERMOTT", "McDermott", 1925, 1927),
    ("MYRA McDERMOTT", "McDermot", 1925, 1927),
    ("MYRA McDERMOTT", "Dermott",  1925, 1927),
    ("MYRA McDERMOTT", "Myra",     1926, 1926),
    ("MATTIE RAY",     "Mattie",   1933, 1933),
    ("MATTIE RAY",     "Mattie",   1932, 1934),
    ("A.J. WALKER",    "Walker",   1900, 1900),
    ("ANNA DUNCAN",    "Duncan",   1900, 1900),
    ("GEORGE MEHLING", "Mehling",  1893, 1894),
    ("GEORGE MEHLING", "Mehling",  1880, 1900),
    ("GEORGE MEHLING", "Mehlling", 1880, 1900),
]


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else None
    for label, q, y1, y2 in JOBS:
        if only and only.lower() not in label.lower():
            continue
        print("=" * 78)
        print("PERSON: %s | HSC txq=%s | YEARS: %s-%s" % (label, q, y1, y2))
        try:
            s22_hsc.do_search(q, y1, y2)
        except Exception as e:
            print("  EXCEPTION: %s" % e)
        print()
        time.sleep(2)


if __name__ == "__main__":
    main()
