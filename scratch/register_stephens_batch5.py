# -*- coding: utf-8 -*-
"""3 Sep morning, batch 5: Stephens family from Ancestry 60716 indexes.
- May Philomena Mehling's 1974 death certificate INDEX (record 600414002):
  father Harry Stephens + mother Rebecca Birkinbine -> parentage of ahn 11
  on a primary record (image pending: roll 45232_354254 viewer serves no
  tiles under automation — Derek can download it by hand).
- NEW PERSON: Harry N. Stephens (10 Aug 1899 - 5 Jul 1983, Linton IN), son
  of Harry Stephens + Rebecca Ann Burkenbine (record 603574019 index).
- N023: OUR Harry's own death certificate NOT FOUND among the 80 Harry
  Stephens rows in 60716; the 1957 New Albany Harry (3274414) is a DIFFERENT
  man (father William, wife Margaret, born New Albany) — the record's
  '1871–1957' dates for our Harry are now suspect.
- Lead: Rebecca Ann Stephen d. 16 Jun 1927 Indianapolis (4934988) — matches
  the 1927 already carried for ahn 23; identity needs the image."""
import json, io, hashlib

WS = r"C:\Users\derek\hunter-knotts"
SRC_MAY = "ancestry:60716-600414002-May-Mehling-1974-death-cert-index"
SRC_HN  = "ancestry:60716-603574019-Harry-N-Stephens-1983-death-cert-index"
H22, R23 = "I87BC081AB4", "IAD8B26FB12"
HN_ID = "I" + hashlib.sha256(b"harry-n-stephens-1899").hexdigest()[:10].upper()

S = json.load(open(WS + r"\record\sources.json", encoding="utf-8"))
S.append({"id": SRC_MAY, "image": None, "thumb": None, "on_server": False, "image_pending": True,
 "caption": ("INDEX, IMAGE PENDING (DEBT) &#183; The 1974 Indiana death certificate of MAY PHILOMENA "
   "MEHLING n&#233;e Stephens — Ancestry record 600414002 (Year: 1974; Roll: 17). The index names her "
   "father HARRY STEPHENS and mother REBECCA BIRKINBINE. The image roll (45232_354254) serves no tiles "
   "to the automated viewer; Derek can close this debt by downloading the image in the Ancestry viewer."),
 "repository": "Indiana State Board of Health via Ancestry collection 60716, record 600414002",
 "citation": "Indiana death certificate index, May Philomena Mehling, d. 1974, Indiana; Ancestry collection 60716 record 600414002 (accessed 3 Sep 2026, Derek's session).",
 "transcription": "Name (as derived relative): Harry Stephens | Spouse: Rebecca Birkinbine | Child: May Philomena Mehling | Year: 1974 | Roll: 17 — i.e. the certificate is May Philomena Mehling's, naming her parents.",
 "attached_to": ["I0C6E658D1A", H22, R23], "verified_against_image": None})
S.append({"id": SRC_HN, "image": None, "thumb": None, "on_server": False, "image_pending": True,
 "caption": ("INDEX, IMAGE PENDING (DEBT) &#183; The 1983 Indiana death certificate of HARRY N. STEPHENS "
   "(10 Aug 1899 &#8211; 5 Jul 1983, Linton, Greene County) &#8212; Ancestry record 603574019. The index "
   "names his father HARRY STEPHENS and mother REBECCA ANN BURKENBINE (Birkinbine). This is a SON of our "
   "Harry Stephens and Rebecca Birkinbine &#8212; a brother of May Philomena &#8212; not previously in "
   "this record. Image roll viewer-broken under automation; debt."),
 "repository": "Indiana State Board of Health via Ancestry collection 60716, record 603574019",
 "citation": "Indiana death certificate index, Harry N. Stephens, d. 5 Jul 1983, Linton, Greene Co.; Ancestry collection 60716 record 603574019 (accessed 3 Sep 2026, Derek's session).",
 "transcription": "Harry N. Stephens | 10 Aug 1899 | 5 Jul 1983 | Linton, Greene | relatives: Harry, Rebecca Ann Burkenbine | father Harry Stephens, mother Rebecca Ann Burkenbine",
 "attached_to": [HN_ID, H22, R23], "verified_against_image": None})
json.dump(S, io.open(WS + r"\record\sources.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("sources:", len(S))

E = json.load(open(WS + r"\record\events.json", encoding="utf-8"))
E.append({"event_id":"E0218","type":"parentage","person_ahn":11,"person_name":"May Philomena Stephens",
 "date":"1974","date_precision":"year","place":None,"source_ids":[SRC_MAY],
 "confidence":"CONFIRMED","parents":["Harry Stephens","Rebecca Birkinbine"],
 "single_source_reason":"Ancestry's index of her own 1974 death certificate, which names her father and mother; the index transcription of a state certificate is a primary-derived record (image pending as debt).",
 "basis":"Her own 1974 Indiana death certificate, per Ancestry's index (record 600414002): father Harry Stephens, mother Rebecca Birkinbine. The certificate image is image-pending; the index transcription carries the parentage.",
 "quote":"father Harry Stephens · mother Rebecca Birkinbine (child: May Philomena Mehling)",
 "note":"THE 22 × 23 -> 11 LINK ON A PRIMARY RECORD. Her parents were previously carried from the 1896 marriage + narrative; now stated on her own certificate.",
 "read_by":"Ancestry index read in the research browser, 3 Sep 2026"})
E.append({"event_id":"E0219","type":"death","person_ahn":11,"person_name":"May Philomena Stephens",
 "date":"1974","date_precision":"year","place":None,"source_ids":[SRC_MAY],
 "confidence":"PROBABLE",
 "basis":"Her 1974 Indiana death certificate per the Ancestry index (year only in the index row); the exact date 9 Nov 1974 is carried on her card from Find a Grave 35843717. Image pending.",
 "quote":"Year: 1974 · Roll: 17 (May Philomena Mehling)",
 "note":"Precision kept to year until the certificate image confirms the day; the card's 9 Nov 1974 (Find a Grave) is consistent.","read_by":None})
json.dump(E, io.open(WS + r"\record\events.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("events:", len(E))

P = json.load(open(WS + r"\record\persons.json", encoding="utf-8"))
for p in P:
    if p.get("ahn") == [11]:
        p["source_ids"] = (p.get("source_ids") or []) + [SRC_MAY]
    if p.get("ahn") == [22]:
        p["source_ids"] = (p.get("source_ids") or []) + [SRC_MAY, SRC_HN]
        p["notes"] = (p.get("notes") or []) + ["3 SEP 2026, SAME-NAME TRAP DOCUMENTED (N023): the Harry Stephens who died 14 Apr 1957 in New Albany (Ancestry 60716 record 3274414: born 1 Apr 1871 New Albany, father WILLIAM Stephens, wife Mrs. MARGARET Stephens) is NOT this Harry — ours married Rebecca Birkinbine in Madison County 1896. No certificate among the 80 Harry Stephens rows in 60716 names our Harry as the deceased with this family. This card's 1871–1957 dates rest on member trees only and the 1957 may derive from the New Albany man. His own death record remains unfound."]
    if p.get("ahn") == [23]:
        p["source_ids"] = (p.get("source_ids") or []) + [SRC_MAY, SRC_HN]
        p["notes"] = (p.get("notes") or []) + ["3 SEP 2026 LEAD: a Rebecca Ann STEPHEN, b. abt 1876, died 16 Jun 1927 in Indianapolis (Ancestry 60716 record 4934988; parents Unk/Unk; relative Harry) matches this Rebecca's year (the card already carries 1927) and husband's name. Identity NOT yet established — the certificate image (roll viewer-broken) would give age, residence and informant. Two of her children's death certificates (May's 1974, Harry N.'s 1983) now name her as mother."]
P.append({"id": HN_ID, "ahn": None, "name": "Harry N. Stephens", "living": False,
 "life_string": "10 Aug 1899 – 5 Jul 1983", "life_parsed": None,
 "father_id": H22, "mother_id": R23, "confidence": "CONFIRMED",
 "source_ids": [SRC_HN],
 "notes": ["NEW PERSON, 3 Sep 2026 — a SON of Harry Stephens and Rebecca Ann Birkenbine (Birkinbine), named on his own 1983 Indiana death certificate (index): born 10 Aug 1899, died 5 Jul 1983 at Linton, Greene County, Indiana; father Harry Stephens, mother Rebecca Ann Burkenbine. A brother of May Philomena (Stephens) Mehling (ahn 11). Off-chart (no ahn slot) until the record's structure wants siblings; linked through father_id/mother_id."]})
json.dump(P, io.open(WS + r"\record\persons.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("persons:", len(P))

N = json.load(open(WS + r"\record\negatives.json", encoding="utf-8"))
N.append({"negative_id":"N023","date":"2026-09-03",
 "searched_for":"The death certificate of OUR Harry Stephens (ahn 22; m. Rebecca Birkinbine, Madison County IN, 27 Jan 1896) in Ancestry collection 60716",
 "where":"All 80 Harry Stephens / Harry Stevens result rows in collection 60716, paged 4 pages (saved: scratch/harry_stephens_rows.json)",
 "result":("NOT FOUND as a primary record naming our family: no Harry Stephens death row lists spouse "
   "Rebecca/Birkinbine or a matching family. The one 1871/1957 match — record 3274414, died 14 Apr 1957 "
   "New Albany — is a DIFFERENT MAN: born 1 Apr 1871 in New Albany, father William Stephens, wife Mrs. "
   "Margaret Stephens. Same name, same years, different family (the same-name trap this record has met "
   "before). Our Harry's 1957 date (member trees) is possibly borrowed from that man."),
 "next":("If our Harry died in Indiana he should be in 60716 — try searching by relatives (May Philomena "
   "as relative with a pre-1918 Stephens surname), or by Rebecca's pre-1910 widowhood; if he died outside "
   "Indiana, search the SSDI and surrounding states. The New Albany man's certificate was NOT pulled."),
 "source_ids":["media/036_Stephens_gravestone_HughA_Artamesia.jpg"],
 "note":"The Hugh A. Stephens/Artamesia stone (media/036) remains a CANDIDATE-parents lead for our Harry; the New Albany certificate's 'William + Margaret' belong to the other man and weaken nothing.",
 "coverage":{"60716 Harry Stephens rows 1-80":"read (4 result pages enumerated; row text saved to scratch/harry_stephens_rows.json)"}})
json.dump(N, io.open(WS + r"\record\negatives.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("negatives:", len(N))
print("DONE batch 5")
