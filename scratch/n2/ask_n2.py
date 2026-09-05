# -*- coding: utf-8 -*-
"""5 Sep 2026 afternoon (lane C): blind controlled reads (rule 26) of the handwritten evidence captured
for the Graves/Birkinbine/Williams chain (media/330-335) and Rebecca Stephens' 1927 certificate (media/334).
Controls are same-hand words pre-scaled by hand (engine flaw ii, NEXT_SESSION section 2). One target id per
question; claude-opus on every target, claude-sonnet as the second reader on the census rows."""
import subprocess, sys, os
WS = r"C:\Users\derek\hunter-knotts"
N2 = os.path.join(WS, "scratch", "n2")
M = os.path.join(WS, "snap", "main", "media")
def img(n): return os.path.join(M, n)
def ctl(name, fname, expect): return f"name={name};image={os.path.join(N2, fname)};expect={expect}"
S60 = "an 1860 United States census population schedule, handwritten in English cursive"
S70 = "an 1870 United States census population schedule, handwritten in English cursive"
S10 = "a 1910 United States census population schedule, handwritten in English cursive"
S20 = "a 1920 United States census population schedule, handwritten in English cursive"
S27 = "a 1927 Indiana death certificate, typed form with handwritten entries in English cursive"
I330 = img("330_1860_census_Chinquepin_Davie_NC_p52_Graves_hh391.jpg")
I331 = img("331_1870_census_Pipe_Creek_Madison_IN_p42_Graves_hh299.jpg")
I332 = img("332_1910_census_Monroe_Twp_Madison_IN_ED108_sheet11B_Birkinbine.jpg")
I333 = img("333_1920_census_Monroe_Twp_Madison_IN_ED122_sheet4B_Williams.jpg")
I334 = img("334_Stephens_Rebecca_Ann_Birkinbine_1927_Indiana_death_certificate.jpg")
I335 = img("335_1860_census_Lafayette_Twp_Madison_IN_p84_Birkinbine_hh603.jpg")
RUNS = [
 ("m330-graves-hh391-lines23-29", I330, "330,3880,1720,840", 1, S60,
  [ctl("f", "ctl330_farmer_x2.jpg", "Farmer"), ctl("c", "ctl330_clarksville_x2.jpg", "Clarksville")],
  "This crop holds seven consecutive lines (numbered 23 to 29 at the left edge) of an 1860 census population schedule: columns dwelling number, family number, name, age, sex. Transcribe every line in full, one line per row, letter by letter for each name and digit by digit for each number; mark every letter or digit that will not resolve.",
  ("claude-opus", "claude-sonnet")),
 ("m331-graves-hh299-lines22-25", I331, "250,2610,2100,390", 1, S70,
  [ctl("f", "ctl331_frankton_x2.jpg", "Frankton"), ctl("r", "ctl331_farmer_x2.jpg", "Farmer")],
  "This crop holds four consecutive lines (numbered 22 to 25 at the left edge) of an 1870 census population schedule: columns dwelling number, family number, name (surname first on the first line, then given names), age, sex, color, occupation, value of real estate, value of personal estate, place of birth. Transcribe every line in full, one line per row, letter by letter for each name and place and digit by digit for each number; mark every letter or digit that will not resolve.",
  ("claude-opus", "claude-sonnet")),
 ("m332-birkinbine-lines92-93", I332, "150,2130,2050,170", 1, S10,
  [ctl("f", "ctl332_farmer_x3.jpg", "farmer"), ctl("n", "ctl332_ncarolina_x3.jpg", "North Carolina")],
  "This crop holds the left half of three or four consecutive lines of a 1910 census population schedule (slivers of the lines above and below may show): columns dwelling number, family number, name (surname then given name), relation to head, sex, color, age, marital status, years of present marriage, children born, children living, place of birth of this person, of father, of mother. Transcribe the two full lines in the middle in full, one line per row, letter by letter for names and places and digit by digit for numbers; mark every letter or digit that will not resolve.",
  ("claude-opus", "claude-sonnet")),
 ("m333-williams-lines71-72", I333, "200,1440,2000,120", 1, S20,
  [ctl("c", "ctl333_carpenter_x3.jpg", "Carpenter"), ctl("f", "ctl333_farmer_x3.jpg", "farmer")],
  "This crop holds the left half of two consecutive lines (numbered 71 and 72 at the left edge) of a 1920 census population schedule, with slivers of the lines above and below: columns dwelling number, family number, name (surname then given name), relation to head, home owned or rented, sex, color, age, marital status, then (after several blank columns) whether able to read and write, and place of birth of this person. Transcribe both lines in full, one line per row, letter by letter for names and places and digit by digit for numbers; mark every letter or digit that will not resolve.",
  ("claude-opus", "claude-sonnet")),
 ("m334-stephens-name-block", I334, "320,790,1040,530", 1, S27,
  [ctl("p", "ctl334_pulmonary_x2.jpg", "Pulmonary"), ctl("h", "ctl334_heritage_x2.jpg", "Heritage")],
  "This crop is the personal-particulars block of a 1927 death certificate, handwritten entries on a typed form: the fields SEX, COLOR OR RACE, marital status (write the word), NAME OF HUSBAND OR WIFE, DATE OF BIRTH (year), AGE (years), OCCUPATION. Transcribe every handwritten entry field by field, letter by letter for names and words, digit by digit for numbers; mark every letter or digit that will not resolve.",
  ("claude-opus",)),
 ("m334-stephens-residence-burial", I334, "1370,1880,1060,530", 1, S27,
  [ctl("p", "ctl334_pulmonary_x2.jpg", "Pulmonary"), ctl("h", "ctl334_heritage_x2.jpg", "Heritage")],
  "This crop is the lower right block of a 1927 death certificate, handwritten entries on a typed form: LENGTH OF RESIDENCE at place of death, Where was disease contracted, Former or Usual Residence, PLACE OF BURIAL OR REMOVAL, DATE OF BURIAL, UNDERTAKER, WAS THE BODY EMBALMED, ADDRESS, EMBALMER'S LICENSE No. Transcribe every handwritten entry field by field, letter by letter for names and places, digit by digit for numbers; mark every letter or digit that will not resolve.",
  ("claude-opus",)),
 ("m335-birkinbine-hh603-lines8-13", I335, "250,2000,1750,750", 1, S60,
  [ctl("f", "ctl335_farmer_x2.jpg", "Farmer"), ctl("a", "ctl335_anderson_x2.jpg", "Anderson")],
  "This crop holds six consecutive lines (numbered 8 to 13 at the left edge) of an 1860 census population schedule: columns dwelling number, family number, name (a surname on the first line, then 'Do' for ditto), age, sex. Transcribe every line in full, one line per row, letter by letter for each name (the surname on the first line especially) and digit by digit for each number; mark every letter or digit that will not resolve.",
  ("claude-opus",)),
]
only = set(sys.argv[1:])
for tid, image, region, scale, script, ctls, q, readers in RUNS:
    if only and tid not in only: continue
    for reader in readers:
        cmd = [sys.executable, os.path.join(WS, "tools", "reading_engine.py"), "ask", "--id", tid, "--image", image,
               "--region", region, "--scale", str(scale), "--question", q, "--script", script, "--reader", reader]
        for c in ctls: cmd += ["--control", c]
        r = subprocess.run(cmd, cwd=WS, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=1200)
        print(f"=== {tid} / {reader} rc={r.returncode}", flush=True); print(r.stdout, flush=True)
        if r.stderr.strip(): print("--stderr--"); print(r.stderr[-2000:], flush=True)
