"""Batch LOC Chronicling America sweep for the S22 five (+extras). Logs every query."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s22_loc

# (person_label, query, y1, y2, state)
JOBS = [
    # 1. ENOS HUTSON d. 16 Mar 1906
    ("ENOS HUTSON", '"Enos Hutson"', None, None, "indiana"),
    ("ENOS HUTSON", '"Enos Hutson"', None, None, None),
    ("ENOS HUTSON", '"Enos Hudson"', 1905, 1907, "indiana"),
    ("ENOS HUTSON", 'Enos Hutson', 1906, 1906, "indiana"),
    ("ENOS HUTSON", 'Hutson', 1906, 1906, "indiana"),

    # 2. MALVINA GARNER d. 19 Mar 1906
    ("MALVINA GARNER", '"Malvina Garner"', None, None, None),
    ("MALVINA GARNER", '"Malvina Hutson"', None, None, None),
    ("MALVINA GARNER", 'Malvina', 1905, 1907, "indiana"),
    ("MALVINA GARNER", '"Malvina"', 1906, 1906, "indiana"),
    ("MALVINA GARNER", 'Garner', 1906, 1906, "indiana"),

    # 3. ELI HATTON 1855-1919
    ("ELI HATTON", '"Eli Hatton"', None, None, None),
    ("ELI HATTON", '"Eli Hatten"', None, None, None),
    ("ELI HATTON", 'Hatton', 1919, 1919, "indiana"),
    ("ELI HATTON", 'Eli Hatton', 1918, 1920, "indiana"),

    # 4. MYRA McDERMOTT 1850-1926
    ("MYRA McDERMOTT", '"Myra McDermott"', None, None, None),
    ("MYRA McDERMOTT", '"Myra McDermot"', None, None, None),
    ("MYRA McDERMOTT", '"Myra Dermott"', None, None, None),
    ("MYRA McDERMOTT", 'McDermott', 1926, 1926, "indiana"),
    ("MYRA McDERMOTT", 'Myra', 1925, 1927, "indiana"),

    # 5. MATTIE RAY 1861-1933
    ("MATTIE RAY", '"Mattie Ray"', None, None, None),
    ("MATTIE RAY", '"Martha Ray"', 1932, 1934, None),
    ("MATTIE RAY", '"Mattie Ray"', 1932, 1934, "indiana"),
    ("MATTIE RAY", 'Mattie Ray', 1933, 1933, "indiana"),

    # extras
    ("A.J. WALKER", '"Andy Walker"', 1880, 1935, "indiana"),
    ("ANNA DUNCAN", '"Anna Duncan"', 1880, 1935, "indiana"),
    ("GEORGE MEHLING", '"George Mehling"', None, None, None),
    ("GEORGE MEHLING", 'Mehling', 1893, 1894, "indiana"),
    ("GEORGE MEHLING", 'Mehling', 1893, 1894, None),
]


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else None
    for label, q, y1, y2, st in JOBS:
        if only and only.lower() not in label.lower():
            continue
        print("=" * 78)
        print("PERSON: %s | QUERY: %s | DATES: %s-%s | STATE: %s"
              % (label, q, y1 or "all", y2 or "all", st or "ALL STATES"))
        try:
            s22_loc.search(q, str(y1) if y1 else None, str(y2) if y2 else None, st, c=25)
        except Exception as e:
            print("  EXCEPTION: %s" % e)
        print()


if __name__ == "__main__":
    main()
