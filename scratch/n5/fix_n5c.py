# -*- coding: utf-8 -*-
"""8 Sep 2026 - check T (exhaustion) wired in, and the relword finding CORRECTED.

WHY: I recorded the word before 'Saml Hunter' as UNRESOLVED with "son" excluded by four
readers, wrote it up as a finding and reported it as settled. Derek pushed. The obvious
next move - find the same clerk writing the same word on a neighbouring page - had never
been made. Made afterwards, it changed the finding: the exemplars exist, they are six
instances of "son" on the facing opening, and the two calibrated readers now DISAGREE
about whether our word matches them. "son" is not excluded. It is not established either.
The flat exclusion is WITHDRAWN.
"""
import json, os, re
REC = r"C:\Users\derek\hunter-knotts\record"

EX = {
 "E0307-father-name": {
   "same_hand_search": ("the same certificate's own hand elsewhere on the form (the mother's line, the "
     "physician's signature) and the 1910 census of the same household in a DIFFERENT hand (media/361), "
     "where both strong readers read the given name ELMER. The dispute is between two hands, not inside one."),
   "second_instance": ("the father's given name appears once on this certificate. The surname recurs in the "
     "child's own name at the head of the form, where it is unambiguous."),
   "independent_route": ("Elmer L. Kilgore's Indiana death certificate - he is absent from the whole Indiana "
     "1950 index, so he died before April 1950. It names him in full and names both his parents, which "
     "settles the given name and the ahn 56/57 question together.")},
 "E0310-head-name": {
   "same_hand_search": ("the same enumerator's other households on the same sheet: the reviewers matched the "
     "contested capital to his H in 'Head', 'Hazel' and 'Herron' on one reading and to his kick-leg K on the "
     "other, which is why the surname rests on the birth certificate (media/360) and not on this hand."),
   "second_instance": ("the surname is written once on this line and carried by ditto for the rest of the "
     "household, so this sheet offers no second full instance."),
   "independent_route": "the 1908 birth certificate (media/360), where the capital is unambiguously K."},
 "E0312-line10": {
   "same_hand_search": ("the same enumerator's own hand across sheet 32: the verifier settled the serial 294 "
     "against her 293 and 295, and read her s in 'Yes' against her open-bowl a to fix the last letter of "
     "'Knotts'. The only thing left disputed is the marginal distance note, which no other line repeats."),
   "second_instance": ("the marginal note occurs once; the surname recurs as a ditto rule on line 11, which "
     "carries no letters."),
   "independent_route": ("nothing on the chart turns on the marginal note - it is a distance to the dwelling. "
     "The household itself is corroborated by his 1950 marriage record, still to be captured.")},
 "E0314-line20": {
   "same_hand_search": ("the same enumerator's other addresses on sheet 22 - W. Jefferson, 716 and 724 W. "
     "Adams - which the verifier matched to the contested initial, plus her capital W in the race column. "
     "That is what W now rests on, not the blotted glyph itself."),
   "second_instance": ("'W. Adams' recurs at houses 716 and 724 on the same sheet in the same hand; the "
     "household's own address is written once."),
   "independent_route": ("an Alexandria city directory for 1950, or his 1979 obituary, either of which gives "
     "the street name in print.")},
 "SH1848-testator": {
   "same_hand_search": ("the facing opening, Benjamine Mitchell's will at Will Book G pp. 524-525 (frame 643), "
     "same December 1848 court and the same clerk. His terminal r and terminal n were compared there. The "
     "same page also carries HUNTER twice lower down (Mary Hunter, Hannah Hunter) where both readers agree "
     "on the r, which is what the surname rests on."),
   "second_instance": ("yes - the surname is written three times in this will. The two later instances are "
     "agreed by both readers as Hunter; only the opening line's terminal is contested."),
   "independent_route": ("the General Index to Wills (media/348) prints the testator as 'Hunter, Sam'l' in "
     "type, against Will Book G page 526 - the same page this document is. The index settles the surname "
     "without the ink.")},
 "SH1848-daughters": {
   "same_hand_search": ("the facing opening (frame 643, same clerk) was searched for the letterforms of the "
     "contested surname: it holds no 'law', no 'widow' and no comparable Gib- name, so no exemplar of that "
     "name exists in this hand nearby. The b, the o and the terminal y were compared against 'body', 'feble', "
     "'Mary' and 'Nancy' in the will itself."),
   "second_instance": ("Nancy's surname is written once. Mary Hunter and Hannah Hunter each appear once and "
     "are agreed by both readers."),
   "independent_route": ("Jessamine County marriage records for a Nancy Hunter marrying a Gib- surname before "
     "1848, and the estate settlement at RT0016, which must name the distributees including married "
     "daughters under their husbands' names.")},
}

RELWORD_TEXT = "my [SECOND WORD UNRESOLVED - 'son' is neither established nor excluded; see exhausted]"
RELWORD_NOTE = (
 "The word standing between 'my' and 'Saml Hunter'. SIX blind reads over THREE rounds. Rounds 1 and 2: "
 "cowork-opus read 'Law'/'law', cowork-fable read 'saw', both on the full line and again on a dedicated "
 "high-magnification crop, and all four looks stated that the final letter turns at the baseline and ends "
 "at x-height, which is this writer's w and not his n. On that basis the reading was first registered as "
 "UNRESOLVED WITH 'son' EXCLUDED. THAT EXCLUSION IS WITHDRAWN, and this is the correction: at the time it "
 "was made, no reader had been shown a single example of this clerk writing the word. "
 "ROUND 3, after an exemplar hunt on the facing opening (Benjamine Mitchell's will, Will Book G pp. 524-525, "
 "frame 643, the same December 1848 court and the same clerk), which holds SIX standalone instances of "
 "'son', three of them immediately before a capital letter and one isolated at the start of a line with "
 "nothing joined to it: (a) cowork-opus, given the p.525 instance as an unlabelled control, transcribed BOTH "
 "the control and the target as the same word - it read the known 'son' as 'Law' too, and also turned "
 "'Mitchell' into 'Hitchell', so its model of this hand is not calibrated, but it states outright that the "
 "target and a known 'son' are indistinguishable; (b) cowork-fable, shown the isolated instance and the "
 "p.524 instance beside the target, read the two exemplars CORRECTLY as 'son' and 'my son William J "
 "Mitchell' and then measured the target's terminal at 23 percent below the x-height line against 78 and 90 "
 "percent for the exemplars' terminal n - one whole extra stroke - and reads the target as 'sow'. "
 "SO THE TWO POSITIONS ARE: a reader that cannot tell the target from a known 'son', and a reader that reads "
 "the exemplars correctly and measures a difference. The word does not resolve on the ink, and it is not "
 "going to. Nothing is claimed from it in either direction: no parent-child link is taken, and none is "
 "refused. The question it was being asked to answer is settled elsewhere - see independent_route.")

RELWORD_EX = {
 "same_hand_search": ("DONE, and it is what corrected this entry. Jessamine Will Book G pp. 524-525 (frame "
   "643), Benjamine Mitchell's will - the facing opening, the same December 1848 court, therefore the same "
   "clerk. Six standalone instances of 'son' located and boxed; three sit immediately before a capital "
   "letter, where this clerk's terminal runs long into that capital; one stands alone at the start of a line "
   "with nothing joined to it and is the cleanest s-o-n on the page. Three of the six were put to blind "
   "readers as unlabelled controls. The hunt should have been run before the first registration and was not."),
 "second_instance": ("None. The word occurs once in this will. Samuel Hunter Senior names no child "
   "individually anywhere else in it - 'Children' appears three times as a collective - so the document "
   "offers nothing to compare the word against internally."),
 "independent_route": ("RT0016: the estate settlements of Samuel Hunter Senior at Jessamine Will Book H "
   "pages 108 and 328, given by the General Index (media/348). A settlement must name the distributees in "
   "order to pay them, so it establishes or refutes a son named Samuel - and every other child - "
   "independently of this word. Once that is captured the word is a footnote, not a blocker."),
}

rd = json.load(open(os.path.join(REC, "readings.json"), encoding="utf-8"))
n = 0
for r in rd:
    if r["reading_id"] in EX:
        r["exhausted"] = EX[r["reading_id"]]; n += 1
    if r["reading_id"] == "SH1848-relword":
        r["text_read"] = RELWORD_TEXT
        r["note"] = RELWORD_NOTE
        r["exhausted"] = RELWORD_EX
        n += 1
json.dump(rd, open(os.path.join(REC, "readings.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("exhaustion blocks written:", n)

# the source caption said four readers had excluded 'son' - withdraw that too
M364 = "media/364_1848_will_Samuel_Hunter_Senr_Jessamine_KY_Will_Book_G_p526.jpg"
OLD = ("The relationship "
  "word standing between 'my' and 'Saml Hunter' is UNRESOLVED - four independent strong readers "
  "over two rounds read it as 'Law' or 'saw' and every one of them affirmatively excluded 'son' "
  "on stroke evidence, so no parent-child link is taken from this page.")
NEW = ("The word standing between 'my' and 'Saml Hunter' is UNRESOLVED after six blind reads over three "
  "rounds. CORRECTION, 8 Sep 2026: this caption first said four readers had affirmatively EXCLUDED 'son'. "
  "That is withdrawn. None of those four had been shown an example of this clerk writing the word. An "
  "exemplar hunt on the facing opening (same clerk, same court term) found six instances of 'son'; shown "
  "them, one reader could not distinguish the target from a known 'son' and the other, which read the "
  "exemplars correctly, measured one extra stroke in the target. 'son' is neither established nor excluded, "
  "no parent-child link is taken from this page, and none is refused. The estate settlement (RT0016) "
  "settles the question without the word.")
src = json.load(open(os.path.join(REC, "sources.json"), encoding="utf-8"))
hit = 0
for s in src:
    if s.get("id") == M364 and OLD in (s.get("caption") or ""):
        s["caption"] = s["caption"].replace(OLD, NEW); hit += 1
json.dump(src, open(os.path.join(REC, "sources.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("caption corrected:", hit)

# register check T in the rules corpus
rules = json.load(open(os.path.join(REC, "rules.json"), encoding="utf-8"))
if not any(e.get("id") == "T-EXHAUSTION" for e in rules["entries"]):
    rules["entries"].append({
      "id": "T-EXHAUSTION",
      "source": "Derek, 8 Sep 2026: \"You said 'There's a decisive test I haven't run.' You gave up. How do we prevent this in the future?\"",
      "verbatim": "You gave up. We're not making any progress and I don't know why.",
      "plain_meaning": ("A reading may not be parked as UNRESOLVED or DISPUTED until the search that would "
        "resolve it has been made and written down. Recording a dispute is a claim that the evidence does "
        "not settle the word; the claim has to survive a hunt for the same hand elsewhere, a check for a "
        "second instance in the same document, and the naming of a route that answers the question without "
        "the word at all."),
      "type": "DATA",
      "becomes": ("readings after the media cutoff whose text or note carries a dispute marker must carry an "
        "`exhausted` object with non-empty same_hand_search, second_instance and independent_route; "
        "rules/checks/check_exhaustion.py, live in publish.py and fixture-proven in rules_gate.py."),
      "failure_mode": ("publish fails: '[T] <reading_id>: records a dispute but carries no `exhausted` "
        "block' or '`exhausted` is missing or empty for: ...'."),
      "proof": {"status": "ENFORCED",
        "test": ("rules/checks/check_exhaustion.py on rules/fixtures/gates/exhaustion_fixture.json: fires on "
          "E9001-name (no block) and E9002-word (empty same_hand_search), ignores E9003-ok (no dispute) and "
          "E9004-old (pre-cutoff); exhaustion_clean.json passes. Live in publish.py.")}})
    json.dump(rules, open(os.path.join(REC, "rules.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("rules.json -> T-EXHAUSTION added")
else:
    print("T-EXHAUSTION already present")
