# CLAUDE HANDOFF — staged crops for a vision reader
Staged 2 Sep 2026 by ZCode. Purpose: get honest letter-level readings of
machine-located crops from a vision-capable reader (Claude), under the same
control discipline as everything else in this record.

## The five images (attach in this order)

| File | What it is |
|---|---|
| 00_control_03161_03_0009_row_2x.jpg | CONTROL — a row of the p.128 name index (03161_03_0009) whose content is already documented. Reader must pass this before its target reading counts. |
| 01_E0209_03159_04_0011_1703word_2x.jpg | TARGET — the disputed surname in the 1703 marriage entry (E0209), word + immediate neighbors, 2x. |
| 02_E0209_03159_04_0011_line_context_2x.jpg | TARGET — the same 1703 line with more context left/right, 2x. |
| 03_heinlein_03161_03_0015.jpg | TARGET — H-block index rows, page 15 (Heinlein candidate rows). |
| 04_heinlein_03161_03_0018.jpg | TARGET — H-block index rows, page 18 (Heinlein candidate rows). |

## Derek's 3 steps

1. Open a chat with Claude (the same Claude you used before is fine) and
   attach images 00, 01, 02 together.
2. Paste the "PROMPT, batch 1" block below. When it answers, attach 03 and
   04 and paste "PROMPT, batch 2".
3. Copy Claude's complete answers back into the ZCode conversation. ZCode
   grades the control and records what counts (target readings only count
   if the control passed in the same chat).

## PROMPT, batch 1 (paste with images 00/01/02)

> You are reading crops from 18th-century German parish registers written in
> Kurrent script (one entry is in Latin). Read LETTER BY LETTER. Rules:
> (1) If a letter or stroke is unclear, write [?] — never complete a word
> from context or from what a German name "should" be.
> (2) For every word, describe the letter shapes: capital forms, ascenders,
> descenders, umlaut dots, how many letters you actually see.
> (3) Image 1 is a calibration row from a name index. Transcribe every word
> you can see in it, top to bottom, including any given names.
> (4) Images 2 and 3 are the same line of a 1703 entry at two zooms. For the
> main surname in that line: state the exact letters, whether the first
> capital could be more than one letter, whether there are umlaut dots and
> over which letter, and how the word ends. If images 2 and 3 disagree with
> each other in your reading, say so.

## PROMPT, batch 2 (paste with images 03/04)

> More Kurrent index crops, now showing rows of surnames beginning with H.
> Row by row, give the letters you can actually see ([?] where unclear —
> never guess a name). Then answer strictly from letter shapes, not
> likelihood: is there any row whose visible letters are compatible with
> the surname Heinlein (capital H, then e-i-n-l-e-i-n shapes)? For each
> candidate row, say which letters match, which are [?], and which
> contradict it.

## ANSWER KEY — DO NOT PASTE THIS SECTION INTO CLAUDE

- 00 control, documented content (machine-located line read, Transkribus
  Titan II): "Bruckner Eheleb Bäuerlein Agnes Bärchen Mich…" — word box for
  the given name at x1913-2140, y1396-1508 on the full page. PASS BAR:
  the reader must independently produce a woman's given name recognizably
  close to "Agnes" AND a B-initial surname with an umlaut, without being
  told they are there. Partial credit (one of the two) = marginal; record
  target readings as weak.
- 01/02, panel so far on the 1703 surname (E0209): Claude (Aug sessions)
  5x "Bäumlein"; Titan full-page "Grünlein"; Titan 2x crop "Brunlein";
  German_Kurrent_17th-18th "Bcönleim" (that model failed its own control —
  finding aid only). Today's Claude reading joins the panel; it does not
  settle the question alone.
- 03/04: machine sweep found no confirmable Heinlein; these are the live
  candidate rows for a letter-level second look.

## Coordinates (for the record; refetchable by anyone, no login)

Public crop pattern:
https://files.transkribus.eu/iiif/2/<ID>/<x>,<y>,<w>,<h>/<width>,/0/default.jpg
(max width 3000; over that returns an error body)

- 00: ID MPFPWOWBSGCZGWDJKJWSYNFR, region 1650,1330,1500,290 @3000w —
  from 03161_03_0009 (Kirchberg p.128 marriage index).
- 01: ID JXKQUDSXOQEVCLJFWWVORHPL, region 500,760,1000,120 @2000w —
  from 03159_04_0011 (1703 marriage entry). Titan word box 1060,778-1259,839.
- 02: same ID, region 300,730,1800,180 @3000w.
- 03/04: pre-staged H-block crops from 03161_03_0015 / _0018.
