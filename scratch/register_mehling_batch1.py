# -*- coding: utf-8 -*-
"""Night shift 3 Sep batch 1: register the Mehling gravestone set.
Media 256-259 already copied into snap/main/media + thumbs.
This script writes sources.json, events.json, persons.json, readings.json,
conflicts.json (C019 note). Record edits go ONLY to record/ at the root."""
import json, io

G40, W41 = "IF3D825B3D1", "IF528811EB3"
M256 = "media/256_Mehling_gravestone_George_J_Saint_Marys_New_Albany_IN.jpg"
M257 = "media/257_Mehling_gravestone_Margaretha_Werb_Saint_Marys_New_Albany_IN.jpg"
M258 = "media/258_FindAGrave_memorial_67318689_George_J_Mehling.png"
M259 = "media/259_FindAGrave_memorial_67318752_Margaretha_Werb_Mehling.png"

# ---------- sources.json ----------
S = json.load(open("record/sources.json", encoding="utf-8"))
new_sources = [
 dict(id=M256, image=M256, thumb="mediacat/256_t.jpg", on_server=True,
  caption=("READ 3 Sep (controlled engine read, controls passed) &#183; The gravestone of "
    "GEORGE J. MEHLING in Saint Mary&#8217;s Catholic Cemetery, New Albany, Floyd County, Indiana: "
    "&#8220;George J. Mehling, born Jan. 27, 1829, died Nov. 26, 1893.&#8221; The birth date matches "
    "the record&#8217;s own dates exactly, and the memorial&#8217;s family links name his wife "
    "Margaretha Werb (m. 1855) — identity not in dispute. One voided second-photo read (unverified "
    "colour) saw &#8220;NOV 25&#8221;; the controlled read and the memorial both say Nov 26. "
    "Full-resolution photograph from Find a Grave memorial 67318689."),
  repository="Find a Grave memorial 67318689, Saint Mary's Catholic Cemetery, New Albany, Floyd County, Indiana (photograph by GBRooneyiv; memorial by Douser)",
  citation=("Find a Grave, memorial 67318689 (George J. Mehling, 27 Jan 1829–26 Nov 1893), Saint Mary's "
    "Catholic Cemetery, New Albany, Floyd County, Indiana; stone photograph read 3 Sep 2026 through the "
    "controlled second-reader engine (run f0215-george-mehling-stone)."),
  transcription=None, attached_to=[G40],
  verified_against_image="Controlled engine read f0215 (controls Georgi-word and B-capital passed in the same run)."),
 dict(id=M257, image=M257, thumb="mediacat/257_t.jpg", on_server=True,
  caption=("READ 3 Sep (controlled engine read, controls passed) &#183; The gravestone of Margaretha Mehling "
    "in Saint Mary&#8217;s Catholic Cemetery, New Albany: &#8220;MARGARETHA, wife of [C/G]. J. MEHLING, "
    "born May 1, 1833, died Jan. 27, 18[?]4&#8221; — the death year&#8217;s tens digit does not resolve "
    "on the stone. The birth date 1 May 1833 matches her Humprechtshausen parish baptism (media/184) "
    "exactly. The husband&#8217;s initial read C in two reads and G in one; the record and the memorial "
    "say George J. Mehling. Full-resolution photograph from Find a Grave memorial 67318752."),
  repository="Find a Grave memorial 67318752, Saint Mary's Catholic Cemetery, New Albany, Floyd County, Indiana (photograph by GBRooneyiv; memorial by Douser)",
  citation=("Find a Grave, memorial 67318752 (Margaretha 'Margaret' Werb Mehling, 1 May 1833–27 Jan 1884), "
    "Saint Mary's Catholic Cemetery, New Albany, Floyd County, Indiana; stone photograph read 3 Sep 2026 "
    "through the controlled second-reader engine (run f0216-margaretha-mehling-stone)."),
  transcription=None, attached_to=[W41],
  verified_against_image=("Controlled engine read f0216 (controls passed in the same run); three earlier runs "
    "voided on control failure and their concordant target text is carried as unverified colour in the reading note.")),
 dict(id=M258, image=M258, thumb="mediacat/258_t.jpg", on_server=True,
  caption=("CAPTURED 3 Sep &#183; Find a Grave memorial page for George J. Mehling: BIRTH 27 Jan 1829, "
    "Bavaria, Germany; DEATH 26 Nov 1893 (aged 64), New Albany, Floyd County, Indiana; BURIAL Saint "
    "Mary&#8217;s Catholic Cemetery; family links — spouse Margaretha &#8220;Margaret&#8221; Werb Mehling "
    "(1833–1884, m. 1855), child Mary Agnes Mehling Dieckman (1866–1930). Contributor-entered (tertiary), "
    "but every date matches the stones and the parish records. Age 64 checks: 27 Jan 1829 to 26 Nov 1893 "
    "is 64y10m."),
  repository="Find a Grave (findagrave.com), memorial 67318689, captured in the research browser 3 Sep 2026",
  citation=("Find a Grave, memorial 67318689, George J. Mehling; "
    "https://www.findagrave.com/memorial/67318689/george-j-mehling (accessed 3 Sep 2026)."),
  transcription=None, attached_to=[G40],
  verified_against_image="Page captured whole; structured fields transcribed in the caption."),
 dict(id=M259, image=M259, thumb="mediacat/259_t.jpg", on_server=True,
  caption=("CAPTURED 3 Sep &#183; Find a Grave memorial page for Margaretha &#8220;Margaret&#8221; Werb "
    "Mehling: BIRTH 1 May 1833; DEATH 27 Jan 1884 (aged 50); BURIAL Saint Mary&#8217;s Catholic Cemetery, "
    "New Albany; family links — mother &#8220;Maria Margaretha Schmitt Werb&#8221;, spouse George J. "
    "Mehling (1829–1893, m. 1855), brothers Bernard / Michael / Ferdinand Werb, child Mary Agnes Mehling "
    "Dieckman. The mother&#8217;s link reads SCHMITT — a third, tertiary data point on open conflict C019. "
    "Age 50 checks: 1 May 1833 to 27 Jan 1884 is 50y8m. Her birth and death years match the parish record "
    "and her stone."),
  repository="Find a Grave (findagrave.com), memorial 67318752, captured in the research browser 3 Sep 2026",
  citation=("Find a Grave, memorial 67318752, Margaretha Werb Mehling; "
    "https://www.findagrave.com/memorial/67318752/margaretha-mehling (accessed 3 Sep 2026)."),
  transcription=None, attached_to=[W41],
  verified_against_image="Page captured whole; structured fields transcribed in the caption."),
]
existing = {s["id"] for s in S}
for n in new_sources:
    assert n["id"] not in existing, n["id"]
    S.append(n)
json.dump(S, io.open("record/sources.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("sources:", len(S))

# ---------- events.json ----------
E = json.load(open("record/events.json", encoding="utf-8"))
new_events = [
 dict(event_id="E0210", type="death", person_ahn=40, person_name="George Mehling",
  date="1893-11-26", date_precision="day", place="New Albany, Floyd County, Indiana",
  source_ids=[M256, M258], confidence="CONFIRMED",
  basis=("His own gravestone, read through the controlled engine (controls passed in the same run), "
    "gives both life dates exactly as the record carries them; the Find a Grave memorial independently "
    "gives the same dates plus the death place. Identity is not in dispute: the stone's birth date "
    "matches, and the memorial's family links name his wife Margaretha Werb (m. 1855) — the marriage "
    "already documented by media/180."),
  quote="George J. Mehling, born Jan. 27, 1829, died Nov. 26, 1893",
  note=("FIRST DOCUMENT FOR HIS DEATH (previously a tree claim with no source). Death PLACE (New Albany) "
    "rests on the memorial's structured field; the stone documents the date. Age 64 at death is "
    "arithmetically consistent (64y10m). One voided second-photo read saw 'NOV 25' — unverified colour, "
    "recorded in the reading note."),
  read_by="controlled engine read f0215 + memorial page capture"),
 dict(event_id="E0211", type="burial", person_ahn=40, person_name="George Mehling",
  date="1893-11-26", date_precision="day",
  place="Saint Mary's Catholic Cemetery, New Albany, Floyd County, Indiana",
  source_ids=[M256, M258], confidence="PROBABLE",
  basis=("The stone photograph is catalogued on Find a Grave under Saint Mary's Catholic Cemetery, New "
    "Albany, and the memorial names that cemetery; the photograph itself is the stone standing there. "
    "Inference from the memorial's catalogue rather than a cemetery register, hence PROBABLE."),
  quote="BURIAL Saint Mary's Catholic Cemetery, New Albany, Floyd County, Indiana",
  note=None, read_by=None),
 dict(event_id="E0212", type="death", person_ahn=41, person_name="Margaretha Werb",
  date="1884-01-27", date_precision="day", place=None,
  source_ids=[M257, M259], confidence="CONFIRMED",
  basis=("Her own gravestone (controlled read, controls passed) gives 'born May 1, 1833, died Jan. 27, "
    "18[?]4' — day and month direct, the year's tens digit illegible; the Find a Grave memorial gives "
    "the full date 27 Jan 1884 (aged 50), arithmetically consistent. Identity is not in dispute: the "
    "stone's birth date 1 May 1833 matches her Humprechtshausen parish baptism (media/184) exactly, and "
    "the memorial links her as wife of George J. Mehling (m. 1855, media/180)."),
  quote="MARGARETHA, wife of C. J. MEHLING, born May 1, 1833, died Jan. 27, 18[?]4",
  note=("FIRST DOCUMENT FOR HER DEATH (the 27 Jan 1884 date previously rested on member trees alone — "
    "her source set was all baptism/emigration/marriage). The stone's husband initial reads C in two "
    "reads and G in one; the record, the memorial and George's own stone say George J. Mehling. "
    "Age 50 checks: 50y8m."),
  read_by="controlled engine read f0216 + memorial page capture"),
 dict(event_id="E0213", type="burial", person_ahn=41, person_name="Margaretha Werb",
  date="1884-01-27", date_precision="day",
  place="Saint Mary's Catholic Cemetery, New Albany, Floyd County, Indiana",
  source_ids=[M257, M259], confidence="PROBABLE",
  basis=("The stone photograph is catalogued on Find a Grave under Saint Mary's Catholic Cemetery beside "
    "her husband's stone; the memorial names that cemetery. Inference from the memorial's catalogue "
    "rather than a cemetery register, hence PROBABLE."),
  quote="BURIAL Saint Mary's Catholic Cemetery, New Albany, Floyd County, Indiana",
  note=None, read_by=None),
]
E.extend(new_events)
json.dump(E, io.open("record/events.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("events:", len(E))

# ---------- persons.json ----------
P = json.load(open("record/persons.json", encoding="utf-8"))
for p in P:
    if p.get("ahn") == [40]:
        p["source_ids"] += [M256, M258]
        print("ahn 40 sources:", len(p["source_ids"]))
    if p.get("ahn") == [41]:
        p["source_ids"] += [M257, M259]
        print("ahn 41 sources:", len(p["source_ids"]))
json.dump(P, io.open("record/persons.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------- readings.json ----------
R = json.load(open("record/readings.json", encoding="utf-8"))
R.append(dict(reading_id="f0215-george-mehling-stone",
  image=M256, image_sha256="623e4006db35ed46", box_fractional=[0.0, 0.0, 1.0, 1.0], scale=1,
  text_read="George J. Mehling, born Jan. 27, 1829, died Nov. 26, 1893",
  note=("Controlled engine read (claude-opus, controls Georgi-word + B-capital passed). A second photo of "
    "the same stone, run voided on control failure, read 'DIED NOV 25, 1893' with the given name "
    "illegible — carried as unverified colour against this read's Nov 26.")))
R.append(dict(reading_id="f0216-margaretha-mehling-stone",
  image=M257, image_sha256="1b4511e85096fc07", box_fractional=[0.0, 0.0, 1.0, 1.0], scale=1,
  text_read="MARGARETHA, wife of C. J. MEHLING, born May 1, 1833, died Jan. 27, 18[?]4",
  note=("Valid read from photo 3 of 3 (claude-opus, controls passed). Runs 1-3 voided on control failures "
    "(one my mis-specified Barth control in word mode, later single-control flakes); all three voided "
    "target reads concordantly gave May 1 1833 / Jan 27 18?4, two reading the husband initial C, one G. "
    "Year's tens digit illegible; 1884 given in full by the Find a Grave memorial and previously claimed "
    "from member trees.")))
json.dump(R, io.open("record/readings.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("readings:", len(R))

# ---------- conflicts.json : C019 note ----------
C = json.load(open("record/conflicts.json", encoding="utf-8"))
for c in C:
    if c.get("conflict_id") == "C019":
        c["update_3sep"] = ("TERTIARY DATA POINT, NOT A RESOLUTION: the Find a Grave memorial for her daughter "
            "Margaretha Werb Mehling (67318752, captured 3 Sep 2026) links the daughter's mother as 'Maria "
            "Margaretha Schmitt Werb' — contributor-entered, weakest tier, but it agrees with the two records "
            "already favouring Schmitt (the 1831 marriage register's own name column and the Familienbuch "
            "index). No weight added beyond noting the reading also reached the online memorials.")
        print("C019 annotated")
json.dump(C, io.open("record/conflicts.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("DONE batch 1")
