import sys
sys.stdout.reconfigure(encoding='utf-8')
from ged4py.date import DateValue
for s in ("/1776","BEF 1776","1776","1699/00","ABT 1776"):
    try:
        d=DateValue.parse(s)
        print(f"{s!r:12} -> {type(d).__name__:22} key={d.key!r}  str={str(d)!r}")
    except Exception as e:
        print(f"{s!r:12} -> EXC {type(e).__name__}: {e}")
