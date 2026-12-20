import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gramps.gen.lib.date import Date
from gramps.plugins.lib.libgedcom import GedcomDateParser
p = GedcomDateParser()
mods = {Date.MOD_NONE:"NONE",Date.MOD_BEFORE:"BEFORE",Date.MOD_AFTER:"AFTER",
        Date.MOD_ABOUT:"ABOUT",Date.MOD_RANGE:"RANGE",Date.MOD_SPAN:"SPAN",
        Date.MOD_TEXTONLY:"TEXTONLY"}
for v in ["/1776", "BEF 1776", "1776", "ABT 1776", "1699/00"]:
    d = p.parse(v)
    print(f"{v!r:10s} modifier={mods.get(d.get_modifier(),d.get_modifier()):9s} "
          f"valid={str(d.is_valid()):5s} ymd={d.get_ymd()} text={d.get_text()!r}")
