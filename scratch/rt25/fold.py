# -*- coding: utf-8 -*-
"""Folding in RV013 (verifier, opus; decoy E0326 'Jomes' caught) and registering the
father's-name reading now that its re-ask has both strong readers.

THE VERIFIER'S SUBSTANTIVE POINT, and it is right: E0325 was CONFIRMED on three
statements every one of which is second-hand or derivative - a son's 1907 certificate
(informant his widow, 18 years after Harriet died), a daughter's 1922 certificate
(informant a granddaughter-in-law, 33 years after), and a typed 1990s transcription of
an 1889 burial register. "Three consistent second-hand statements are good corroboration;
they are not confirmation of a birthplace." Downgraded to PROBABLE, which is also what
the record already does with the same field on Mattie's certificate (E0253/E0254).

Its other findings, all folded: the person_names carry a middle initial and a surname
that THIS image does not supply; and the review package's readings arrays were empty
because the events carried no reading_id, so the reviewer could not check a single
box against its text - which is a real defect in how the package was built, not a
quibble.

THE RE-ASK WORKED. cowork-opus had bracketed the father's given name and said the
diagnostic top of the capital lay outside the crop. The crop was re-cut 50 px higher
and 90 px wider and both readers now give JAMES MOORE at HIGH confidence, cowork-opus
counting three arches in the ink profile before it named the word and stating that it
did not start from the name and work backwards. The clipped run stays on the ledger as
history and counts for nothing.
"""
import json
import os
import sys

WS = r"C:\Users\derek\hunter-knotts"
sys.path.insert(0, WS)
REC = os.path.join(WS, "record")
import crop
import look

M378 = "media/378_1907_Indiana_death_certificate_3536_Henry_O_Moore_New_Albany_Floyd.jpg"
W, H = 3768, 2871
REG = [860, 1620, 1040, 145]


def jload(n):
    return json.load(open(os.path.join(REC, n), encoding="utf-8"))


def jsave(n, d):
    json.dump(d, open(os.path.join(REC, n), "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)


NOTE = (
 "JAMES MOORE, both strong readers, controls passed, both at HIGH confidence - ON THE "
 "SECOND ASK, AND THE FIRST ASK WAS MY FAULT. Round 1's crop was cut at y=1670 and "
 "clipped the diagnostic top of the initial capital; cowork-opus read '[?]a[n]ces Moore', "
 "bracketed the given name, said in terms that 'the diagnostic top of this letter is "
 "OUTSIDE the crop', and explicitly REJECTED the tempting 'James' and 'Frances' on "
 "measured stroke evidence rather than accept a familiar name from a mutilated crop. That "
 "is the reader doing exactly what it is for. The crop was re-cut 50 px higher and 90 px "
 "wider under --new-evidence and both readers then gave James Moore at high confidence, "
 "cowork-opus counting three arches in an ink-density profile before naming the word and "
 "recording that it 'did not start from the name and work backwards'. The clipped round-1 "
 "run stays on the ledger as history and counts for nothing. THE FATHER OF THE DECEASED "
 "IS JAMES MOORE - the same man Mattie's own 1922 certificate (image 321) names as her "
 "father, on a record made fifteen years earlier by a different informant."
)

REV = (
 " || AFTER THE BLIND VERIFIER (RV013, decoy 'Jomes Moore' caught): (a) THE CONFIDENCE "
 "WAS TOO HIGH AND IS LOWERED. The reviewer's words: 'Nothing in this package is a record "
 "of Harriet's birth ... three consistent second-hand or derivative statements of New "
 "York are good corroboration; they are not confirmation of a birthplace.' All three "
 "sources are informant statements made 18, 33 and 0 years after her death, the last of "
 "them a typed 1990s transcription rather than the register itself. PROBABLE, and it "
 "matches what the record already does with the same field on image 321 (E0253/E0254). "
 "(b) the person_name on these events carries a middle initial ('James W.') and a surname "
 "('Barnaby') that THIS certificate does not supply - the initial comes from the chart and "
 "the surname from image 321; image 378's maiden-name field is illegible and the readers "
 "refused it. Said here so the card is not read as though the certificate supplied them. "
 "(c) THE REVIEW PACKAGE SHIPPED WITH EMPTY READINGS ARRAYS because these events carried "
 "no reading_id, so the verifier could not check one box against its text and said so. "
 "That is a defect in how I built the package. The reading_ids are set now."
)


def main():
    runs = json.load(open(os.path.join(WS, "scratch", "vision_test", "engine", "runs.json"),
                          encoding="utf-8"))
    ok = [r for r in runs if r.get("target_id") == "h1907-f-name"
          and r.get("status") == "OK" and r.get("controls_ok")
          and r["run_id"].endswith(("164936", "164937"))]
    assert {r["reader"] for r in ok} == {"cowork-opus", "cowork-fable"}, ok
    look.note(os.path.join(WS, "scratch", "rt25", "henry_o_moore_dc1907.jpg"),
              "RT25-378-f-name", "blind-read region, re-cut, two strong readers at 2x native",
              shown_px=REG[2] * 2)
    x, y, w, h = REG
    crop.record(M378, (x / W, y / H, (x + w) / W, (y + h) / H), 2, "James Moore",
                "RT25-378-f-name", note=NOTE, hand="handwritten",
                engine_targets=["h1907-f-name"])
    print("readings.json: +RT25-378-f-name")

    ev = jload("events.json")
    for e in ev:
        if e.get("event_id") == "E0324":
            e["reading_id"] = "RT25-378-f-bp"
            e["note"] = str(e.get("note") or "") + REV
            e["basis"] = e["basis"].replace(
                "and h1907-f-name on image 378.",
                "and h1907-f-name on image 378 (the latter re-asked on a re-cut crop).")
        if e.get("event_id") == "E0325":
            e["reading_id"] = "RT25-378-m-bp"
            e["confidence"] = "PROBABLE"
            e["note"] = str(e.get("note") or "") + REV
            e["basis"] = e["basis"].replace(
                "That is as settled as an informant fact gets.",
                "THE BLIND VERIFIER REFUSED 'CONFIRMED' FOR IT AND WAS RIGHT: every one of "
                "the three is an informant statement or a derivative transcription, none is "
                "a record of her birth, and three agreeing second-hand statements are "
                "corroboration and not confirmation. Carried PROBABLE.")
    jsave("events.json", ev)
    print("events.json: E0325 downgraded to PROBABLE; reading_ids set; RV013 folded in")

    src = jload("sources.json")
    for s in src:
        if s.get("id") == M378:
            s["caption"] = s["caption"].replace(
                "Five of the six targets had both votes in at registration; the sixth "
                "(the father's name line) is named in the readings as owed.",
                "All six targets now have both votes. The father's name line took two "
                "asks: round 1's crop clipped the top of the initial capital, cowork-opus "
                "said so and refused to complete the name, and the re-cut crop gave James "
                "Moore at high confidence from both readers.")
    jsave("sources.json", src)
    print("sources.json: media/378 caption corrected")


if __name__ == "__main__":
    main()
