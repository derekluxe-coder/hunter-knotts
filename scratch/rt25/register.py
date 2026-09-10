# -*- coding: utf-8 -*-
"""10 Sep 2026 - RT0025 registered.

  378  INDIANA STATE BOARD OF HEALTH CERTIFICATE OF DEATH no. 3536 - HENRY O. MOORE
       of 1923 Rear Market Street, New Albany, Floyd County; died 24 April 1907 aged
       55 years 1 month 10 days; born 14 March 1852 INDIANA; laborer; wife Almelia
       Moore; NAME OF FATHER JAMES MOORE, BIRTHPLACE OF FATHER **IRELAND**; MAIDEN
       NAME OF MOTHER HARRIETT BARRASS[I]AL[Y], BIRTHPLACE OF MOTHER **NEW YORK**;
       informant Amelia Moore; buried Fairview, New Albany, 26 April 1907; undertaker
       Lottich Bros.                                       route RT0025, 10 Sep 16:01:27

WHY THIS RECORD. The Fairview burial register (image 355, registered 6 Sep) records
HARRIET MOORE, ahn 43, buried 24 July 1889 in a lot owned by HENRY O. MOORE - and the
record has carried him since as "the lead for the Moore family". He was her son: his own
certificate names James Moore and Harriett as his parents. So the couple at ahn 42 x 43
is now named on a SECOND child's record, eighteen years before Mattie's, in another
clerk's hand and by another informant.

WHAT IT SETTLES AND WHAT IT OPENS.
  * HARRIET'S BIRTHPLACE. New York, read blind at high confidence. That is the THIRD
    independent statement - the 1889 Fairview register ("born New York", image 355) and
    Mattie's own 1922 certificate ("BIRTHPLACE OF MOTHER N.Y.", image 321) are the other
    two. Three records, three informants, three decades: it is as settled as an
    informant fact gets.
  * JAMES W. MOORE'S BIRTHPLACE IS NOW A THREE-WAY CONFLICT. This certificate says
    IRELAND, read blind at high confidence with the reader excluding Iceland and
    Cleveland on stroke count. Mattie's 1922 certificate says ENGLAND. The family prose
    says Prince Edward Island. C051 gets its third position. Note the pattern: William
    H. Stephens of the same town has exactly the same England/Ireland split (C061).
  * IT DOES NOT FILL SLOTS 84/85. It names James's children, not James's parents. Said
    plainly.
"""
import hashlib
import json
import os
import shutil
import sys

from PIL import Image

WS = r"C:\Users\derek\hunter-knotts"
sys.path.insert(0, WS)
REC = os.path.join(WS, "record")
Image.MAX_IMAGE_PIXELS = None
import crop
import look

M378 = ("media/378_1907_Indiana_death_certificate_3536_Henry_O_Moore_New_Albany_Floyd.jpg")
SRCFILE = r"scratch\rt25\henry_o_moore_dc1907.jpg"
CAPTURED = "2026-09-10T16:04:30"
W, H = 3768, 2871

# reading_id -> (native [x,y,w,h], text, note, [engine target ids])
READINGS = {
 "RT25-378-name": ([1350, 650, 950, 100], "Henry [A/C/O]. Moore",
   "Both strong readers, controls passed. 'Henry' and 'Moore' agreed by both; THE MIDDLE "
   "INITIAL DOES NOT RESOLVE and is carried with every alternative the readers named - "
   "cowork-fable read A, cowork-opus refused to choose between C, A and O and said so "
   "outright ('the controls give me no C, A or O in this hand to measure it against, "
   "which is precisely why I will not pick one on gestalt'). Ancestry's index of this "
   "certificate gives O. NOTE, and it is the protocol working: cowork-opus reported that "
   "its own injected start-up context named the surname HUNTER, treated it as a live "
   "decoy, tested it against the strokes and EXCLUDED it on two independent grounds - no "
   "medial t-ascender with a crossbar, and a terminal sub-baseline descender where "
   "Hunter would end on an r.", ["h1907-name"]),
 "RT25-378-dob": ([880, 1005, 1050, 95], "Mar 14 1852",
   "Both strong readers, controls passed, agreed on the row, each naming the printed "
   "sub-heading each value sits above. cowork-fable named Mar-against-May as its one "
   "residual doubt and argued the third letter's convex shoulder against the cup an 'ay' "
   "would need. The AGE row on the same certificate reads 55 years 1 month 10 days "
   "against a death on 24 April 1907, which computes to a birth of 14 March 1852 and "
   "agrees with this row exactly - the document's own arithmetic, not a third reader.",
   ["h1907-dob"]),
 "RT25-378-f-name": ([880, 1670, 950, 85], "James Moore",
   "Both strong readers, controls passed, agreed. THE FATHER OF THE DECEASED IS NAMED "
   "JAMES MOORE - the same man Martha 'Mattie' Moore's own 1922 certificate (image 321) "
   "names as her father, on a record made eighteen years earlier by a different "
   "informant.", ["h1907-f-name"]),
 "RT25-378-f-bp": ([880, 1790, 950, 95], "Ireland",
   "Both strong readers, controls passed. cowork-fable at HIGH confidence, resolving "
   "every stroke and excluding Iceland (position 3 is a shouldered r, not an open-bowl c) "
   "and Cleveland (only six minim-groups after the capital) by letter count before "
   "accepting a familiar word. THIS IS THE THIRD COUNTRY THE RECORD NOW HAS FOR JAMES W. "
   "MOORE - Ireland here, ENGLAND on Mattie's 1922 certificate, Prince Edward Island in "
   "the family prose - and it is C051's third position. Nothing is adopted.",
   ["h1907-f-bp"]),
 "RT25-378-m-maid": ([875, 1920, 1100, 100], "Harriett Barrass[i]al[y]",
   "Both strong readers, controls passed. 'Harriett' agreed and firm. THE SURNAME DOES "
   "NOT RESOLVE and is carried exactly as the readers left it: cowork-fable graded its "
   "own reading LOW, bracketed the letters that would not settle, and said in terms that "
   "it resolves to no surname it recognises and that it declined to bend the strokes "
   "toward a familiar one. That refusal is the point - the record's own candidate is "
   "BARNABY, and this hand does not give it. Ancestry's index of this certificate reads "
   "Barrasialy. What the two documents share is the given name and the initial B.",
   ["h1907-m-maid"]),
 "RT25-378-m-bp": ([880, 2030, 950, 110], "New York",
   "Both strong readers, controls passed. cowork-fable at HIGH confidence, arguing the "
   "capital Y against a C by its tall ascender and below-line loop. THE THIRD "
   "INDEPENDENT STATEMENT that ahn 43 was born in New York: the 1889 Fairview burial "
   "register (image 355) and Mattie's own 1922 certificate (image 321) are the others.",
   ["h1907-m-bp"]),
}


def sha16(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]


def add_media():
    name = M378.split("/", 1)[1]
    src = os.path.join(WS, SRCFILE)
    dst = os.path.join(WS, "snap", "main", "media", name)
    shutil.copyfile(src, dst)
    assert sha16(src) == sha16(dst)
    im = Image.open(dst)
    t = im.copy()
    t.thumbnail((400, 400))
    t.save(os.path.join(WS, "snap", "main", "mediacat", name.split("_")[0] + "_t.jpg"),
           quality=82)
    return sha16(dst), im.size
