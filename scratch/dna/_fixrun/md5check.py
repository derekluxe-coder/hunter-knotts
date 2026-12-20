# -*- coding: utf-8 -*-
"""Print md5 of the two artifacts. The JSON carries a generated_utc stamp, so its md5 is
also printed with that one field normalised - that is the byte-determinism test for the JSON;
the .md carries no stamp and must be byte-identical outright."""
import hashlib, re, sys

MD = r"C:\users\derek\hunter-knotts\dna\gedmatch\NEW_COUSIN_PLACEMENT_20260920.md"
JS = r"C:\users\derek\hunter-knotts\dna\gedmatch\NEW_COUSIN_PLACEMENT_20260920.json"

md = open(MD, "rb").read()
js = open(JS, "rb").read()
jsn = re.sub(rb'"generated_utc": "[^"]*"', b'"generated_utc": "<TS>"', js)
print("%-8s md=%s  json_ts_normalised=%s  md_bytes=%d"
      % (sys.argv[1] if len(sys.argv) > 1 else "run",
         hashlib.md5(md).hexdigest(), hashlib.md5(jsn).hexdigest(), len(md)))
