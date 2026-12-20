# -*- coding: utf-8 -*-
import re, json
# GEDCOM 5.5.1 Appendix A:
#   otherchar := 0x21..0x7E minus '@'  -> includes '(' 0x28 and ')' 0x29
#   any_char  := alpha | digit | otherchar | '#' | ' '
#   NAME_PERSONAL := <NAME_TEXT> | /<NAME_TEXT>/ | <NAME_TEXT> /<NAME_TEXT>/
#                  | /<NAME_TEXT>/ <NAME_TEXT> | <NAME_TEXT> /<NAME_TEXT>/ <NAME_TEXT>
NT = r"[^/@]*"          # NAME_TEXT: any_char/delim, slash is the delimiter, '@' must be doubled
NAME_PERSONAL = re.compile(
    r"^(?:%(t)s|/%(t)s/|%(t)s/%(t)s/|/%(t)s/%(t)s|%(t)s/%(t)s/%(t)s)$" % {"t": NT})

for lit in ["Josephine Waits (née /Walker)/", "Anna Eades (née /Walker)/",
            "Samuel /Walker/"]:
    m = NAME_PERSONAL.match(lit)
    print("VALID NAME_PERSONAL" if m else "GRAMMAR VIOLATION", "|", lit,
          "| len=%d (limit 120)" % len(lit))
print("codepoints: '('=0x%02X  ')'=0x%02X  -> both in otherchar 0x21-0x7E, not '@'"
      % (ord('('), ord(')')))

g = open("record/hunter-knotts.ged", encoding="utf-8").read().split("\n")
bad = [(i+1, l) for i, l in enumerate(g)
       if l.startswith("1 NAME ") and not NAME_PERSONAL.match(l[7:])]
print("NAME lines failing the 5.5.1 NAME_PERSONAL production:", len(bad))

# harm check: are P0175/P0176 leaves?
for pid in ("P0175", "P0176"):
    s = [i for i, l in enumerate(g) if l == "0 @%s@ INDI" % pid][0]
    blk = []
    for j in range(s, len(g)):
        if j > s and g[j].startswith("0 "): break
        blk.append((j+1, g[j]))
    print(pid, "record =", blk)
