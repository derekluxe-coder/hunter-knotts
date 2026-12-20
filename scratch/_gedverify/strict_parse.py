#!/usr/bin/env python
"""Strict GEDCOM 5.5.1 LINEAGE-LINKED recursive-descent validator.

Hand-written (NOT a third-party library).  It enforces:
  * gedcom_line lexical grammar  (level, optional xref_id, tag, optional value)
  * line length <= 255 octets, value length limits per spec
  * the LINEAGE-LINKED record grammar: permitted subtags + cardinality, per context
  * pointer definition / resolution
  * DATE_VALUE grammar (DATE_EXACT / DATE_PERIOD / DATE_RANGE / DATE_APPROX / INT / phrase)
  * NAME_PERSONAL grammar (NAME_TEXT excludes commas, numbers, special chars, slashes)
  * required subtags (e.g. OBJE>FILE>FORM {1:1} in 5.5.1)
Usage:  python strict_parse.py <file.ged>
"""
import sys, re, os, collections

ERRORS = []
WARNINGS = []


def err(line, msg):
    ERRORS.append((line, msg))


def warn(line, msg):
    WARNINGS.append((line, msg))


# ---------------------------------------------------------------- lexical
LINE_RE = re.compile(r"^(0|[1-9]\d*) (?:(@[^@\s]+@) )?([A-Za-z_][A-Za-z0-9_]*)(?: (.*))?$")


class Node:
    __slots__ = ("level", "xref", "tag", "value", "line", "subs", "parent")

    def __init__(self, level, xref, tag, value, line):
        self.level, self.xref, self.tag, self.value, self.line = level, xref, tag, value, line
        self.subs = []
        self.parent = None

    def sub(self, tag):
        return [s for s in self.subs if s.tag == tag]

    def path(self):
        p, n = [], self
        while n is not None:
            p.append(n.tag)
            n = n.parent
        return "/".join(reversed(p))


def lex(path):
    raw = open(path, "rb").read()
    if raw.startswith(b"\xef\xbb\xbf"):
        warn(1, "file begins with a UTF-8 BOM")
        raw = raw[3:]
    # terminator analysis
    crlf = raw.count(b"\r\n")
    lf = raw.count(b"\n")
    cr = raw.count(b"\r")
    if crlf == 0 and lf:
        warn(0, "line terminator is bare LF (0x0A) for all %d lines; no CRLF anywhere. "
                "GEDCOM 5.5.1 permits CR|LF|CRLF|LFCR, but many Windows importers "
                "(and the 5.5.1 sample files) use CRLF" % lf)
    elif crlf and crlf != lf:
        warn(0, "mixed line terminators: %d CRLF, %d LF, %d CR" % (crlf, lf, cr))
    text = raw.decode("utf-8")
    lines = text.split("\n")
    while lines and lines[-1] == "":
        lines.pop()
    out = []
    for i, l in enumerate(lines, 1):
        l = l.rstrip("\r")
        if l == "":
            err(i, "empty line (GEDCOM has no blank lines)")
            continue
        blen = len(l.encode("utf-8"))
        if blen > 255:
            err(i, "line is %d octets, exceeds the 255-octet gedcom_line limit" % blen)
        m = LINE_RE.match(l)
        if not m:
            err(i, "line does not match the gedcom_line grammar: %r" % l[:120])
            continue
        lvl = int(m.group(1))
        if len(m.group(3)) > 31:
            err(i, "tag longer than 31 chars")
        out.append(Node(lvl, m.group(2), m.group(3), m.group(4), i))
    return out


def build(nodes):
    roots, stack = [], []
    for n in nodes:
        if n.level == 0:
            roots.append(n)
            stack = [n]
        else:
            if n.level > len(stack):
                err(n.line, "level %d skips a level (parent is level %d)" % (n.level, len(stack) - 1))
                # recover
                while n.level > len(stack):
                    stack.append(stack[-1])
            del stack[n.level:]
            n.parent = stack[-1]
            stack[-1].subs.append(n)
            stack.append(n)
    return roots


# ---------------------------------------------------------------- date grammar
MON = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
MON_FR = "VEND BRUM FRIM NIVO PLUV VENT GERM FLOR PRAI MESS THER FRUC COMP".split()
MON_HEB = "TSH CSH KSL TVT SHV ADR ADS NSN IYR SVN TMZ AAV ELL".split()
ESC = re.compile(r"^@#D(GREGORIAN|JULIAN|HEBREW|FRENCH R|ROMAN|UNKNOWN)@ ")
YEAR = r"\d{1,4}(?:/\d{2})?"
DAY = r"\d{1,2}"
DATE_RE = re.compile(r"^(?:%s )?(?:(?:(%s) )?(%s) )?(%s)(?: B\.C\.)?$"
                     % (r"@#D[A-Z ]+@", DAY, "|".join(MON + MON_FR + MON_HEB), YEAR))


def is_date(v):
    return bool(DATE_RE.match(v.strip()))


def check_date_value(n):
    v = (n.value or "").strip()
    if v == "":
        err(n.line, "%s has an empty DATE value" % n.path())
        return
    if v.startswith("(") and v.endswith(")"):
        warn(n.line, "%s DATE is a free-text date phrase %r (legal, but carries no machine-readable date)" % (n.path(), v))
        return
    if v.startswith("INT "):
        return
    for kw, npart in (("BET ", 2), ("FROM ", 2), ("ABT ", 1), ("CAL ", 1), ("EST ", 1),
                      ("TO ", 1), ("AFT ", 1), ("BEF ", 1)):
        if v.startswith(kw):
            rest = v[len(kw):]
            if kw == "BET ":
                if " AND " not in rest:
                    err(n.line, "%s DATE_RANGE %r uses BET without AND" % (n.path(), v))
                    return
                a, b = rest.split(" AND ", 1)
                for part in (a, b):
                    if not is_date(part):
                        err(n.line, "%s DATE %r: operand %r is not a valid DATE (5.5.1 DATE_RANGE requires "
                                    "BET <DATE> AND <DATE>)" % (n.path(), v, part))
                return
            if kw == "FROM ":
                if " TO " in rest:
                    a, b = rest.split(" TO ", 1)
                    parts = (a, b)
                else:
                    parts = (rest,)
                for part in parts:
                    if not is_date(part):
                        err(n.line, "%s DATE %r: operand %r is not a valid DATE" % (n.path(), v, part))
                return
            if not is_date(rest):
                err(n.line, "%s DATE %r: operand %r is not a valid DATE" % (n.path(), v, rest))
            return
    if not is_date(v):
        err(n.line, "%s DATE value %r does not match the 5.5.1 DATE_VALUE grammar" % (n.path(), v))


# ---------------------------------------------------------------- name grammar
# NAME_TEXT := [<TEXT> excluding commas, numbers, special characters, and slashes]
NAME_BAD = re.compile(r"[,0-9\[\]()<>\"@]")


def check_name(n):
    v = n.value or ""
    if not (1 <= len(v) <= 120):
        err(n.line, "NAME_PERSONAL size %d outside 1:120" % len(v))
    sl = v.count("/")
    if sl not in (0, 2):
        err(n.line, "NAME_PERSONAL %r has %d '/' characters; 5.5.1 allows exactly 0 or 2 "
                    "(the pair that delimits the surname) and NAME_TEXT excludes slashes" % (v, sl))
    # strip the surname field, then check the remaining NAME_TEXT pieces
    if sl == 2:
        a = v.index("/"); b = v.index("/", a + 1)
        pieces = [v[:a], v[a + 1:b], v[b + 1:]]
    else:
        pieces = [v]
    for p in pieces:
        m = NAME_BAD.search(p)
        if m:
            err(n.line, "NAME_PERSONAL %r: NAME_TEXT piece %r contains %r, which 5.5.1 excludes from "
                        "NAME_TEXT (commas, numbers, special characters, slashes)" % (v, p, m.group(0)))


# ---------------------------------------------------------------- grammar table
# tag -> (min, max, value-kind)  ; max None = unbounded
def S(**kw):
    return kw

EVENT_DETAIL = {
    "TYPE": (0, 1, "text"), "DATE": (0, 1, "date"), "PLAC": (0, 1, "place"),
    "ADDR": (0, 1, "text"), "PHON": (0, 3, "text"), "EMAIL": (0, 3, "text"),
    "FAX": (0, 3, "text"), "WWW": (0, 3, "text"), "AGNC": (0, 1, "text"),
    "RELI": (0, 1, "text"), "CAUS": (0, 1, "text"), "RESN": (0, 1, "text"),
    "AGE": (0, 1, "text"), "NOTE": (0, None, "text"), "SOUR": (0, None, "ptr_or_text"),
    "OBJE": (0, None, "ptr_or_struct"), "RIN": (0, 1, "text"),
    "CHAN": (0, 1, "struct"), "FAMC": (0, 1, "ptr"), "ASSO": (0, None, "ptr"),
}

GRAMMAR = {
    "HEAD": {"SOUR": (1, 1, "text"), "DEST": (0, 1, "text"), "DATE": (0, 1, "date"),
             "SUBM": (1, 1, "ptr"), "SUBN": (0, 1, "ptr"), "FILE": (0, 1, "text"),
             "COPR": (0, 1, "text"), "GEDC": (1, 1, "struct"), "CHAR": (1, 1, "text"),
             "LANG": (0, 1, "text"), "PLAC": (0, 1, "struct"), "NOTE": (0, 1, "text")},
    "HEAD/SOUR": {"VERS": (0, 1, "text"), "NAME": (0, 1, "text"), "CORP": (0, 1, "text"),
                  "DATA": (0, 1, "text")},
    "HEAD/GEDC": {"VERS": (1, 1, "text"), "FORM": (1, 1, "text")},
    "SUBM": {"NAME": (1, 1, "text"), "ADDR": (0, 1, "text"), "PHON": (0, 3, "text"),
             "EMAIL": (0, 3, "text"), "FAX": (0, 3, "text"), "WWW": (0, 3, "text"),
             "OBJE": (0, None, "ptr_or_struct"), "LANG": (0, 3, "text"),
             "RFN": (0, 1, "text"), "RIN": (0, 1, "text"), "NOTE": (0, None, "text"),
             "CHAN": (0, 1, "struct")},
    "INDI": {"RESN": (0, 1, "text"), "NAME": (0, None, "name"), "SEX": (0, 1, "sex"),
             "BIRT": (0, None, "event"), "CHR": (0, None, "event"), "DEAT": (0, None, "event"),
             "BURI": (0, None, "event"), "CREM": (0, None, "event"), "ADOP": (0, None, "event"),
             "BAPM": (0, None, "event"), "BARM": (0, None, "event"), "BASM": (0, None, "event"),
             "BLES": (0, None, "event"), "CHRA": (0, None, "event"), "CONF": (0, None, "event"),
             "FCOM": (0, None, "event"), "ORDN": (0, None, "event"), "NATU": (0, None, "event"),
             "EMIG": (0, None, "event"), "IMMI": (0, None, "event"), "CENS": (0, None, "event"),
             "PROB": (0, None, "event"), "WILL": (0, None, "event"), "GRAD": (0, None, "event"),
             "RETI": (0, None, "event"), "EVEN": (0, None, "event"),
             "CAST": (0, None, "event"), "DSCR": (0, None, "event"), "EDUC": (0, None, "event"),
             "IDNO": (0, None, "event"), "NATI": (0, None, "event"), "NCHI": (0, None, "event"),
             "NMR": (0, None, "event"), "OCCU": (0, None, "event"), "PROP": (0, None, "event"),
             "RELI": (0, None, "event"), "RESI": (0, None, "event"), "SSN": (0, None, "event"),
             "TITL": (0, None, "event"), "FACT": (0, None, "event"),
             "FAMC": (0, None, "ptr"), "FAMS": (0, None, "ptr"), "SUBM": (0, None, "ptr"),
             "ASSO": (0, None, "ptr"), "ALIA": (0, None, "ptr"), "ANCI": (0, None, "ptr"),
             "DESI": (0, None, "ptr"), "SOUR": (0, None, "ptr_or_text"),
             "OBJE": (0, None, "ptr_or_struct"), "NOTE": (0, None, "text"),
             "RFN": (0, 1, "text"), "AFN": (0, 1, "text"), "REFN": (0, None, "text"),
             "RIN": (0, 1, "text"), "CHAN": (0, 1, "struct"),
             "BAPL": (0, 1, "struct"), "CONL": (0, 1, "struct"), "ENDL": (0, 1, "struct"),
             "SLGC": (0, None, "struct")},
    "FAM": {"RESN": (0, 1, "text"), "HUSB": (0, 1, "ptr"), "WIFE": (0, 1, "ptr"),
            "CHIL": (0, None, "ptr"), "NCHI": (0, 1, "text"), "SUBM": (0, None, "ptr"),
            "ANUL": (0, None, "event"), "CENS": (0, None, "event"), "DIV": (0, None, "event"),
            "DIVF": (0, None, "event"), "ENGA": (0, None, "event"), "MARB": (0, None, "event"),
            "MARC": (0, None, "event"), "MARR": (0, None, "event"), "MARL": (0, None, "event"),
            "MARS": (0, None, "event"), "RESI": (0, None, "event"), "EVEN": (0, None, "event"),
            "SLGS": (0, None, "struct"), "SOUR": (0, None, "ptr_or_text"),
            "OBJE": (0, None, "ptr_or_struct"), "NOTE": (0, None, "text"),
            "REFN": (0, None, "text"), "RIN": (0, 1, "text"), "CHAN": (0, 1, "struct")},
    "SOUR": {"DATA": (0, 1, "struct"), "AUTH": (0, 1, "text"), "TITL": (0, 1, "text"),
             "ABBR": (0, 1, "text"), "PUBL": (0, 1, "text"), "TEXT": (0, 1, "text"),
             "REPO": (0, 1, "ptr"), "REFN": (0, None, "text"), "RIN": (0, 1, "text"),
             "CHAN": (0, 1, "struct"), "NOTE": (0, None, "text"),
             "OBJE": (0, None, "ptr_or_struct")},
    "TRLR": {},
    # embedded MULTIMEDIA_LINK, 5.5.1 form
    "OBJE": {"FILE": (1, None, "file"), "TITL": (0, 1, "text"), "NOTE": (0, None, "text"),
             "FORM": (0, 0, "text")},     # 5.5 put FORM here; 5.5.1 moved it under FILE
    "OBJE/FILE": {"FORM": (1, 1, "text"), "TITL": (0, 1, "text")},
    "OBJE/FILE/FORM": {"MEDI": (0, 1, "text"), "TYPE": (0, 1, "text")},
    "PLAC": {"FORM": (0, 1, "text"), "FONE": (0, None, "text"), "ROMN": (0, None, "text"),
             "MAP": (0, 1, "struct"), "NOTE": (0, None, "text")},
    "SOURCE_CITATION": {"PAGE": (0, 1, "text"), "EVEN": (0, 1, "text"), "DATA": (0, 1, "struct"),
                        "OBJE": (0, None, "ptr_or_struct"), "NOTE": (0, None, "text"),
                        "QUAY": (0, 1, "text")},
}

SEX_VALUES = {"M", "F", "U", "X", "N"}
KNOWN_TOP = {"HEAD", "SUBM", "INDI", "FAM", "SOUR", "REPO", "OBJE", "NOTE", "SUBN", "TRLR"}


def ctx_for(node, parent_ctx):
    """Return the grammar key for this node's children."""
    t = node.tag
    if parent_ctx is None:
        return t
    if t == "OBJE" and node.value is None:
        return "OBJE"
    if parent_ctx == "OBJE" and t == "FILE":
        return "OBJE/FILE"
    if parent_ctx == "OBJE/FILE" and t == "FORM":
        return "OBJE/FILE/FORM"
    if t == "SOUR" and node.value and node.value.startswith("@"):
        return "SOURCE_CITATION"
    if parent_ctx in ("HEAD",) and t in ("SOUR", "GEDC"):
        return "HEAD/" + t
    if t == "PLAC":
        return "PLAC"
    return None   # event detail / unmodelled -> use EVENT_DETAIL fallback


def validate(node, ctx):
    table = GRAMMAR.get(ctx)
    if table is None:
        table = EVENT_DETAIL
    seen = collections.Counter(s.tag for s in node.subs)
    for tag, (mn, mx, kind) in table.items():
        c = seen.get(tag, 0)
        if c < mn:
            err(node.line, "%s (%s) is missing required subtag %s {%d:%s} (found %d)"
                % (node.path(), ctx or "EVENT_DETAIL", tag, mn, "M" if mx is None else mx, c))
        if mx is not None and c > mx:
            if mx == 0:
                err(node.line, "%s has subtag %s, which 5.5.1 does not allow in this context" % (node.path(), tag))
            else:
                err(node.line, "%s has %d %s subtags, max %d" % (node.path(), c, tag, mx))
    for s in node.subs:
        if s.tag not in table and not s.tag.startswith("_"):
            warn(s.line, "%s: subtag %s is not in the 5.5.1 grammar for context %s"
                 % (s.path(), s.tag, ctx or "EVENT_DETAIL"))
        kind = table.get(s.tag, (0, None, "text"))[2]
        if kind == "date":
            check_date_value(s)
        elif kind == "name":
            check_name(s)
        elif kind == "sex":
            if (s.value or "") not in SEX_VALUES:
                err(s.line, "SEX value %r not in %s" % (s.value, sorted(SEX_VALUES)))
        elif kind == "ptr":
            if not (s.value or "").startswith("@"):
                err(s.line, "%s expects a pointer, got %r" % (s.path(), s.value))
        validate(s, ctx_for(s, ctx))


def main(path):
    nodes = lex(path)
    roots = build(nodes)
    if not roots:
        err(0, "no level-0 records")
        return
    if roots[0].tag != "HEAD":
        err(roots[0].line, "first record must be HEAD, got %s" % roots[0].tag)
    if roots[-1].tag != "TRLR":
        err(roots[-1].line, "last record must be TRLR, got %s" % roots[-1].tag)
    if roots[-1].subs:
        err(roots[-1].line, "TRLR must have no substructures")
    # xref table
    defined = {}
    for r in roots:
        if r.xref:
            if r.xref in defined:
                err(r.line, "duplicate xref_id %s (first at line %d)" % (r.xref, defined[r.xref]))
            defined[r.xref] = r.line
        if r.tag not in KNOWN_TOP:
            err(r.line, "unknown level-0 record tag %s" % r.tag)
        if r.tag in ("INDI", "FAM", "SOUR", "SUBM", "REPO", "OBJE", "NOTE") and not r.xref:
            err(r.line, "%s record has no xref_id" % r.tag)
    used = collections.Counter()
    PTR = re.compile(r"^@[^@\s]+@$")

    def scan(n):
        if n.value and PTR.match(n.value):
            used[n.value] += 1
            if n.value not in defined:
                err(n.line, "%s points at %s, which is not defined anywhere in the file"
                    % (n.path(), n.value))
        for s in n.subs:
            scan(s)
    for r in roots:
        scan(r)
    for x, ln in sorted(defined.items(), key=lambda kv: kv[1]):
        if used[x] == 0 and x != "@SUB1@":
            warn(ln, "xref %s is defined but never referenced" % x)
    # grammar walk
    for r in roots:
        validate(r, r.tag)
    # FAMC / FAMS reciprocity + role/sex agreement
    byid = {r.xref: r for r in roots if r.xref}
    for r in roots:
        if r.tag == "INDI":
            for f in r.sub("FAMC"):
                fam = byid.get(f.value)
                if fam and r.xref not in [c.value for c in fam.sub("CHIL")]:
                    err(f.line, "%s FAMC %s but that FAM has no CHIL %s (broken reciprocal link)"
                        % (r.xref, f.value, r.xref))
            for f in r.sub("FAMS"):
                fam = byid.get(f.value)
                if fam and r.xref not in [c.value for c in fam.sub("HUSB") + fam.sub("WIFE")]:
                    err(f.line, "%s FAMS %s but that FAM lists it as neither HUSB nor WIFE" % (r.xref, f.value))
        if r.tag == "FAM":
            for c in r.sub("CHIL"):
                ind = byid.get(c.value)
                if ind and r.xref not in [x.value for x in ind.sub("FAMC")]:
                    err(c.line, "%s CHIL %s but that INDI has no FAMC %s" % (r.xref, c.value, r.xref))
            for role, want in (("HUSB", "M"), ("WIFE", "F")):
                for h in r.sub(role):
                    ind = byid.get(h.value)
                    if ind is None:
                        continue
                    if r.xref not in [x.value for x in ind.sub("FAMS")]:
                        err(h.line, "%s %s %s but that INDI has no FAMS %s" % (r.xref, role, h.value, r.xref))
                    sx = ind.sub("SEX")
                    if sx and sx[0].value not in (want, "U", "X", "N"):
                        warn(h.line, "%s %s %s: that individual has SEX %s" % (r.xref, role, h.value, sx[0].value))
    # media existence
    base = os.path.dirname(os.path.abspath(path))
    missing = 0
    for r in roots:
        def m(n):
            nonlocal missing
            if n.tag == "FILE" and n.value and not n.value.startswith(("http", "file:")):
                p = os.path.join(base, n.value.replace("/", os.sep))
                if not os.path.exists(p):
                    missing += 1
                    warn(n.line, "OBJE>FILE %r does not exist relative to the .ged" % n.value)
            for s in n.subs:
                m(s)
        m(r)
    print("=" * 78)
    print("STRICT 5.5.1 VALIDATOR (hand-written, not a third-party library)")
    print("file:", path)
    print("level-0 records:", len(roots), " lines:", len(nodes))
    print("ERRORS  :", len(ERRORS))
    print("WARNINGS:", len(WARNINGS))
    print("=" * 78)
    agg = collections.Counter()
    for ln, m_ in ERRORS:
        agg[re.sub(r"@[A-Z0-9]+@", "@X@", re.sub(r"'[^']*'", "'..'", m_))[:110]] += 1
    print("--- ERRORS (first 40 verbatim) ---")
    for ln, m_ in ERRORS[:40]:
        print("  line %5d: %s" % (ln, m_))
    if len(ERRORS) > 40:
        print("  ... %d more" % (len(ERRORS) - 40))
    print("--- error classes ---")
    for k, v in agg.most_common():
        print("  %5d  %s" % (v, k))
    wagg = collections.Counter()
    for ln, m_ in WARNINGS:
        wagg[re.sub(r"@[A-Z0-9]+@", "@X@", re.sub(r"'[^']*'", "'..'", m_))[:110]] += 1
    print("--- WARNINGS (first 25 verbatim) ---")
    for ln, m_ in WARNINGS[:25]:
        print("  line %5d: %s" % (ln, m_))
    if len(WARNINGS) > 25:
        print("  ... %d more" % (len(WARNINGS) - 25))
    print("--- warning classes ---")
    for k, v in wagg.most_common():
        print("  %5d  %s" % (v, k))
    print("missing media files:", missing)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else r"C:\users\derek\hunter-knotts\record\hunter-knotts.ged")
