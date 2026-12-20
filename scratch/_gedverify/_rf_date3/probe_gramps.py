import os
os.environ.setdefault("GRAMPS_RESOURCES", ".")
from gramps.gen.lib.date import Date
from gramps.plugins.lib.libgedcom import GedcomDateParser
p = GedcomDateParser()
for v in ["/1776", "BEF 1776", "1776", "ABT 1776", "1699/00"]:
    d = p.parse(v)
    mods = {Date.MOD_NONE:"NONE",Date.MOD_BEFORE:"BEFORE",Date.MOD_AFTER:"AFTER",
            Date.MOD_ABOUT:"ABOUT",Date.MOD_RANGE:"RANGE",Date.MOD_SPAN:"SPAN",
            Date.MOD_TEXTONLY:"TEXTONLY"}
    print(f"{v!r:12s} modifier={mods.get(d.get_modifier(),d.get_modifier()):9s} "
          f"valid={d.is_valid()!s:6s} year={d.get_year()} text={d.get_text()!r}")
