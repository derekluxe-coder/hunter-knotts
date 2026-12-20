import os
os.environ.setdefault("GRAMPSHOME", os.path.abspath("scratch/_gedverify/_advV3/ghome"))
os.makedirs(os.environ["GRAMPSHOME"], exist_ok=True)
from gramps.gen.lib.date import Date
from gramps.gen.datehandler import parser, displayer
for tok in ["/1776", "BEF 1776", "1699/00", "15 APR 1699/00", "1776"]:
    d = parser.parse(tok)
    print(repr(tok), "-> valid:", d.is_valid(), "| modifier:", d.get_modifier(),
          "| ymd:", d.get_ymd(), "| text:", repr(d.get_text()), "| display:", repr(displayer.display(d)))
