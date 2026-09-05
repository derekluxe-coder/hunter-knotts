# -*- coding: utf-8 -*-
"""Record the 5 Sep 2026 controlled reads of the E0060 mother's name under C035, on E0060,
and as two crop-registered readings. Edits ONLY record/ at the workspace root (rule 25d)."""
import json, os, sys
WS = r"C:\Users\derek\hunter-knotts"
sys.path.insert(0, WS)
import crop
REC = os.path.join(WS, "record")

RUNS = ["e0060-mother-name__cowork-fable__20260905_011134",
        "e0060-mother-name__cowork-opus__20260905_011136",
        "e0060-mother-given__cowork-fable__20260905_013345",
        "e0060-mother-given__cowork-opus__20260905_013346",
        "e0060-mother-surname__cowork-fable__20260905_013347",
        "e0060-mother-surname__cowork-opus__20260905_013349"]

UPDATE = ("THE 1777 MOTHER'S NAME HAS NOW BEEN CONTROLLED-READ (rule 26: blind folder, controls first, "
 "one vote per reader per target) — six engine runs on 5 Sep 2026, every one passing its controls. "
 "WHOLE ENTRY at 3x (target e0060-mother-name): cowork-fable read 'Kaspari Grünner et Anna nata "
 "Heinleinin' (four letters, no descender); cowork-opus read 'Kaspari [***]ümmer[?] et Agnet[?]æ[?] "
 "natæ H[?]einleinin' (six or more letters, a descender on letter 2). WORD-LEVEL crops at 6x with "
 "same-hand exemplars from this entry ('Anna' of line 1, 'Kaspari' of line 2) among the controls: "
 "given name (target e0060-mother-given) — cowork-fable 'Agnes' (A-g-n-e/i-s, looped descender on "
 "letter 2, medium confidence); cowork-opus 'unresolvable' (a descender at letter 2 it could not "
 "separate from the line below, and a dot near the end it could not place). Surname (target "
 "e0060-mother-surname) — cowork-fable 'Heinlein' (H preferred, K not excluded); cowork-opus "
 "'unresolvable' (initial narrowed to H/K/W/Sch, its crop cut at the right edge). RESULT: the "
 "surname body -einlein- was read by three of four readers and every reader who named an initial "
 "chose H; no reader saw anything resembling Bäulein or Bäumlein. The given name is DISPUTED at word "
 "level: two readers read Agn- (Agnes / Agnetæ), one read Anna at page scale, one declined to name it. "
 "So the 'misreading of that entry' branch of the resolution is WEAKENED, not eliminated: the ink, as "
 "far as controlled readers can take it, names Agnes (or Agneta) née Heinlein, and the discrepancy "
 "with the 1776 marriage (E0096), the 1780 baptism (E0070) and the 1801 marriage (E0084 line: 'Annae "
 "natae B[eu]lleinin') is real and unexplained. NOTHING ON THE CHART CHANGES: ahn 331 remains Anna "
 "Bäulein on the three records that agree, and E0060 remains attached to ahn 165 on the index "
 "argument (one Anna Dorothea in the Brünner section of 03161, at folio 97). The two word crops are "
 "registered as readings E0060-mother-given and E0060-mother-surname (crop.py --check regenerates "
 "them). Engine run ids: " + ", ".join(RUNS) + ". LIMIT OF TONIGHT'S READ: folio 97 holds no "
 "'Agnes' by this clerk to serve as an exemplar; the whole-entry reader that gave 'Anna' saw the word "
 "at page scale only. OPEN ROUTE, not worked tonight: (a) another entry by this clerk naming an Agnes "
 "(any 1776-1778 folio) as a same-hand exemplar for one more controlled read; (b) the Humprechtshausen "
 "family book (03168) surname index under HEINLEIN — a Heinlein household with a daughter Agnes "
 "married to a Brünner would turn the clerk-error reading into a two-Kaspars question; its absence "
 "would leave clerk error as the only reading standing.")

def main():
    # 1. C035
    p = os.path.join(REC, "conflicts.json")
    cf = json.load(open(p, encoding="utf-8"))
    c = next(x for x in cf if x.get("conflict_id") == "C035")
    assert "update_5sep" not in c, "update_5sep already present"
    c["update_5sep"] = UPDATE
    ev = c.setdefault("evidence", [])
    img = "media/216_Mechenried_baptisms_folio97_AnnaDorothea_Bruenner_1777.jpg"
    if img not in ev:
        ev.append(img)
    json.dump(cf, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("C035: update_5sep written; evidence now", ev)

    # 2. E0060
    p = os.path.join(REC, "events.json")
    evs = json.load(open(p, encoding="utf-8"))
    e = next(x for x in evs if x.get("event_id") == "E0060")
    note = ("MOTHER'S NAME CONTROLLED-READ 5 Sep 2026 (six engine runs, all controls passed; see C035 "
            "update_5sep and readings E0060-mother-given / E0060-mother-surname). As read: the given "
            "name is DISPUTED at word level (Agnes: two readers; Anna: one reader at page scale; "
            "unresolvable: one); the surname body -einlein- with H as the best-fit initial: three of "
            "four readers; no reader read Bäulein. The quote stands as written. The disagreement with "
            "the mother named in E0070, E0096 and the 1801 marriage is recorded under C035, unexplained.")
    assert not e.get("note"), "E0060 already has a note: " + str(e.get("note"))
    e["note"] = note
    json.dump(evs, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("E0060: note written")

    # 3. readings (fractions of 3015x2748)
    W, H = 3015.0, 2748.0
    crop.record(img, [round(2474/W, 4), round(1104/H, 4), round(2620/W, 4), round(1156/H, 4)], 6,
                "Agnes [DISPUTED: fable 6x 'Agnes'; opus 6x unresolvable; fable 3x whole entry 'Anna'; opus 3x whole entry 'Agnet[?]æ[?]']",
                "E0060-mother-given",
                note="Line 2, the word between 'et' and 'nata'. Controlled reads 5 Sep 2026, engine targets "
                     "e0060-mother-name and e0060-mother-given. No reader read Bäulein/Bäumlein here.")
    crop.record(img, [round(2022/W, 4), round(1162/H, 4), round(2190/W, 4), round(1208/H, 4)], 6,
                "Heinlein[in] [initial H best fit by every reader who named one; K/W/Sch not excluded by one]",
                "E0060-mother-surname",
                note="Line 3, first word (the maiden surname after 'nata'). Controlled reads 5 Sep 2026, "
                     "engine targets e0060-mother-name and e0060-mother-surname. The crop is cut at the "
                     "right edge; the feminine -in ending sits just outside it.")
    print("readings: E0060-mother-given, E0060-mother-surname registered")

if __name__ == "__main__":
    main()
