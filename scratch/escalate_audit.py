# -*- coding: utf-8 -*-
"""Night shift 3 Sep, Track A escalation: decisive controlled opus reads for
every scan mismatch/unreadable. One consolidated target per IMAGE where
several events cite the same page. Logs to scratch/escalation_results.jsonl
append-only as each run finishes."""
import json, subprocess, sys, io, os, datetime

WS = r"C:\Users\derek\hunter-knotts"
M = os.path.join(WS, "snap", "main", "media")
CTL_G = "name=g;base=JXKQUDSXOQEVCLJFWWVORHPL;region=1989,2197,191,69;expect=Georgi"
CTL_B = "name=b;base=JXKQUDSXOQEVCLJFWWVORHPL;region=882,1205,162,67;expect=B"

JOBS = [
 # (target_id, image, region, scale, question, note)
 ("audit2-E0047-hurter-hunter",
  os.path.join(M, "122_Richmond_Hunter_Estate_1904.jpeg"), "0,0,2251,3144", 2,
  "This is a Kentucky deed/assignment from 1904. Find every occurrence of the surname of the deceased whose heirs are selling (the man called the late Richmond ______). Read that surname letter by letter at magnification. Is it HUNTER or HURTER or something else? Quote three occurrences exactly as written, including any signature. State clearly: the surname as carved/written, letter by letter.",
  "scan read Hurter everywhere; chart says Hunter (ahn 32 line)"),
 ("audit2-folio72-1801-page-content",
  os.path.join(M, "218_Mechenried_marriages_folio72_1801_BOTH_Werb_marriages.jpg"), "0,0,2984,2748", 2,
  "This is a double page of an 18th-century German Catholic marriage register. FIRST: state the years actually covered by the entries on this page (read several dates). THEN list each marriage entry on the page: date, groom's name, bride's name. Is there an entry for 24 November 1801 joining Valentinus Werb and Anna Dorothea Brünerin? Answer MATCH / MISMATCH / UNREADABLE for that specific entry, and transcribe that entry letter by letter if present.",
  "E0063 scan said page reads 1782 marriages; E0068 scan found Valentini Werb text on it — direct disagreement"),
 ("audit2-folio97-1777-page-content",
  os.path.join(M, "216_Mechenried_baptisms_folio97_AnnaDorothea_Bruenner_1777.jpg"), "0,0,3015,2748", 2,
  "This is a double page of an 18th-century German Catholic baptism register. Find the February 1777 baptism of Anna Dorothea, child of Kaspar Brüner and Agnes nata Heinlein. Transcribe that entry letter by letter including the levante (godparent) line. Also state whether the godparent line contains the words 'Levante Nicolao Brüner pastore' or any Brüner godparent. Answer MATCH / MISMATCH / UNREADABLE for each claim, transcribing only what the ink supports.",
  "E0060+E0200 both unreadable at scan"),
 ("audit2-folio39-1776-entry",
  os.path.join(M, "228_Mechenried_marriages_folio39_1776_KASPAR_BRUENNER_marriage.jpg"), "0,0,2974,2748", 2,
  "This is a double page of an 18th-century German Catholic marriage register. Find the 1776 marriage of Kaspar Brüner. Transcribe the ENTIRE entry letter by letter: date, groom's full description with his parents, bride's full description with her parents. The record claims the bride's parents are 'Sigismundi Bäumlein inquilini ibidem et Agathae natae Schewingin' and a prior marriage note 'Margarethae natae Schäfferin p:m:'. State MATCH / MISMATCH / UNREADABLE for each of those two phrases separately.",
  "E0096/E0106/E0107/E0108 unreadable at scan"),
 ("audit2-E0109-petrus-marriage",
  os.path.join(M, "232_Mechenried_marriages_folio7_1751_PETRUS_BRUENNER_marriage.jpg"), "0,0,3015,2748", 2,
  "This is a double page of an 18th-century German Catholic marriage register (folio 7, year 1751). Find the August 1751 marriage entry of Joannes Petrus Brünner, sartor (tailor), son of Joannis Brunner pastoris ovium (shepherd) of Humprechtshausen. Transcribe the entry letter by letter including day, occupation, parent names. State MATCH / MISMATCH / UNREADABLE for: 'Adolescens Joannes Petrus Brünner sartor, Joannis Brunner pastoris ovium ibidem p:m:'.",
  "E0109 unreadable at scan"),
 ("audit2-E0001-field9",
  os.path.join(M, "158_1948_Levi_L_Hunter_death_certificate.jpg"), "0,0,626,609", 2,
  "This is a 1948 Indiana death certificate. Read field 7 (birth date) and field 9 (birthplace) EXACTLY. What county is written in field 9 — transcribe it letter by letter. Is it Jessamine, Jammomine, or something else? Also read the name and birth date of the deceased.",
  "scan: document says Jessamine, record quote says Jammomine"),
 ("audit2-E0011-windmuehle",
  os.path.join(M, "186_Mechenried_MichaelWerb_marriage_13Sept1831.jpg"), "0,0,4499,597", 2,
  "This is a strip crop of one 1831 German marriage register entry (Michael Werb). Transcribe the whole strip letter by letter, especially any date-place phrase like '29 Sept. 1805 in der Wind=muhle'. State MATCH / MISMATCH / UNREADABLE for that phrase and transcribe exactly what is there.",
  "E0010/E0011 scan: date ambiguous 1801/1805, no Wind=muhle resolved"),
 ("audit2-E0155-media016",
  os.path.join(M, "016_Walker_Kilgore_marriage_index_page.jpg"), "0,0,309,400", 3,
  "This is a low-resolution page (309x400 px — a thumbnail). Report honestly: what surnames and date ranges ARE legible on this page? Is any entry for KILGORE or LEER (1889) or DUNCAN or MORISON (1905) readable? If not readable at this resolution, say UNREADABLE and describe what you CAN see.",
  "citation integrity: E0155/E0156 cite this page"),
 ("audit2-E0032-1900-marital",
  os.path.join(M, "159_1900_census_Levi_Hunter_household_Center_Howard.jpg"), "0,0,2085,441", 2,
  "This is a strip of the 1900 US census. Read Levi Hunter's row: his marital status column (M, W, D, or S with years married). What EXACTLY is written? State MATCH / MISMATCH / UNREADABLE for the claim '1900: M 19'.",
  "E0032 unreadable at scan"),
 ("audit2-E0037-mary-age",
  os.path.join(M, "146_1850_Jessamine_p_both_Hunter_households.jpg"), "0,0,2200,2433", 2,
  "This is the 1850 US census page with two Hunter households. Find Mary Hunter (wife, born Virginia). Read her age digit carefully. Is it 51 or 41 or something else? State MATCH / MISMATCH / UNREADABLE for 'Mary Hunter 51 f blank Virginia' and give the exact digits you see for her row.",
  "E0037 scan: age digit unresolvable"),
 ("audit2-E0116-margaret-row",
  os.path.join(M, "227_1880_census_Pipe_Creek_Madison_IN_Birkinbine_household.jpg"), "0,0,1260,1100", 2,
  "This is the 1880 US census, Birkinbine household. Read Margaret Birkinbine's row exactly: name, age, relation, occupation, birthplace, parents' birthplaces. State MATCH / MISMATCH / UNREADABLE for 'Margaret W F 24 wife keeping house N.C. / N.C.'.",
  "E0116 scan: name begins M, rest unresolvable"),
 ("audit2-E0132-synthia-digits",
  os.path.join(M, "091_Synthia_Harrod_Montgomery_Headstone.jpeg"), "0,0,640,480", 3,
  "This is a 19th-century gravestone photograph. Transcribe every legible word and number. Then answer specifically: what is the FULL death date (month, day, year) and the age line (years, months, days)? Mark every digit that will not resolve as [?]. State MATCH / MISMATCH / UNREADABLE against: died Jan 1[?] 186[?], aged [?]9Y [?]M [?]D.",
  "E0132 scan could not resolve digits"),
 ("audit2-E0148-reynolds-photo",
  os.path.join(M, "012_Pvt_Thomas_Reynolds_Burial.jpeg"), "0,0,400,300", 3,
  "This is a 400x300 photograph described as 'Believed Burial Site of Pvt Thomas Reynolds'. Is there ANY legible text in the photograph (sign, marker, stone)? Transcribe whatever text is visible; if none is legible say so plainly. Do not guess.",
  "E0148 scan: markers present, inscriptions unreadable"),
 ("audit2-E0076-familienbuch-entry",
  os.path.join(M, "221_Familienbuch_index_p6_BRUENNER_KASPAR_entry.jpg"), "0,0,3341,2676", 2,
  "This is from the Humprechtshausen Familienbuch surname index. Find the entry for BRUENNER (or Brüner) KASPAR. Transcribe it letter by letter — what house number, spouse names, and page references does the index give for him?",
  "E0076 method_finding on household-sheet format; scan unreadable"),
]

out_path = os.path.join(WS, "scratch", "escalation_results.jsonl")
log = io.open(out_path, "a", encoding="utf-8")
for tid, img, region, scale, question, note in JOBS:
    ts = datetime.datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] RUN {tid}", flush=True)
    cmd = [sys.executable, os.path.join(WS, "tools", "reading_engine.py"), "ask",
           "--id", tid, "--image", img, "--region", region, "--scale", str(scale),
           "--question", question,
           "--control", CTL_G, "--control", CTL_B,
           "--reader", "claude-opus"]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=WS, timeout=900)
    tail = "\n".join((r.stdout or "").strip().splitlines()[-3:])
    print("   ->", tail[:200], flush=True)
    log.write(json.dumps({"target": tid, "image": os.path.basename(img),
                          "rc": r.returncode, "summary": tail,
                          "ts": datetime.datetime.now().isoformat(timespec="seconds")},
                         ensure_ascii=False) + "\n")
    log.flush()
print("ALL DONE", flush=True)
