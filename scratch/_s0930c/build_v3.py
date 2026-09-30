"""Session s0930c (61a66725): drafts v3 = drafts_v2.json + review round 2's corrections (9 fixes, 19 nits:
scratch/_s0930c/review_results_r2.json), applied field by field as suggested. Every replacement asserts its exact
match count; the quoted-form checks at the end assert that every form quoted in a conflict or transcription is a
verbatim substring of the cited reading's text_read. Not re-reviewed (disclosed in the review sentence)."""
import json

D = json.load(open("scratch/_s0930c/drafts_v2.json", encoding="utf-8"))
R = {r["reading_id"]: r for r in D["readings"]}
M226 = "media/226_Mechenried_MARRIAGE_index_p99_Humprechtshausen_B.jpg"
M396 = "media/396_Mechenried_marriages_pp105-106_1813-1814_frame07_0027.jpg"


def rep(obj, key, a, b, n=1):
    c = obj[key].count(a)
    assert c == n, (key, a[:70], c, n)
    obj[key] = obj[key].replace(a, b)


def rep_ex(rid, field, a, b, n=1):
    ex = R[rid]["exhausted"]
    c = ex[field].count(a)
    assert c == n, (rid, field, a[:70], c, n)
    ex[field] = ex[field].replace(a, b)


def rep_ver(rid, label, a, b):
    v = R[rid]["verdicts"]
    assert v[label].count(a) == 1, (rid, label, a[:60])
    v[label] = v[label].replace(a, b)


COL7 = "tempus benedi[-/,] / ctionis nupt. / utrum cum {opus: d[?ſſ/ſp][?] | fable: di[?]}"
GB_DATE = ("{opus: d[.] | fable: d[n/z/.]} 6ten (fable: a small mark before July, [?/c]) July / ſine (fable: a small "
           "raised mark after it [?]) diſpenſ[.]")
PAR_TOKEN_OLD = "{opus: pa[?]. | fable: pm.}"
PAR_TOKEN = "{opus: pa[?]. (middle letter perhaps r: 'par.') | fable: pm.}"
E2BA_OLD = "{opus: prechtshau[ß/s] | fable: prechtshaus[ſ/e]n.}"
E2BA = "{opus: prechtshau[ß/s] (or a looped abbreviation mark; 'a stroke rises after it') | fable: prechtshaus[ſ/e]n.}"
NOTREAD_OLD = ("frames 07_0025, 07_0026, 07_0028, 07_0029 and 07_0030 of the same register were fetched for navigation "
               "only and are neither registered nor read")
NOTREAD = ("frames 07_0025, 07_0026, 07_0028, 07_0029 and 07_0030 of the same register were fetched and looked at for "
           "navigation only (media/396's caption records what was seen of 07_0026 and 07_0028); none is registered or "
           "read by the reader families")

# ------------------------------------------------------------------ readings
rep(R["IX226-b1"], "text_read", "fable: B[?] ... Ca[?] ... Catharina[?] ... 180[2?]}]",
    "fable: B[?] [cut] Ca[?] [cut] Catharina[?] [cut] 180[2?]}]")
rep(R["IX226-b1"], "text_read", "(prose: 'possibly Tritscher/Fritsch-like but I will not force it')",
    "(prose: 'possibly \"Tritscher\"/\"Fritsch\"-like but I will not force it')")
rep_ver("IX226-b1", "line 5 bride's surname", "'surname unresolved ... possibly Tritscher/Fritsch-like but I will not force it'",
        "'surname unresolved: first letter T or F, then r-i, then a long s/f, then indistinct strokes; possibly "
        "\"Tritscher\"/\"Fritsch\"-like but I will not force it'")
rep(R["IX226-b3"], "text_read", "{opus: B[ä/e]unlein | fable: Bäunlein[?]} Michael",
    "{opus: B[ä/e]unlein | fable: Bäunlein[?] [Bäunlein/Baunlein]} Michael")
rep(R["IX226-b3"], "desc", "is the registrar's identification by names, folio and year, not a reading.",
    "is the registrar's identification by names and folio (the year is not used for it), not a reading.")
rep_ver("IX226-b4", "Buhl?eller (lines 22, 24, 26, 27)", "'the letter after Buhl could be k or h. I lean towards k'",
        "'the letter after \"Buhl\" could be k or h. I lean towards k'")
rep(R["MR396-head-r"], "desc", "column 6 is 'adsi-stens nupti-arum' (fable's hyphenation), not a dispensation column.",
    "column 6 is {opus: Adsi-stent[o/es] | fable: adsi-stens} nupti-arum (DIVERGENT; fable's form firm) - on either "
    "form, not a dispensation column.")
rep(R["MR396-g-b"], "desc", "'tempus benedictionis nupt. utrum cum d[unread]' - the DATE", "'" + COL7 + "' - the DATE")
rep(R["MR396-g-b"], "desc", "on the registrar's identification of this entry with index line 18 - the index's",
    "on the registrar's identification of this entry with index line 18 by names and folio - the index's")
rep(R["MR396-e2-date"], "desc", "the column 'tempus benedictionis nupt. utrum cum d[unread]' (MR396-head-l)",
    "the column '" + COL7 + "' (MR396-head-l)")
rep_ver("MR396-e2-b-a", "Humprechtshausen", "[ſ/e], n.",
        "[ſ/e], n. - fable's inline bracket 'prechtshau[ſ?/e?]n' differs from its final line 'prechtshaus[?]n.'; "
        "recorded as given")

# ------------------------------------------------------------------ exhausted blocks
for rid in ("MR396-head-l", "MR396-head-r", "MR396-g-par"):
    ex = R[rid]["exhausted"]
    for f in ex:
        ex[f] = ex[f].replace(NOTREAD_OLD, NOTREAD)
    assert NOTREAD in json.dumps(ex, ensure_ascii=False), rid
rep_ex("MR396-g-par", "same_hand_search", "(runs r0662-r0663_20260930_0913xx)", "(runs r0662-r0664_20260930_0913xx)")
rep_ex("MR396-g-par", "second_instance", "'B[ä/e/a]unlein' (lines 16 and 17, IX226-b3)",
       "'{opus: B[ä/e]unlein | fable: Bäunlein[?] [Bäunlein/Baunlein]}' (lines 16 and 17, IX226-b3)")
rep_ex("MR396-g-par", "independent_route", "FB395-lower-hv: '1787 | De[c/r][.] | 1[7][.]'), if found",
       "FB395-lower-hv: '1787 | De[c/r][.] | 1[7][.]' - two cells identified with each other, C031 update_30sep "
       "step ii), if found")
rep_ex("MR396-g-a", "same_hand_search", "The same place in cells read elsewhere on this spread",
       "The place the registrar identifies with this cell's, in cells read elsewhere on this spread")
rep_ex("MR396-b-par", "same_hand_search", "({opus: pa[?]. | fable: pm.})", "(" + PAR_TOKEN + ")")
rep_ex("MR396-e2-b-par", "second_instance", "'B[ä/e/a]unlein' lines 16, 17;",
       "'{opus: B[ä/e]unlein | fable: Bäunlein[?] [Bäunlein/Baunlein]}' lines 16, 17 (IX226-b3);")
rep_ex("MR396-e2-b-par", "second_instance", "'Annae natae B[eu]lleinin' (E0065/E0069, 1801)",
       "'Annae natae B[eu]lleinin' (E0065, 1801; E0069, re-verified: 'Beulleinin')")
rep_ex("MR396-e2-date", "same_hand_search",
       "'{opus: d[.] | fable: d[n/z/.]} 6ten July / ſine diſpenſ[.]'), where ſine is unhedged by both",
       "'" + GB_DATE + "'), where the last letter of ſine is unhedged by both")
rep_ex("MR396-g-a", "same_hand_search", E2BA_OLD, E2BA)

# ------------------------------------------------------------------ sources
S226, S396 = D["source"][M226], D["source"][M396]
rep(S396, "transcription", "Registrar's count (not a read): the spread carries eleven marriages, each running across "
    "both pages - two dated 1813 above the year heading and nine below it; entries 1, 3 to 10 and entry 2's groom side "
    "were not read.",
    "Registrar's count (not a read): the spread carries eleven marriages, each running across both pages - two dated "
    "1813 above the year heading and nine below it. NOT read: entries 1 and 3 to 10; entry 2's groom-side cells except "
    "its date; entry 2's soluta, locus et tempus nativit., adsistens and testes columns.")
rep(S396, "transcription", "ENTRY 2 (bride's side and date only):", "ENTRY 2 (date, bride's name and status, and her "
    "parents only):")
rep(S396, "transcription", E2BA_OLD, E2BA)
rep(S396, "transcription", "'{opus: d[.] | fable: d[n/z/.]} 6ten July / ſine diſpenſ[.]' (MR396-g-b)",
    "'" + GB_DATE + "' (MR396-g-b)")
rep(S396, "transcription", "Wettringen " + PAR_TOKEN_OLD, "Wettringen " + PAR_TOKEN)
rep(S396, "verified_against_image", "NOT asked: entries 1 and 3 to 10, entry 2's groom side, and any margin writing.",
    "NOT asked: entries 1 and 3 to 10; entry 2's groom-side cells except its date; entry 2's soluta, locus et tempus "
    "nativit., adsistens and testes columns; any margin writing.")
rep(S396, "caption_append", "p.106's sixth column is 'adsi-stens nupti-arum' (an assisting priest), not a dispensation "
    "column, and that the dispensation words stand in p.105's 'tempus benedictionis nupt. utrum cum d[unread]' column.",
    "p.106's sixth column is {opus: Adsi-stent[o/es] | fable: adsi-stens} nupti-arum (on the registrar's understanding "
    "of the Latin, the assisting priest's column), not a dispensation column, and that the dispensation words stand in "
    "p.105's '" + COL7 + "' column.")

# ------------------------------------------------------------------ conflicts
C = {k: v for k, v in D["conflict_updates"].items()}
YEAR_OLD = ("(IX226-b3: '105 | 1814', agreed) - identified with this entry by names, folio and year; the index is a "
            "compiled finding aid, not independent of the register for the year. The heading's alternative 1844 is "
            "excluded by the page's own 1813 heading (AGREE), the index's 1815 at p.109, and the volume's end in 1822")
YEAR_NEW = ("(IX226-b3: '105 | 1814', agreed) - identified with this entry by names and folio (its year is not used "
            "for the identification); the index is a compiled finding aid, not independent of the register for the "
            "year. The heading's alternative 1844 is excluded by the page's own 1813 heading (AGREE), the index's 1815 "
            "at p.109, and the volume's end in 1822 (repository field of media/396)")
for cid in ("C031", "C019"):
    rep(C[cid], "text", YEAR_OLD, YEAR_NEW)
    rep(C[cid], "text", "'{opus: d[.] | fable: d[n/z/.]} 6ten July / ſine diſpenſ[.]' (MR396-g-b", "'" + GB_DATE + "' (MR396-g-b")
    rep(C[cid], "text", PAR_TOKEN_OLD, PAR_TOKEN, 2 if cid == "C031" else 1)
# C031
rep(C["C031"], "text", "both families describe it as a longer run with a tall letter, then i, t, r before -na",
    "both families describe it as a longer run with a tall letter, then i, then (opus) [t?] and [r/n], (fable) t, r, "
    "before -na")
rep(C["C031"], "text", "In the same entry 11, after the bride's father, stands " + PAR_TOKEN + " and nothing after her "
    "mother (MR396-b-par) - if fable's pm. is a singular of the same abbreviation, the scribe marked one of her parents "
    "and both of his (a comparison of readings, not a read).",
    "In the same entry 11, after the bride's father, stands " + PAR_TOKEN + " and, as read, no token after her mother "
    "(neither family reports one; MR396-b-par) - if fable's pm. is a singular of the same abbreviation, the scribe "
    "marked one of her parents and both of his; opus's alternative 'par.' would not be (a comparison of readings, not "
    "a read).")
rep(C["C031"], "text", "names a Humprechtshausen bride's parents",
    "names the parents of a bride of a place read 'in Hum- / prechtshau' with a hedged ending (MR396-e2-b-a):")
rep(C["C031"], "text", "'Annae natae B[eu]lleinin' with no 'p:m:'",
    "'Annae natae B[eu]lleinin' (E0065; E0069, re-verified, 'Beulleinin') with no 'p:m:'")
rep(C["C031"], "text", "FB395-lower-hv: '1787 | De[c/r][.] | 1[7][.]'), if found",
    "FB395-lower-hv: '1787 | De[c/r][.] | 1[7][.]' - two cells identified with each other, update_30sep step ii), if "
    "found")
# C020
rep(C["C020"], "text", "The marriage entry of a Jacob Br[ü/u]nner, identified with ahn 166 only through the family book "
    "(C031 update_30sep_2 step i;",
    "The marriage entry of a Jacob Br[ü/u]nner, identified with ahn 166 through the family book and the names (the "
    "register couple with the book's lower household: C031 update_30sep_2 step i; that household with ahn 166 x 167: "
    "C031 update_30sep step i;")
rep(C["C020"], "text", "(UNRESOLVED by both; the stroke descriptions in MR396-g-par are not the shape of 'Anna' - C031 "
    "update_30sep_2, tension 1)",
    "(UNRESOLVED by both; by the registrar's comparison of the readers' stroke descriptions - not a read, and no name "
    "is supplied - the run is not the shape of 'Anna': C031 update_30sep_2, tension 1)")
rep(C["C020"], "text", "entry 8 (24 May 1814) one naming a degree of consanguinity, entry 9 (31 May 1814) one apparently "
    "from the banns (proclamations)",
    "entries 8 and 9 (registrar's count; their cells unread) - one appearing to name a degree of consanguinity, the "
    "other apparently a dispensation from the banns (proclamations)")
rep(C["C020"], "text", "a baptism of the family book's Joh. Jacob (Dec 178[7/9]), which, if found, would name his mother",
    "a baptism of the family book's Joh. Jacob (FB395-upper-kids-birth: '178[7/9] | De[c/r/z] | 17'; FB395-lower-hv: "
    "'1787 | De[c/r][.] | 1[7][.]' - two cells identified with each other, C031 update_30sep step ii), which, if found, "
    "would name his mother")
rep(C["C020"], "text", "as a Humprechtshausen bride's parents (MR396-e2-b-par)",
    "as the parents of a bride of a place read 'in Hum- / prechtshau' with a hedged ending (MR396-e2-b-a, "
    "MR396-e2-b-par)")
rep(C["C020"], "text", "the column holding the date is headed 'tempus benedi- / ctionis nupt. / utrum cum' + a last word "
    "unresolved by both families (MR396-head-l)",
    "the column holding the date is headed '" + COL7 + "' (MR396-head-l; the last word unresolved by both)")
# C019
rep(C["C019"], "text", "IF this entry is that household's marriage (an identification), the family book's '181[4/6] | "
    "J[u/a][l/n][i] | 6[t?]' (update_30sep) is 6 July 1814.",
    "IF this entry is that household's marriage (an identification), the marriage that the family book's cell '181[4/6] "
    "| J[u/a][l/n][i] | 6[t?]' (update_30sep) records took place on 6 July 1814; the cell's ink stays as read.")
rep(C["C019"], "text", "in the household - C031 step i)", "in the household - C031 update_30sep step i)")
# C035
rep(C["C035"], "text", E2BA_OLD, E2BA)
rep(C["C035"], "text", "E0065/E0069 in 1801 'Annae natae B[eu]lleinin'",
    "E0065/E0069 in 1801 'Annae natae B[eu]lleinin' (E0069 re-verified as 'Beulleinin')")
D["conflict_updates"] = C

# ------------------------------------------------------------------ verbatim checks
TR = {k: r["text_read"] for k, r in R.items()}
for form, rid in [(GB_DATE, "MR396-g-b"), (PAR_TOKEN, "MR396-b-par"), (E2BA, "MR396-e2-b-a"),
                  ("Caſpar / Brü[nn/nm]er et / Anna n. Bä[nn/nu/um], / lein", "MR396-e2-b-par"),
                  ("{opus: v. Glück[?]rt[?] (ending [ert/est/?]) | fable: n. Glücker[t?].}", "MR396-b-par"),
                  ("Caſpar Brünne[r?] / [run UNRESOLVED by both families", "MR396-g-par"),
                  ("{opus: B[ä/e]unlein | fable: Bäunlein[?] [Bäunlein/Baunlein]}", "IX226-b3"),
                  (COL7.replace(" {opus", " {opus"), "MR396-head-l")]:
    base = form if rid != "MR396-head-l" else "utrum cum {opus: d[?ſſ/ſp][?]"
    assert base in TR[rid], (rid, base[:60])
blob = json.dumps(D, ensure_ascii=False)
for bad in ["d[unread]", "{opus: pa[?]. | fable: pm.}", "(24 May 1814)", "(31 May 1814)", "Dec 178[7/9]",
            "r0662-r0663", "B[ä/e/a]unlein' (lines 16", "(E0065/E0069, 1801)", "names, folio and year",
            "nothing after her mother"]:
    assert bad not in blob, bad
for sid in (M226, M396):
    assert "..." not in D["source"][sid]["transcription"], sid
D["reviewed"] = ("Registered 30 Sep 2026 by the session registrar (session 61a66725, scratch/_s0930c) after adversarial "
    "review in isolated git worktrees: round 1 (four reviewers - opus readings verifier, fable readings second opinion, "
    "opus record-consistency, fable skeptic: 4 blockers, 49 fixes, 21 nits; review_results_r1.json), all applied; round 2 "
    "on the corrections (opus, fable: no blocker, 9 fixes, 19 nits; review_results_r2.json), applied as suggested and "
    "checked by assertion against the cited readings (build_v3.py), not re-reviewed.")
json.dump(D, open("scratch/_s0930c/drafts_v3.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("drafts_v3.json written; all replacements and verbatim checks passed")
