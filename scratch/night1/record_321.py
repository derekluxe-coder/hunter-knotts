# -*- coding: utf-8 -*-
"""Register media/321 (Mattie Elyza Word, Indiana death certificate 35934, 13 Dec 1922) and the
events it supports. Record edits ONLY in record/ at the workspace root (rule 25d)."""
import json, os, sys, re
WS = r"C:\Users\derek\hunter-knotts"
sys.path.insert(0, WS)
import crop
REC = os.path.join(WS, "record")
IMG = "media/321_Word_Mattie_Elyza_1922_Indiana_death_certificate_35934.jpg"
W, H = 1115.0, 981.0
def fr(x0, y0, x1, y1): return [round(x0/W, 4), round(y0/H, 4), round(x1/W, 4), round(y1/H, 4)]
READ_BY = ("Orchestrator read at 4x from the stitched Ancestry-viewer capture (three zoomed screenshots, "
           "aligned by overlap), 5 Sep 2026; the two parent-name fields controlled-read blind by two readers "
           "each (engine targets m321-father-name, m321-mother-name; every control passed).")
CITATION = ("Indiana State Board of Health, certificate of death no. 35934, Mattie Elyza Word, Alexandria, "
            "Monroe Twp., Madison Co., 13 Dec 1922; Indiana Archives and Records Administration, Death "
            "Certificates 1922, roll 15; Ancestry collection 60716 (Indiana, U.S., Death Certificates, "
            "1899-2017) record 4507089, image 44494_350177-02150; captured 5 Sep 2026.")

def main():
    # ---- sources.json
    p = os.path.join(REC, "sources.json"); src = json.load(open(p, encoding="utf-8"))
    assert not any(s.get("id") == IMG for s in src)
    src.append({
      "id": IMG, "image": IMG, "thumb": "mediacat/321_t.jpg", "on_server": True,
      "caption": ("CAPTURED 5 Sep 2026 (night shift, lane A) · MATTIE (MOORE) MEHLING WARD'S OWN DEATH CERTIFICATE, "
                  "Indiana no. 35934: 'Mattie Elyza Word', female, white, widowed, husband Chas Word; born Oct 20 1867, "
                  "Indiana; aged 55 y 1 m 23 d; died Dec 13 1922 at Alexandria, Monroe Twp., Madison Co.; cause "
                  "endocarditis (attended Nov 4 - Dec 13 1922); NAME OF FATHER 'James Mo[?]' born ENGLAND; MAIDEN NAME "
                  "OF MOTHER 'Hen[?]t B[a/o]rn[e/a][?]y' born N.Y.; informant Laury Mehling, Alexandria; buried Elwood, "
                  "Ind., Dec 16 1922; filed Dec 15 1922. The parent names are transcribed AS READ by two blind "
                  "controlled readers each - the informant's spelling is not normalised."),
      "repository": "Indiana State Board of Health via Ancestry collection 60716, image 44494_350177-02150 (viewer screenshots, 5 Sep 2026)",
      "citation": CITATION,
      "transcription": ("County of Madison · Township Monroe · City Alexandria · FULL NAME Mattie Elyza Word · Female · White · "
                        "Widowed · NAME OF HUSBAND Chas Word · DATE OF BIRTH Oct 20 1867 · AGE 55 years 1 month 23 days · "
                        "BIRTHPLACE OF DECEASED Ind · NAME OF FATHER James Mo[?] · BIRTHPLACE OF FATHER England · MAIDEN NAME "
                        "OF MOTHER Hen[?]t B[a/o]rn[e/a][?]y · BIRTHPLACE OF MOTHER N.Y. · Informant Laury Mehling, Alexandria "
                        "Ind · Filed Dec 15 1922 · DATE OF DEATH Dec 13 1922 · attended from Nov 4 1922 to Dec 13 1922 · CAUSE "
                        "Endo-carditis · Contributory Pneumonia [rest unread] · Signed [physician, unread] M.D., Dec 14 1922, "
                        "Alexandria Ind · PLACE OF BURIAL Elwood Ind · DATE OF BURIAL Dec 16 1922 · UNDERTAKER E. E. Davis[?], "
                        "Alexandria Ind · Embalmer's license no. 34"),
      "attached_to": ["IA639EC5828", "IAE1DF5629B", "I8738C65A44"],
      "verified_against_image": ("Controlled engine reads m321-father-name (fable: 'James Mom', surname unresolved; opus: 'James "
                                 "Mo[--]') and m321-mother-name (fable: 'He[n/u]t Barn[e/a]by'; opus: 'Hen?t Barney'), all controls "
                                 "passed 5 Sep 2026. Typed and dated fields read by the orchestrator at 4x; crops registered "
                                 "E0248-E0252."),
    })
    json.dump(src, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("sources: media/321 registered")

    # ---- events.json
    p = os.path.join(REC, "events.json"); ev = json.load(open(p, encoding="utf-8"))
    assert not any(e["event_id"] in ("E0248","E0249","E0250","E0251","E0252","E0253","E0254") for e in ev)
    ev += [
     {"event_id": "E0248", "type": "death", "person_ahn": 21, "person_name": "Martha \"Mattie\" Moore (Mehling, then Word)",
      "date": "1922-12-13", "date_precision": "day", "place": "Alexandria, Monroe Township, Madison County, Indiana",
      "source_ids": [IMG], "confidence": "CONFIRMED",
      "single_source_reason": "A state death certificate is the primary record of the death.",
      "basis": ("Her own certificate: died 13 Dec 1922 at Alexandria, Madison County; the attending physician certifies "
                "the date. Identity: name Mattie (Elyza) Word, born 20 Oct 1867 - the exact date the card has carried - "
                "husband Chas Word, informant a Mehling son, town Alexandria; FamilySearch's 1900/1910/1920 census index rows "
                "(index only) show Mike Mehling + Mattie (1900) and Charles W. Ward + Mattie with the Mehling children (1910, "
                "1920) in Alexandria. Same person: the birth date, the town and the Mehling children agree."),
      "quote": "DATE OF DEATH Dec 13 1922 · County of Madison, Township Monroe, City Alexandria · FULL NAME Mattie Elyza Word · Widowed · CAUSE OF DEATH Endo-carditis",
      "read_by": READ_BY,
      "note": "FIRST DOCUMENT ON THIS CARD. The card said 'Her 1922 death certificate is the verification instrument' - this is it. Legacy life string matched on both dates."},
     {"event_id": "E0249", "type": "birth", "person_ahn": 21, "person_name": "Martha \"Mattie\" Moore",
      "date": "1867-10-20", "date_precision": "day", "place": "Indiana",
      "source_ids": [IMG], "confidence": "PROBABLE",
      "basis": ("Date of birth and birthplace as stated on her own death certificate by the informant (her son); secondary "
                "information on a death record, so PROBABLE. Arithmetic: 20 Oct 1867 to 13 Dec 1922 is 55 years 1 month 23 "
                "days, exactly the age the certificate states - the two numbers on the document agree. The legacy card "
                "carried this date from member trees with 'New Albany'; the certificate says only 'Ind'."),
      "quote": "DATE OF BIRTH Oct 20 1867 · AGE 55 years 1 month 23 days · BIRTHPLACE OF DECEASED Ind",
      "read_by": READ_BY},
     {"event_id": "E0250", "type": "parentage", "person_ahn": 21, "person_name": "Martha \"Mattie\" Moore",
      "date": "1922-12-13", "date_precision": "day", "place": "Alexandria, Madison County, Indiana",
      "source_ids": [IMG], "confidence": "CONFIRMED",
      "single_source_reason": "Her own death certificate names her parents (CONFIDENCE_POLICY: a death certificate naming the deceased's parents confirms the link).",
      "parents": ["James Moore", "Harriet Barnaby"],
      "basis": ("Her own death certificate names her father and her mother's maiden name. The handwritten names were "
                "controlled-read blind by two readers each (engine targets m321-father-name and m321-mother-name, all "
                "controls passed): FATHER - 'James' agreed by both readers; surname 'Mo' with the remaining strokes "
                "unresolved (fable 'Mom', opus 'Mo[--]'). MOTHER - given name read 'Hen[?]t' by both (fable 'He[n/u]t', opus "
                "'Hen?t': an abbreviation or the informant's spelling; neither reader could make it 'Harriet' from the "
                "strokes); surname fable 'Barn[e/a]by', opus 'Barney' (they differ on one stroke). The chart's James W. "
                "Moore (ahn 42) and Harriet Barnaby (ahn 43) - carried until tonight from member trees only - are the "
                "persons this certificate identifies: the deceased's identity is not in dispute, and 'James Mo..' and "
                "'Hen?t Barn(e)(b)y' are those two names as her son spelled them. The paper is transcribed as read and "
                "NOT normalised; the chart names stay as the chart has them."),
      "quote": "NAME OF FATHER James Mo[?] · BIRTHPLACE OF FATHER England · MAIDEN NAME OF MOTHER Hen[?]t B[a/o]rn[e/a][?]y · BIRTHPLACE OF MOTHER N.Y.",
      "read_by": READ_BY,
      "note": ("THE 42 x 43 -> 21 LINK ON A PRIMARY RECORD, for the first time. New attributes from the same informant: "
               "father born ENGLAND, mother born NEW YORK (E0253, E0254, PROBABLE). The legacy narrative on this card says "
               "her father came from Prince Edward Island - contradicted by this document; conflict opened.")},
     {"event_id": "E0251", "type": "marital_history", "person_ahn": 21, "person_name": "Martha \"Mattie\" Moore",
      "date": "1922-12-13", "date_precision": "day", "place": "Alexandria, Madison County, Indiana",
      "source_ids": [IMG], "confidence": "CONFIRMED",
      "single_source_reason": "Her own certificate states her marital status and husband's name.",
      "basis": ("Certificate: 'Widowed', 'NAME OF HUSBAND Chas Word'. A SECOND marriage: the chart's husband is Michael G. "
                "Mehling (ahn 20, d. 1901 per the legacy card) and the informant is a Mehling son. FamilySearch's 1910 and "
                "1920 census index rows list Mattie with Charles W. Ward and the Mehling children (index only, not captured). "
                "The Ward marriage record is an open route; the certificate's surname 'Word' is the clerk's spelling of Ward."),
      "quote": "Widowed · NAME OF HUSBAND Chas Word · FULL NAME Mattie Elyza Word",
      "read_by": READ_BY},
     {"event_id": "E0252", "type": "burial", "person_ahn": 21, "person_name": "Martha \"Mattie\" Moore",
      "date": "1922-12-16", "date_precision": "day", "place": "Elwood, Madison County, Indiana",
      "source_ids": [IMG], "confidence": "CONFIRMED",
      "single_source_reason": "The certificate's undertaker section records the burial.",
      "basis": "Certificate: place of burial Elwood Ind, date of burial Dec 16 1922, undertaker E. E. Davis[?] of Alexandria. Cemetery not named on the certificate (her daughter May was buried at St. Joseph's, Elwood, in 1974 - not assumed here).",
      "quote": "PLACE OF BURIAL Elwood Ind · DATE OF BURIAL Dec 16 1922 · UNDERTAKER E. E. Davis[?] Alexandria Ind",
      "read_by": READ_BY},
     {"event_id": "E0253", "type": "attribute", "person_ahn": 42, "person_name": "James W. Moore",
      "date": "1922-12-13", "date_precision": "day", "place": "England (birthplace as stated)",
      "source_ids": [IMG], "confidence": "PROBABLE",
      "basis": ("BIRTHPLACE OF FATHER: England, on his daughter Mattie's 1922 death certificate, informant her son (his "
                "grandson). An informant's statement about a grandparent is secondary: PROBABLE. First sourced statement of "
                "any kind on this card; contradicts the legacy narrative's Prince Edward Island (see conflict)."),
      "quote": "NAME OF FATHER James Mo[?] · BIRTHPLACE OF FATHER England",
      "read_by": READ_BY},
     {"event_id": "E0254", "type": "attribute", "person_ahn": 43, "person_name": "Harriet Barnaby",
      "date": "1922-12-13", "date_precision": "day", "place": "New York (birthplace as stated)",
      "source_ids": [IMG], "confidence": "PROBABLE",
      "basis": ("BIRTHPLACE OF MOTHER: N.Y., on her daughter Mattie's 1922 death certificate, informant her grandson. "
                "Secondary information: PROBABLE. First sourced statement on this card. The legacy narrative's 'a mother "
                "from New York' agrees."),
      "quote": "MAIDEN NAME OF MOTHER Hen[?]t B[a/o]rn[e/a][?]y · BIRTHPLACE OF MOTHER N.Y.",
      "read_by": READ_BY},
    ]
    json.dump(ev, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("events: E0248-E0254 written")

    # ---- readings.json (crop coordinates, rule 22)
    crop.record(IMG, fr(640,270,1070,320), 4, "Dec 13 1922", "E0248-deathdate", note="DATE OF DEATH field.")
    crop.record(IMG, fr(500,210,900,270), 4, "Mattie Elyza Word", "E0248-fullname", note="FULL NAME field; 'Word' is the clerk's spelling of Ward.")
    crop.record(IMG, fr(280,390,470,430), 4, "Oct 20 1867", "E0249-dob", note="DATE OF BIRTH field; same crop served as control 'Oct' in the engine runs.")
    crop.record(IMG, fr(300,600,560,665), 4, "James Mo[?] [fable: 'James Mom' surname unresolved; opus: 'James Mo[--]']", "E0250-father",
                note="NAME OF FATHER. Engine target m321-father-name, two blind readers, controls passed.")
    crop.record(IMG, fr(300,685,600,745), 4, "Hen[?]t B[a/o]rn[e/a][?]y [fable: 'He[n/u]t Barn[e/a]by'; opus: 'Hen?t Barney']", "E0250-mother",
                note="MAIDEN NAME OF MOTHER. Engine target m321-mother-name, two blind readers, controls passed; they differ on one stroke of the surname.")
    crop.record(IMG, fr(270,345,530,400), 4, "Chas Word", "E0251-husband", note="NAME OF HUSBAND field.")
    crop.record(IMG, fr(630,770,1070,835), 4, "Elwood Ind / Dec 16 1922", "E0252-burial", note="PLACE and DATE OF BURIAL fields.")
    print("readings: 7 crops registered")

    # ---- persons.json: attach the document
    p = os.path.join(REC, "persons.json"); ps = json.load(open(p, encoding="utf-8"))
    for a in (21, 42, 43):
        per = next(x for x in ps if x.get("ahn") == [a])
        if IMG not in per.setdefault("source_ids", []):
            per["source_ids"].append(IMG)
    json.dump(ps, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("persons: 21, 42, 43 attached")

    # ---- conflicts.json: the Prince Edward Island claim
    p = os.path.join(REC, "conflicts.json"); cf = json.load(open(p, encoding="utf-8"))
    nums = [int(c["conflict_id"][1:]) for c in cf if re.fullmatch(r"C\d+", c.get("conflict_id") or "")]
    cid = f"C{max(nums)+1:03d}"
    cf.append({
      "conflict_id": cid, "status": "OPEN", "severity": "low", "subject_ahn": 42, "subject_name": "James W. Moore",
      "question": "Where was James W. Moore born - Prince Edward Island or England?",
      "positions": [
        {"claim": "Prince Edward Island", "support": "The legacy narrative on his daughter Mattie's card (ahn 21): 'daughter of a father from PRINCE EDWARD ISLAND'. Unsourced - member trees only.", "type": "narrative"},
        {"claim": "England", "support": "Mattie's own 1922 Indiana death certificate (media/321), BIRTHPLACE OF FATHER: England; informant her son, his grandson.", "type": "record (informant statement)"}],
      "evidence": [IMG],
      "note": "Neither statement is his own record. Recorded rather than smoothed: the site has published Prince Edward Island; a document now says England.",
      "resolves_if": "His own record: a census enumeration of James W. Moore (1850, 1860 or 1870) giving his birthplace; his 1875 death record or obituary; or his marriage record. Any of these is senior to a grandson's statement in 1922.",
      "opened": "2026-09-05"})
    json.dump(cf, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("conflicts:", cid, "opened")

if __name__ == "__main__":
    main()
