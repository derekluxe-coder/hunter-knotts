from ged4py.date import DateValue
for v in ["/1776", "BEF 1776", "1776", "ABT 1776"]:
    dv = DateValue.parse(v)
    print(f"{v!r:12s} -> {type(dv).__name__:18s} str={str(dv)!r}")
    try: print("      key(sortable):", dv.key())
    except Exception as e: print("      key() FAILED:", type(e).__name__, e)
