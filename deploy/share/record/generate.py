#!/usr/bin/env python3
"""
generate.py — build the ENTIRE card array from the database. Nothing is patched.

This replaces render_main.py, which read the page's existing cards and edited
them in place. That design required two stores to agree and nothing forced them
to. Every failure of 30-31 Aug 2026 lived on that seam:

    the sourced block written in tags the site strips        (raw markup on 101 cards)
    the renderer with no branch that could create a card     (3 ancestors invisible)
    a tier code taken for sex                                (a confirmed man shown "Unverified")
    a life-span field filled with a trade                    ("miller of the Wienenmuehl")
    counts typed by hand at Rev 186                          (page said 98, chart had 101)
    twelve relatives with no ahn and nowhere to stand        (invisible entirely)

None of those is possible here, because there is nothing to keep in step. The
page's shell — its CSS, its layout engine, its drawer — is kept exactly as it
is. Everything inside `var P = [...]` is produced fresh from persons.json,
events.json, sources.json and conflicts.json on every run.

The site's own constraints are honoured explicitly, in one place:
    det  is rendered through rich(), which permits ONLY <b> <i> <br>
    t    is a confidence tier: c p u f l e — never anything else
    yr   is the life span printed under the name
    docs is [path, caption]; the site draws the thumbnail itself
"""
import html, json, os, re, sys
from datetime import datetime, timezone

ROOT = os.environ.get("HK_ROOT") or os.path.dirname(os.path.abspath(__file__))
REC, OUT = os.path.join(ROOT, "record"), os.path.join(ROOT, "out")
SHELL = os.environ.get("HK_SHELL") or os.path.join(ROOT, "snap", "main", "index.html")

persons = json.load(open(f"{OUT}/persons_joined.json"))
events = json.load(open(f"{REC}/events.json"))
sources = json.load(open(f"{REC}/sources.json"))
conflicts = json.load(open(f"{REC}/conflicts.json"))
# The legacy research prose lives in its own file so persons.json stays small
# enough for a session to load whole. Keyed by person id.
prose = json.load(open(f"{REC}/prose.json")) if os.path.exists(f"{REC}/prose.json") else {}
src_by_id = {s["id"]: s for s in sources}

VALID_T = {"c", "p", "u", "f", "l", "e"}
UPGRADED = []
ALLOWED_TAGS = {"b", "i", "br"}


def esc(t):
    return html.escape(str(t or ""))


def events_for(p):
    return [e for e in events
            if not e.get("subject_is_not_a_person")
            and (e.get("person_id") == p["id"]
                 or (e.get("person_ahn") is not None and e.get("person_ahn") in p["ahn"]))]


def open_conflict_ahns():
    """Ahnentafel numbers of people with at least one UNRESOLVED conflict.

    Thirty-five conflicts were open and NOT ONE was visible on the chart: the
    warning text lives in the drawer, so a person with a contradiction in their
    evidence looked identical to one without until you clicked them. On a
    record whose whole point is surfacing conflicts rather than hiding them,
    that was the wrong default.
    """
    out = set()
    for c in conflicts:
        if "RESOLVED" in str(c.get("status", "")).upper():
            continue
        a = c.get("subject_ahn")
        if a is not None:
            out.add(a)
    return out


OPEN_CONFLICT = None


def tier(p):
    """The confidence label the card shows.

    CORRECTED 31 Aug 2026 on Derek's correction. Earlier versions of this
    function called the existing tiers "human judgements" and protected them on
    that basis. THEY ARE NOT HUMAN JUDGEMENTS. Derek has never edited a card:
    the published file carries zero notes, zero added cards and zero tiers
    marked as his, and the site's editor writes to browser storage that can
    never reach the published data. Every tier was set by an earlier Claude
    session.

    So the rule is not "defer to the human". It is:
      * evidence may RAISE a grade — a document outranks an earlier opinion;
      * evidence may never LOWER one — not having read someone's documents yet
        is not the same as having looked and found nothing. A first attempt at
        this dropped 44 people from probable to unverified on nothing but my
        own backlog, and was caught before it shipped;
      * 'f' (candidate, not accepted) and 'l' (living) are untouched: the first
        is an open question with a test written on the card, the second is a
        privacy rule.
    """
    ORDER = {"u": 0, "p": 1, "c": 2}
    was = (p.get("page") or {}).get("t")
    if was in ("f", "l", "e"):
        return was
    if p.get("living"):
        return "l"
    g = {str(e.get("confidence") or "") for e in events_for(p)}
    # A parentage event is filed to the CHILD but ESTABLISHES the parents.
    for e in events:
        if e.get("type") != "parentage":
            continue
        for nm in (e.get("parents") or []):
            toks = [t.strip(",") for t in nm.split() if len(t) > 3 and t.lower() != "née"]
            if toks and all(t in p["name"] for t in toks[:2]):
                g.add(str(e.get("confidence") or ""))
    if any(x.startswith("CONFIRMED") for x in g):
        found = "c"
    elif any(x.startswith("PROBABLE") for x in g):
        found = "p"
    else:
        found = "u"
    prior = was if was in ORDER else "u"
    if ORDER[found] > ORDER[prior]:
        UPGRADED.append((p["ahn"][0] if p["ahn"] else "-", p["name"], prior, found))
        return found
    return prior

def life_span(p):
    """Dates under the name. A deliberate word like 'candidate' is kept."""
    was = (p.get("page") or {}).get("yr")
    # 18 Sep 2026: the second test used to be `or was.strip()`, so ANY non-empty
    # legacy string won - including the pure placeholder "? - ?". That placeholder
    # then beat a birth or death year derived from a registered event, which is
    # rule 15(a)'s exact failure: a card saying nothing is known while a document
    # giving the date sits underneath it. Found when a death date was registered
    # for a person whose card would still have printed "? - ?".
    # A DELIBERATE WORD IS STILL KEPT - that is what the docstring above promises
    # and six cards rely on it ("candidate", "two candidates"). The distinction is
    # information, not emptiness: a value with no digit AND no letter says nothing
    # and must not outrank a fact. Measured before changing: 7 cards have a
    # digit-free page.yr, 6 are deliberate words, 1 was hiding a real date.
    if was and (any(c.isdigit() for c in was) or any(c.isalpha() for c in was)):
        return was
    def y(f):
        m = re.match(r"(\d{4})", str((f or {}).get("date") or ""))
        return m.group(1) if m else None
    # A death recorded as a RANGE — "1741/1776", meaning dead by 1776 — must not
    # print as "d. 1741". The bound is the useful fact and the only honest one.
    dd = p.get("death") or {}
    if dd.get("precision") == "range" and "/" in str(dd.get("date") or ""):
        end = str(dd["date"]).split("/")[1][:4]
        bb = y(p.get("birth"))
        return f"b. {bb} \u00b7 d. before {end}" if bb else f"d. before {end}"
    b, d = y(p.get("birth")), y(p.get("death"))
    if b and d: return f"{b} \u2013 {d}"
    if b: return f"b. {b}"
    if d: return f"d. {d}"
    m = y(p.get("marriage"))
    if m:
        return f"m. {m}"
    # A person may have no dated event and still have something known about
    # when they lived. Petrus Bruenner and his wife are recorded as already
    # dead in 1776 — "quondam" and "p:m:" — which persons.json carries in
    # life_string. The renderer ignored it and printed "dates not yet
    # established" over the top of a fact the record actually holds.
    ls = (p.get("life_string") or "").strip()
    if ls:
        return ls
    return "dates not yet established"


def fact(label, f, quote=None):
    if not f: return ""
    d = f.get("date") or ""
    if f.get("precision") == "range" and "/" in str(d):
        # "1741/1776" means dead BY 1776, not dead across 35 years. Rendering it
        # as "1741 – 1776" told the reader something the record does not say.
        # 4 Sep 2026: "1777-02-06/1777-06" was rendered "before 1777" — a window that
        # STARTS in 1777 became "before 1777". Say the window the record holds.
        lo, hi = str(d).split("/", 1)
        d = f"between {lo} and {hi}" if lo else f"by {hi}"
    place = f" \u00b7 {esc(f['place'])}" if f.get("place") else ""
    grade = (f.get("confidence") or "").split(" (")[0]
    line = f"<b>{label}</b> {esc(d)}{place}{f' <i>{esc(grade)}</i>' if grade else ''}"
    # SHOW WHAT THE DOCUMENT SAYS, not just the conclusion drawn from it. Births,
    # marriages and deaths displayed only a summary line — "Married 1904-08-10 ·
    # Muncie · CONFIRMED" — while every other event type showed its quote. The
    # evidence for the most important facts on the chart was the only evidence
    # not visible on the card.
    if quote:
        line += f" \u2014 {esc(quote[:240])}"
    return line + "<br>"


def det_for(p, rev):
    """The card text. ONLY <b> <i> <br> — the site strips everything else."""
    if p.get("living"):
        body = "<i>Living \u2014 name and relationship only.</i><br>"
    else:
        def _q(kind):
            f = p.get(kind) or {}
            eid = f.get("event_id")
            ev = next((e for e in events if e.get("event_id") == eid), None)
            return (ev or {}).get("quote")
        body = "".join(fact(l, p.get(k), _q(k)) for k, l in
                       (("birth", "Born"), ("marriage", "Married"),
                        ("death", "Died"), ("burial", "Buried")))
        shown = {(p.get(k) or {}).get("event_id") for k in ("birth", "marriage", "death", "burial")}
        for e in sorted(events_for(p), key=lambda x: x.get("date") or ""):
            # A person may marry more than once, or have a second burial record.
            # build.py picks ONE best event per kind for the summary lines, and
            # the rest were silently dropped from the card. Grover Knotts was
            # widowed in 1949 and remarried in 1951; only the 1904 marriage
            # showed. Any vital event NOT already displayed is printed here.
            if e["type"] in ("birth", "marriage", "death", "burial"):
                if e.get("event_id") in shown:
                    continue
            if e["type"] in ("method_finding", "negative_search_result"):
                # These describe a SOURCE or a search, not the person. The
                # register's own date range was printing on Petrus Bruenner's
                # card as though it were a fact about his life.
                continue
            body += (f"<b>{esc(e['type'].replace('_',' ').title())}</b> "
                     f"{esc(e.get('date') or '')} \u2014 {esc((e.get('quote') or '')[:260])}<br>")
        # FACTS THAT NAME THIS PERSON AS A PARENT.
        # A parentage event is filed to the CHILD but ESTABLISHES the parents,
        # so the people it puts on the chart had no fact of their own to show.
        # Joannes Bruenner the shepherd graded CONFIRMED and his card read
        # "the reading is not done" — beneath a stamp he earned from the very
        # entry that names him. This is the second half of a fix made once
        # already: tier() was taught to read the parents field; det_for was not.
        # It hits every ancestor who exists only because a descendant's record
        # names them, which is most of the deepest generations.
        def _names_me(nm):
            toks = [t.strip(",") for t in nm.split()
                    if len(t) > 3 and t.lower() not in ("née", "nee")]
            return bool(toks) and all(t in p["name"] for t in toks[:2])

        for e in events:
            if e.get("type") != "parentage":
                continue
            if not any(_names_me(nm) for nm in (e.get("parents") or [])):
                continue
            if e.get("person_ahn") in p["ahn"]:
                continue          # already shown above as their own event
            who = e.get("person_name") or "a child"
            who = re.sub(r"\s*\(chart:.*?\)", "", who).strip()
            grade = str(e.get("confidence") or "")
            body += (f"<b>Named as parent</b> {esc(e.get('date') or '')} \u2014 in the record "
                     f"establishing <i>{esc(who)}</i>"
                     f"{f' <i>{esc(grade)}</i>' if grade else ''}<br>"
                     f"{esc((e.get('quote') or '')[:240])}<br>")

        if not body:
            # "No sourced fact yet recorded" beside a filed document reads as a
            # contradiction — Derek saw exactly that on Petrus Bruenner. The two
            # statements are about different things: no FACT has been extracted,
            # though DOCUMENTS may be attached. Say which.
            if p["source_ids"]:
                body = ("<i>No fact has yet been read out of the document(s) filed below. "
                        "The evidence is here; the reading is not done.</i><br>")
            else:
                body = "<i>No sourced fact yet recorded, and no document filed.</i><br>"
        for c in conflicts:
            if c.get("subject_ahn") in p["ahn"] and "RESOLVED" not in str(c.get("status","")).upper():
                body += f"\u26a0 <b>{esc(c['conflict_id'])}</b> {esc(c.get('question') or '')}<br>"
    n = len(p["source_ids"])
    body += (f"<i>{n} document{'s' if n != 1 else ''} filed below.</i><br>" if n
             else "<i>No document filed to this person yet.</i><br>")
    head = (f"SOURCED RECORD: rebuilt Rev {rev}, "
            f"{datetime.now(timezone.utc).strftime('%d %b %Y')}<br>")
    # keyed by ahn: a permanent number. Person ids are minted at build time
    # and change, which silently orphaned the prose once already today.
    legacy = prose.get(str(p["ahn"][0]), "") if p["ahn"] else ""
    return head + body + "\u2014 END SOURCED RECORD \u2014\n\n" + legacy


def main():
    shell = open(SHELL, encoding="utf-8", errors="replace").read()
    a = shell.index("[", shell.find("var P = ["))
    depth = 0; instr = False; esc_ = False
    for k in range(a, len(shell)):
        c = shell[k]
        if esc_: esc_ = False; continue
        if c == "\\": esc_ = True; continue
        if c == '"': instr = not instr; continue
        if instr: continue
        if c == "[": depth += 1
        elif c == "]":
            depth -= 1
            if depth == 0:
                b = k + 1; break
    rev = max([int(x) for x in re.findall(r"Rev\.?\s*#?\s*(\d{1,4})", shell)] or [187]) + 1

    charted = sorted([p for p in persons if p["ahn"]], key=lambda x: x["ahn"][0])
    collat = [p for p in persons if not p["ahn"]]

    # every collateral is hung on the ancestor whose documents overlap theirs
    hang = {}
    for c in collat:
        t = None
        if c.get("father_id"):
            t = next((x for x in charted if x["id"] == c["father_id"]), None)
        if t is None:
            best, sc = None, 0
            for x in charted:
                n = len(set(c["source_ids"]) & set(x["source_ids"]))
                if n > sc: best, sc = x, n
            t = best
        if t:
            hang.setdefault(t["ahn"][0], []).append(c)

    global OPEN_CONFLICT
    OPEN_CONFLICT = open_conflict_ahns()
    P = []
    for p in charted:
        pg = p.get("page") or {}
        card = {"id": pg.get("id") or f"p{p['ahn'][0]}",
                "ahn": p["ahn"][0], "nm": p["name"],
                "yr": life_span(p), "t": tier(p), "det": det_for(p, rev)}
        # Thirty-five conflicts were open and none was visible on the chart:
        # the warning text only appears inside the drawer, so a person with a
        # contradiction in their evidence looked exactly like one without.
        if p["ahn"][0] in OPEN_CONFLICT:
            card["cf"] = 1
        docs = list(pg.get("docs") or [])
        seen = {d[0] for d in docs}
        for sid in p["source_ids"]:
            s_ = src_by_id.get(sid)
            if s_ and s_.get("on_server") and sid not in seen:
                docs.append([sid, (s_.get("caption") or sid)[:220]]); seen.add(sid)
        if docs: card["docs"] = docs
        col = list(pg.get("col") or [])
        for c in hang.get(p["ahn"][0], []):
            if not any(x and x[0] == c["name"] for x in col):
                col.append([c["name"], c.get("life_string") or "",
                            f"{len(c['source_ids'])} document(s) filed"])
        if col: card["col"] = col
        for k in ("kin", "sum", "mark", "src", "nt"):
            if pg.get(k): card[k] = pg[k]
        P.append(card)

    # ---- refuse to emit anything the site cannot render
    bad = []
    for c in P:
        tags = {t.lower().strip("/ ") for t in re.findall(r"<\s*([^>]{1,14}?)\s*/?>", c["det"])}
        if tags - ALLOWED_TAGS or "<!--" in c["det"]:
            bad.append((c["ahn"], sorted(tags - ALLOWED_TAGS)[:3]))
        if c["t"] not in VALID_T:
            bad.append((c["ahn"], f"tier {c['t']}"))
    if bad:
        sys.exit(f"ABORT: {len(bad)} cards carry output this site cannot render: {bad[:4]}")

    h = shell[:a] + json.dumps(P, ensure_ascii=False) + shell[b:]

    # generation columns grow with the record
    deepest = max(c["ahn"] for c in P)
    ncols = max(9, int(deepest).bit_length())
    def ROMAN_(n):
        """Roman numeral for any n. The previous version was a literal list of
        sixteen, so a seventeenth generation would have raised IndexError and
        killed the build — a hard ceiling hiding inside what looked like data.
        Derek asked for infinitely expandable; a list is not that."""
        vals = ((1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"),
                (90, "XC"), (50, "L"), (40, "XL"), (10, "X"), (9, "IX"),
                (5, "V"), (4, "IV"), (1, "I"))
        out = ""
        for v, sym in vals:
            while n >= v:
                out += sym
                n -= v
        return out
    class _R:
        def __getitem__(self, i): return ROMAN_(i + 1)
    ROMAN = _R()
    labels = ["GEN I", "GEN II \u2014 PARENTS", "GEN III \u2014 GRANDPARENTS",
              "GEN IV \u2014 GREAT-GRANDPARENTS", "GEN V \u2014 2\u00d7 GREAT",
              "GEN VI \u2014 3\u00d7 GREAT", "GEN VII \u2014 4\u00d7 GREAT",
              "GEN VIII \u2014 5\u00d7 GREAT", "GEN IX \u2014 6\u00d7 GREAT"]
    while len(labels) < ncols:
        labels.append(f"GEN {ROMAN[len(labels)]} \u2014 {len(labels)-2}\u00d7 GREAT")
    # MATCH ANY CAP, NOT ONE LITERAL. These were exact-string replacements
    # against "Math.min(8," and "Wd=PADL+8*COLW". They work today only because
    # the shell is a frozen pristine copy that still says 8. Refresh that shell
    # from a deployed page and every one of them becomes a silent no-op — the
    # chart would cap itself again with nothing failing. Regex, and verified
    # after the fact.
    h = re.sub(r"function colOf\(a\)\{return Math\.min\(\d+,\s*Math\.floor\(Math\.log2\(a\)\)\)\}",
               "function colOf(a){return Math.floor(Math.log2(a))}", h)
    h = h.replace("function colOf(a){return Math.min(8,Math.floor(Math.log2(a)))}",
                  "function colOf(a){return Math.floor(Math.log2(a))}")
    # THE BOARD WIDTH IS HARD-CODED TO EIGHT COLUMNS.
    # colOf was uncapped and the labels were generated, but the container the
    # cards sit in is sized "PADL + 8*COLW + CW + 30". Generation X is placed in
    # column 9, past the right edge, so the cards existed in the array, were
    # positioned by layout(), and were then clipped out of view. Derek said the
    # sites did not show the work. He was right and every check I had said the
    # data was fine — because the data WAS fine. It was the container.
    h = re.sub(r"Wd=PADL\+\d+\*COLW\+CW\+30", f"Wd=PADL+{ncols - 1}*COLW+CW+30", h)

    # THE CARDS CARRY NO AHNENTAFEL NUMBER AND NO CONFLICT MARK.
    # Search needs the generation, and thirty-five open conflicts were invisible
    # on the chart because the warning text only appears inside the drawer.
    # Both are added where the shell emits the card.
    h = h.replace(
        '\'" role="button" tabindex="0" data-id="\'+p.id+\'" style="left:\'',
        '\'" role="button" tabindex="0" data-id="\'+p.id+\'" data-ahn="\'+p.ahn+\'"'
        '\' + (p.cf?" title=\\"Unresolved conflict in this person\\u2019s record\\"":"") + \''
        ' style="left:\'')
    h = h.replace(
        '\'<div class="card\'+(v.t==="f"?" cand":"")+\'"',
        '\'<div class="card\'+(v.t==="f"?" cand":"")+(p.cf?" hascf":"")+\'"')
    h = h.replace(
        '+(p.mark?\'<span class="mark">\u2605</span>\':"")',
        '+(p.mark?\'<span class="mark">\u2605</span>\':"")'
        '+(p.cf?\'<span class="cfmark">\u26a0</span>\':"")')

    # THE JUMP-TO-GENERATION BAR IS HARD-CODED IN THE HTML, ENDING AT
    # 'IX · frontier'. It is the first thing on the page and the thing Derek
    # actually looks at, and it kept saying the record stopped at generation IX
    # while generation X sat on the chart. Third hard-coded ceiling found, after
    # colOf and the board width. Rebuild it from the column count.

    # ---------------------------------------------------------------- zoom UI
    # Derek asked for zoom because the board is 2,600 x 6,250 pixels and no
    # screen shows it. Three things had to hold together:
    #   * the connectors are an SVG INSIDE #board, so a transform on the board
    #     scales cards and wires together and nothing has to be redrawn;
    #   * the jump buttons scroll by pixel arithmetic (PADL + c*COLW), which is
    #     wrong the moment a scale is applied — so the handler is replaced with
    #     one that multiplies by the live scale;
    #   * the jump buttons only ever moved SIDEWAYS. Generations X and XI sit
    #     around y=3,000 on a 6,250-tall board, so on a laptop they were off
    #     the bottom of the screen even when the column was correct. The new
    #     handler centres on the shallowest card actually in that column.
    zoom_css = """
<style id="zoomcss">
#board{transform-origin:0 0;transition:transform .18s ease-out}
.zoomctl{position:fixed;right:16px;bottom:16px;z-index:60;display:flex;gap:4px;align-items:center;
 padding:5px 6px;border-radius:10px;background:rgba(24,23,20,.94);backdrop-filter:blur(6px);
 border:1px solid rgba(217,164,65,.28);box-shadow:0 6px 22px rgba(0,0,0,.45)}
.zoomctl button{font:600 12px/1 system-ui,sans-serif;color:#E8DFC8;background:transparent;
 border:1px solid rgba(217,164,65,.30);border-radius:7px;padding:6px 9px;cursor:pointer}
.zoomctl button:hover{background:rgba(217,164,65,.16)}
.zoomctl .zlvl{font:600 11px/1 ui-monospace,monospace;color:#C9A227;min-width:44px;text-align:center;
 letter-spacing:.04em}
@media print{.zoomctl{display:none}}
</style>"""
    flag_css = """
<style id="cfcss">
.dh .cplink{margin-left:auto;margin-right:8px;font:600 11px/1 system-ui,sans-serif;
 color:#C9A227;background:transparent;border:1px solid rgba(217,164,65,.32);
 border-radius:7px;padding:6px 9px;cursor:pointer}
.dh .cplink:hover{background:rgba(217,164,65,.15)}
.card .cfmark{position:absolute;top:6px;right:7px;font:700 11px/1 system-ui,sans-serif;
 color:#8C3B2E;letter-spacing:0;opacity:.9;pointer-events:none}
.card.hascf{box-shadow:inset 0 0 0 1.5px rgba(140,59,46,.42)}
#findwrap{display:flex;align-items:center;gap:6px;margin-left:14px}
#findbox{font:500 12px/1 system-ui,sans-serif;color:#E8DFC8;background:rgba(0,0,0,.28);
 border:1px solid rgba(217,164,65,.30);border-radius:7px;padding:6px 9px;width:190px}
#findbox::placeholder{color:rgba(232,223,200,.45)}
#findhits{position:absolute;top:100%;left:0;z-index:70;background:#12161C;
 border:1px solid rgba(217,164,65,.3);border-radius:9px;margin-top:5px;min-width:270px;
 max-height:320px;overflow:auto;box-shadow:0 10px 30px rgba(0,0,0,.55);display:none}
#findhits button{display:block;width:100%;text-align:left;background:transparent;border:0;
 color:#E8DFC8;font:500 12px/1.35 system-ui,sans-serif;padding:8px 11px;cursor:pointer}
#findhits button:hover{background:rgba(217,164,65,.15)}
#findhits .g{color:#C9A227;font:600 10px/1 ui-monospace,monospace;letter-spacing:.05em}
</style>"""
    zoom_html = """
<div class="zoomctl" role="group" aria-label="Zoom">
 <button id="zout" title="Zoom out (Ctrl and minus)" aria-label="Zoom out">&minus;</button>
 <span class="zlvl" id="zlvl">100%</span>
 <button id="zin" title="Zoom in (Ctrl and plus)" aria-label="Zoom in">+</button>
 <button id="zfit" title="Fit the whole tree on screen">Fit</button>
 <button id="zreset" title="Back to full size">100%</button>
</div>"""
    find_js = """
<script>
(function(){
  // FIND A PERSON. With 114 cards and eleven generations there was no way to
  // locate someone by name \u2014 you had to know which column they sat in and
  // scroll to them.
  var box=document.getElementById("findbox"), hits=document.getElementById("findhits");
  if(!box||!hits) return;
  var GEN=["I","II","III","IV","V","VI","VII","VIII","IX","X","XI","XII","XIII","XIV","XV","XVI"];
  function cards(){ return [].slice.call(document.querySelectorAll("#board .card")); }
  function nameOf(el){ var n=el.querySelector(".nm"); return (n?n.textContent:el.textContent).trim(); }
  // FOLD ACCENTS. Half this tree is German and typing "Brunner" returned
  // nothing while "Br\u00fcnner" returned nine \u2014 the names carry umlauts and
  // Derek's keyboard does not. Also folds the curly quotes in names like
  // Mary \u201cPolly\u201d Murphy so a plain apostrophe or none at all matches.
  function fold(x){
    return x.normalize("NFD").replace(/[\u0300-\u036f]/g,"")
            .replace(/[\u2018\u2019]/g,"'").replace(/[\u201c\u201d]/g,'"')
            .replace(/\u00df/g,"ss").toLowerCase();
  }
  function show(list){
    hits.innerHTML="";
    if(!list.length){hits.style.display="none";return;}
    list.slice(0,14).forEach(function(el){
      var b=document.createElement("button");
      var g=Math.floor(Math.log2(Math.max(1,+(el.getAttribute("data-ahn")||1))))+1;
      b.innerHTML='<span class="g">GEN '+(GEN[g-1]||g)+'</span>&nbsp; '+nameOf(el).slice(0,46);
      b.onclick=function(){
        if(window.__applyZoom) window.__applyZoom(1);
        var mn=document.querySelector("main");
        mn.scrollTo({left:Math.max(0,el.offsetLeft-mn.clientWidth/2+103),behavior:"smooth"});
        var head=mn.getBoundingClientRect().top+window.scrollY;
        window.scrollTo({top:Math.max(0,head+el.offsetTop-window.innerHeight/2+48),behavior:"smooth"});
        setTimeout(function(){el.click();},420);
        hits.style.display="none"; box.value="";
      };
      hits.appendChild(b);
    });
    hits.style.display="block";
  }
  box.addEventListener("input",function(){
    var q=box.value.trim();
    if(q.length<2){hits.style.display="none";return;}
    var fq=fold(q);
    show(cards().filter(function(el){return fold(nameOf(el)).indexOf(fq)>=0;}));
  });
  box.addEventListener("keydown",function(e){
    if(e.key==="Escape"){hits.style.display="none";box.blur();}
    if(e.key==="Enter"){var b=hits.querySelector("button"); if(b) b.click();}
  });
  document.addEventListener("click",function(e){
    if(!e.target.closest("#findwrap")) hits.style.display="none";
  });
})();
</script>"""
    zoom_js = """
<script>
(function(){
  var bd=document.getElementById("board"), mn=document.querySelector("main");
  if(!bd||!mn) return;
  var BW=bd.offsetWidth, BH=bd.offsetHeight, z=1, MIN=0.06, MAX=2;
  // MIN was 0.15. Fitting a 2,602 x 6,248 board into a 1,889 x 650 viewport
  // needs 0.104, so Fit silently did nothing on a laptop. The floor must sit
  // below what Fit asks for, or the button is decorative.
  var lvl=document.getElementById("zlvl");
  function apply(nz, anchorX, anchorY){
    nz=Math.min(MAX,Math.max(MIN,nz));
    // keep the point under the cursor (or the viewport centre) steady
    var ax=(anchorX==null? mn.scrollLeft+mn.clientWidth/2 : anchorX);
    var ay=(anchorY==null? window.scrollY+window.innerHeight/2 : anchorY);
    var bx=ax/z, by=ay/z;
    z=nz;
    // CENTRE THE BOARD WHEN IT IS NARROWER THAN THE SCREEN.
    // The board is roughly 2,600 wide and 6,250 tall, so Fit is always
    // constrained by HEIGHT: at 10% the tree is only ~270px wide inside a
    // 1,900px window and sat jammed against the left edge. When the scaled
    // board is narrower than the viewport there is nothing to scroll to, so
    // translating it costs nothing and the jump arithmetic below is unaffected
    // (that offset is zero whenever the board overflows and scrolling matters).
    var offX=Math.max(0,(mn.clientWidth-BW*z)/2);
    bd.style.transform="translateX("+offX+"px) scale("+z+")";
    // the transform does not change layout, so the scroll box must be told
    mn.style.minWidth=Math.ceil(BW*z+offX*2)+"px";
    bd.style.marginBottom=Math.max(0,Math.ceil(BH*z)-BH)+"px";
    if(lvl) lvl.textContent=Math.round(z*100)+"%";
    mn.scrollLeft=bx*z-(mn.clientWidth/2);
    window.scrollTo({top:Math.max(0,by*z-window.innerHeight/2)});
    window.__zoom=z;
  }
  window.__applyZoom=apply;
  function on(id,fn){
    var el=document.getElementById(id); if(!el) return;
    el.onclick=fn;
    el.addEventListener("click",fn);        // belt and braces: a bare onclick
    el.addEventListener("pointerup",function(e){e.preventDefault();fn();});
  }
  function measure(){ var t=bd.style.transform; bd.style.transform="none";
    BW=bd.offsetWidth; BH=bd.offsetHeight; bd.style.transform=t; }
  on("zin",function(){apply(z*1.25);});
  on("zout",function(){apply(z/1.25);});
  on("zreset",function(){apply(1);});
  on("zfit",function(){
    measure();                              // the board grows with the record
    var head=mn.getBoundingClientRect().top+window.scrollY;
    var availH=window.innerHeight-head-28, availW=mn.clientWidth-16;
    apply(Math.min(availW/BW, availH/BH));
    mn.scrollLeft=0; window.scrollTo({top:0});
  });
  // Ctrl/Cmd + wheel, and trackpad pinch, which arrives as a wheel with ctrlKey
  mn.addEventListener("wheel",function(e){
    if(!e.ctrlKey&&!e.metaKey) return;
    e.preventDefault();
    apply(z*(e.deltaY<0?1.12:1/1.12), mn.scrollLeft+e.clientX, window.scrollY+e.clientY);
  },{passive:false});
  // FIT GOES STALE WHEN THE WINDOW CHANGES SIZE. If the tree was fitted and
  // the window is then resized, the scale no longer fits. Recompute, but only
  // when the user actually chose Fit — never override a zoom they set by hand.
  var fitted=false;
  var _zfit=document.getElementById("zfit");
  if(_zfit) _zfit.addEventListener("click",function(){fitted=true;});
  ["zin","zout","zreset"].forEach(function(id){
    var el=document.getElementById(id); if(el) el.addEventListener("click",function(){fitted=false;});
  });
  var rt=null;
  window.addEventListener("resize",function(){
    if(!fitted) return;
    clearTimeout(rt);
    rt=setTimeout(function(){ var b=document.getElementById("zfit"); if(b) b.click(); },180);
  });
  // AT FIT THE CARDS ARE ABOUT 21x10 PIXELS \u2014 legible as a shape, not as
  // text. Double-clicking one returns to full size centred on that person, so
  // there is a way back from the overview without hunting.
  // DEEP LINKS. There was no way to send a relative a link to one person \u2014
  // any URL opened at generation I and they had to hunt. Opening a card now
  // writes #p<id> into the address bar, and a URL carrying one opens on that
  // person. The hash is written with replaceState so the back button still
  // walks the pages you visited, not every card you clicked.
  (function(){
    function goTo(id, open){
      var el=document.querySelector('#board .card[data-id="'+id+'"]');
      if(!el) return false;
      var mn=document.querySelector("main");
      mn.scrollTo({left:Math.max(0,el.offsetLeft-mn.clientWidth/2+103)});
      var head=mn.getBoundingClientRect().top+window.scrollY;
      window.scrollTo({top:Math.max(0,head+el.offsetTop-window.innerHeight/2+48)});
      if(open) setTimeout(function(){el.click();},260);
      return true;
    }
    window.__goToPerson=goTo;
    // a copy-link button inside the drawer, so sharing one person is one click
    var dh=document.querySelector("#drawer .dh");
    if(dh && !dh.querySelector(".cplink")){
      var b=document.createElement("button");
      b.className="cplink"; b.textContent="Copy link";
      b.title="Copy a link that opens this person";
      b.onclick=function(){
        var u=location.origin+location.pathname+location.hash;
        if(navigator.clipboard) navigator.clipboard.writeText(u);
        var old=b.textContent; b.textContent="Copied"; setTimeout(function(){b.textContent=old;},1400);
      };
      var closeBtn=dh.querySelector("button");
      if(closeBtn) dh.insertBefore(b,closeBtn); else dh.appendChild(b);
    }
    bd.addEventListener("click",function(e){
      var card=e.target.closest(".card"); if(!card) return;
      var id=card.getAttribute("data-id"); if(!id) return;
      try{history.replaceState(null,"","#"+id);}catch(err){}
    });
    var sc=document.getElementById("drawerscrim");
    if(sc) sc.addEventListener("click",function(){
      try{history.replaceState(null,"",location.pathname+location.search);}catch(err){}
    });
    if(location.hash.length>1){
      var want=location.hash.slice(1);
      setTimeout(function(){goTo(want,true);},350);
    }
  })();

  bd.addEventListener("dblclick",function(e){
    var card=e.target.closest(".card"); if(!card) return;
    e.preventDefault();
    var L=card.offsetLeft, T=card.offsetTop;
    apply(1);
    mn.scrollTo({left:Math.max(0,L-mn.clientWidth/2+103), behavior:"smooth"});
    var head=mn.getBoundingClientRect().top+window.scrollY;
    window.scrollTo({top:Math.max(0,head+T-window.innerHeight/2+48), behavior:"smooth"});
  });

  document.addEventListener("keydown",function(e){
    if(!(e.ctrlKey||e.metaKey)) return;
    if(e.key==="="||e.key==="+"){e.preventDefault();apply(z*1.25);}
    else if(e.key==="-"){e.preventDefault();apply(z/1.25);}
    else if(e.key==="0"){e.preventDefault();apply(1);}
  });
})();
(function(){
  // REPLACE THE JUMP HANDLER. The original scrolled to PADL + c*COLW with no
  // regard for zoom, and never scrolled VERTICALLY — so generations X and XI,
  // which sit near y=3000 on a 6250-tall board, stayed off the bottom of the
  // screen even when the column was right.
  var nav=document.getElementById("gennav"); if(!nav) return;
  var fresh=nav.cloneNode(true); nav.parentNode.replaceChild(fresh,nav);
  fresh.addEventListener("click",function(e){
    var b=e.target.closest("button[data-c]"); if(!b) return;
    var c=+b.getAttribute("data-c");
    var mn=document.querySelector("main"), bd=document.getElementById("board");
    if(!mn||!bd) return;
    var z=window.__zoom||1;
    var COLW=236, PADL=6;
    var x0=PADL+c*COLW;
    // the shallowest card actually standing in this column. The cards carry
    // data-id, NOT data-ahn — a first version of this used [data-ahn] and
    // silently matched nothing, so the vertical scroll would never have fired.
    var best=null;
    bd.querySelectorAll(".card").forEach(function(el){
      var L=el.offsetLeft;
      if(L>=x0-8 && L<x0+COLW-8){ if(best===null||el.offsetTop<best) best=el.offsetTop; }
    });
    mn.scrollTo({left:Math.max(0,x0*z-24), behavior:"smooth"});
    if(best!==null){
      var head=mn.getBoundingClientRect().top+window.scrollY;
      window.scrollTo({top:Math.max(0,head+best*z-90), behavior:"smooth"});
    }
    fresh.querySelectorAll("button[data-c]").forEach(function(x){x.classList.remove("g9");});
    b.classList.add("g9");
  });
})();
</script>"""
    if "zoomctl" not in h:
        h = h.replace("</head>", zoom_css + flag_css + "\n</head>", 1)
        find_html = ('<span id="findwrap" style="position:relative">'
                     '<input id="findbox" type="search" autocomplete="off" '
                     'placeholder="Find a person\u2026" aria-label="Find a person">'
                     '<div id="findhits" role="listbox"></div></span>')
        h = h.replace("</body>", zoom_html + zoom_js + find_js + "\n</body>", 1)

    # THE HINT TEXT NOW MISDESCRIBES THE PAGE. It read "The chart scrolls
    # sideways — these buttons take you there", written when the buttons only
    # moved horizontally and there was no zoom. Both are now untrue.
    h = re.sub(r'(<span class="hint">)[^<]*(</span>)',
               lambda m: m.group(1) + "Jump to any generation, or zoom with the controls at "
                                      "the bottom right \u00b7 Ctrl and scroll to zoom "
                                      "\u00b7 double-click a card to return to full size"
                       + m.group(2), h)

    nav = re.search(r'(<div class="gennav" id="gennav"><b>Jump to generation</b>)(.*?)(<span class="hint")',
                    h, re.S | re.I)
    if nav:
        btns = ""
        for i in range(ncols):
            roman = ROMAN[i]
            last = (i == ncols - 1)
            cls = ' class="g9"' if last else ""
            # NO QUALIFIER ON THE LAST BUTTON. It read "IX · frontier", then
            # "X · deepest so far" — both editorialise about an edge that does
            # not exist. The chart already grows on its own: generation XI
            # appeared as an eleventh column the moment Petrus Bruenner's father
            # was recorded, with nothing in the code touched. The buttons are
            # navigation, so they just carry the numeral.
            label = roman
            btns += f'<button data-c="{i}"{cls}>{label}</button>'
        h = h[:nav.start(2)] + btns + h[nav.end(2):]
        nav_built = ncols
        # THE FIND BOX MUST GO IN AFTER THIS. The nav rebuild above replaces
        # everything between "Jump to generation" and the hint span, so a find
        # box inserted before it is silently deleted — which is exactly what
        # happened on the first attempt.
        # GUARD ON THE MARKUP, NOT THE WORD. A first version tested
        # `"findbox" not in h`, which was already false because the CSS block
        # inserted into <head> mentions #findbox — so the input was never added.
        if 'id="findbox"' not in h:
            find_html = ('<span id="findwrap" style="position:relative;margin-left:14px">'
                         '<input id="findbox" type="search" autocomplete="off" '
                         'placeholder="Find a person\u2026" aria-label="Find a person">'
                         '<div id="findhits" role="listbox"></div></span>')
            h = h.replace('</span></div><main>', '</span>' + find_html + '</div><main>', 1)
            if 'id="findbox"' not in h:
                h = re.sub(r'(<span class="hint">[^<]*</span>)', lambda m: m.group(1) + find_html, h, count=1)
    else:
        nav_built = 0

    m = re.search(r"\[(?:\d+,)*\d+\]\.forEach\(function\(c\)\{var lbl=\[.*?\]\[c\];", h, re.S)
    if m:
        h = (h[:m.start()] + "[" + ",".join(str(i) for i in range(ncols)) + "].forEach(function(c){var lbl=["
             + ",".join(json.dumps(x, ensure_ascii=False) for x in labels) + "][c];" + h[m.end():])

    # evidence gallery, generated
    g0 = h.find('<a href="media/')
    if g0 > 0:
        g1 = h.find(">", h.rfind("</figcaption></a>", 0, h.find("var P = ["))) + 1
        items = []
        for s_ in sorted(sources, key=lambda x: x["id"]):
            if not s_.get("on_server"): continue
            items.append(f'<a href="{esc(s_["id"])}" target="_blank" rel="noopener">'
                         f'<img loading="lazy" src="{esc(s_.get("thumb") or s_["id"])}" alt="">'
                         f'<figcaption>{esc((s_.get("caption") or s_["id"])[:300])}'
                         + (f'<span class="cite">{esc(s_["citation"][:220])}</span>'
                            if s_.get("citation") else "")
                         + "</figcaption></a>")
        h = h[:g0] + "".join(items) + h[g1:]

    n_with = sum(1 for p in charted if p["source_ids"])
    # 2 Sep 2026: front pages show CHART count (what's drawn there);
    # database page shows the full count. Each matches what you see.
    h = re.sub(r'class="cnt-people">\d+', f'class="cnt-people">{len(charted)}', h)
    h = re.sub(r'class="cnt-docs">\d+', f'class="cnt-docs">{sum(1 for s in sources if s.get("on_server"))}', h)
    h = re.sub(r'class="cnt-facts">\d+', f'class="cnt-facts">{len(events)}', h)
    for pat, rep in ((r"\d+ people on the chart", f"{len(charted)} people on the chart"),
                     (r"<b>\d+ carry document images</b>", f"<b>{n_with} carry document images</b>"),
                     (r"<b>\d+ still owed an image</b>", f"<b>{len(charted)-n_with} still owed an image</b>")):
        h = re.sub(pat, rep, h)
    # Bump the revision in the page FURNITURE only. A blanket substitution also
    # rewrote "Rev 183, 28 Aug 2026" inside the research prose, changing a dated
    # historical note into a false one. The card array is left untouched.
    _a = h.index("[", h.find("var P = ["))
    _d = 0; _i = False; _e = False
    for _k in range(_a, len(h)):
        _c = h[_k]
        if _e: _e = False; continue
        if _c == "\\": _e = True; continue
        if _c == '"': _i = not _i; continue
        if _i: continue
        if _c == "[": _d += 1
        elif _c == "]":
            _d -= 1
            if _d == 0: _b = _k + 1; break
    head = re.sub(r"Rev\.?\s*#?\s*1[89][0-9]", f"Rev {rev}", h[:_a])
    tail = re.sub(r"Rev\.?\s*#?\s*1[89][0-9]", f"Rev {rev}", h[_b:])
    h = head + h[_a:_b] + tail
    h = h.replace("media/census_1950_ed3442_sh24.jpg",
                  "media/179_1950_Census_Hazel_Hunter_household_ED34-42_sheet24.jpg")
    h = h.replace("mediacat/c1950_t.jpg",
                  "media/179_1950_Census_Hazel_Hunter_household_ED34-42_sheet24.jpg")

    open(f"{OUT}/index_main.html", "w", encoding="utf-8").write(h)
    print(f"index_main.html GENERATED (not patched) \u2014 Rev {rev}")
    print(f"  cards built from the database : {len(P)}")
    print(f"  collaterals shown on a card   : {sum(len(v) for v in hang.values())} of {len(collat)}")
    print(f"  documents in the gallery      : {len(items) if g0>0 else 0}")
    _cap = re.search(r"Math\.min\(\d+,\s*Math\.floor\(Math\.log2", h)
    _wd = re.search(r"Wd=PADL\+(\d+)\*COLW", h)
    _nb = len(re.findall(r'<button data-c="\d+"', h))
    if _cap:
        raise SystemExit("ABORT: a colOf cap survived into the generated page")
    if not _wd or int(_wd.group(1)) < ncols - 1:
        raise SystemExit(f"ABORT: board sized for {_wd.group(1) if _wd else '?'} but {ncols} columns drawn")
    if _nb < ncols:
        raise SystemExit(f"ABORT: {_nb} nav buttons for {ncols} generations")
    print(f"  generation columns            : {ncols}")
    print(f"  jump-to-generation buttons    : {nav_built}")
    _long = {"u": "unverified", "p": "probable", "c": "confirmed"}
    for a, nm, was, now in UPGRADED:
        print(f"  TIER RAISED   ahn {str(a):<5}{nm[:30]:<32} {_long[was]} -> {_long[now]} on a document")
    carried = sum(len(prose.get(str(p["ahn"][0]), "")) for p in charted if p["ahn"])
    print(f"  research prose carried        : {carried:,} chars from record/prose.json")
    if carried == 0:
        sys.exit("ABORT: no research prose was carried. Refusing to publish a page "
                 "that would silently delete it.")


if __name__ == "__main__":
    main()
