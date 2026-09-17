# RT0033 — staged blind read, NOT DISPATCHED (17 Sep 2026)

Everything here is ready for ONE session to finish. No vote has been spent and
no control card has been stamped.

## The document
`media/382_1917_death_certificate_Randolph_Co_Nettle_Creek_Twp_reg104.jpg`
registered under route **RT0033** (written 01:44:04, captured 01:45:10 — check P
order verified). Native 3991×3271, 56/56 tiles, Ancestry collection 60716,
image `44494_350761-01501`. Local working copy: `scratch/rt33_cap_a.jpg`.

## Why it matters
Indiana death certificates since 1899 carry printed FATHER and MOTHER fields, so
one certificate names both parents **for the person themselves** — which is what
slots **98 / 99** need. It also bears on **C067**: image 381 (1880 Union Twp,
Rush Co.) gives the wife as 28 in June 1880 (b. ~1851–52) while image 351 (1900
Monroe Twp, Madison Co.) was read as April 1842; this certificate's birth-date
field speaks straight to that disagreement.

## Why nothing was registered from it
Every ENTRY is cursive; only the form labels are printed. Check Q needs
cowork-opus **and** cowork-fable, and fable returned HTTP 429 "You're out of
usage credits" at 01:36 on the reader's exact flag set (routing verified
anthropic-direct on env and file first). So the handwriting is unread, `people`
is empty, and no event, identity block or link exists. **The refusal is the
chain working.**

## Target band (measured, not guessed)
Parentage block: **x 470–1660, y 2080–2610** in the full-res file. It holds the
father's-name line, the mother's-name line, and a "birthplace" line under each.
The decedent's own birthplace line sits just above at y≈1950–2080 and is a
DIFFERENT field — decide deliberately whether to include it.

## Controls: TWO CANDIDATES CUT, BOTH REJECTED, NEITHER STAMPED
Do not re-cut these. Both come from the informant block (x≈745–1615,
y≈2640–2825), which satisfies criteria 3 and 5 structurally — it is far outside
the target band and neither word answers a parentage question.

| cut | box | why rejected |
|---|---|---|
| `cand_maynard` | (950, 2640, 1615, 2750) | carries a fragment of the preceding word at the left, the printed column rule at the right, and the line below at the bottom — multi-token and intruding ink |
| `cand_modoc` | (745, 2730, 1150, 2825) | worse on every edge (bottom 37%, right 41%) |
| `v2_maynard` | (1035, 2641, 1520, 2742) | word itself touches both side edges — a tight rectangle here CLIPS rather than isolates |
| `v2_modoc` | (775, 2745, 1105, 2818) | **the instructive one.** Edge-ink measured CLEANEST of all four (right 0.2%, top 3.8%) and the picture shows a mutilated fragment: ascenders and baseline sliced off. The 6px sample bands landed in gaps between strokes. Fourth time a fresh image metric has disagreed with the picture and the picture won (22.15(j), 22.20(5)). |

**What the next session should do instead.** This hand is tightly spaced and the
informant lines nearly touch, so a RECTANGLE cannot isolate a word here without
either clipping it or importing a neighbour — the same geometry that defeated
the neighbour clamp on the German frames (22.12(2)). Cut from INK, with
`scratch/prep_de/seg_controls_13sep.py`'s polygon/column-profile approach, and
eye every card at 4× before stamping. Candidate words that remain legitimate by
criteria 3 and 5: **Maynard**, **Modoc**, **Keith** (physician signature — but a
signature is stylised, prefer the first two).

Assign every expect from the ink with the transcript closed (22.15(a)) and write
the COUNTED justification — minims, ascenders, closed bowls — into the manifest
at cut time (22.15(j)).

## Contamination note
This orchestrator has SEEN the parentage block at magnification. It may build
the blind folder and hold the control answers — that is the normal flow — but it
must not write a question that pre-states anything, and if this read ever needs
re-framing, route that to a fresh session.

## 17 Sep, ATTENDED RUN — THE INK ROUTE WAS WORKED AND IT DOES NOT CLOSE

fable's credits ARE restored (measured: `claude-fable-5-1` answered a real
dispatch at 08:29). The blocker is no longer credits. It is that **this
certificate cannot supply a control-grade single-word card**, and that is now
measured rather than argued. Scripts: `scratch/_rt33_ink.py`,
`scratch/_rt33_cc.py`, `scratch/_rt33_search.py`, `scratch/_rt33_tighten.py`.

**What was measured.**
- Projection profiles cannot separate the informant block's two lines: at a
  pen threshold of 110 the whole block is ONE ink line 210px tall, because the
  descenders of line 1 run through line 2. Any rectangle carries both.
- Connected components do not help either: the block breaks into 81 components,
  the largest 137x137 — no component is a whole word, so component-masking
  would isolate letter fragments, not tokens.
- A clearance search over the registrar's whole column (13 word-shaped
  candidates; clearance counts PRINTED form ink as an intruder, not just other
  handwriting) returned **exactly one candidate with non-zero minimum
  clearance**, and that one was a fragment of a longer word.
- `Maynard` (1060,2635,1554,2745) and `Modoc` (740,2728,1135,2822) measured
  **zero clearance on every side**. The staging note above predicted this; it is
  now confirmed by number. Do not re-cut them.

**The two best candidates, and why neither was stamped.**

| cut | box | verdict |
|---|---|---|
| `widowed` | (1196,1052,1570,1142) | The WORD is perfect — complete, isolated, unambiguous, and countable (3-minim w, dotted i, two looped d-ascenders, closed o). It is REJECTED anyway: the minimal rectangle that holds the whole word also holds the top sliver of the form's printed `OR DIVORCED` line at the bottom-left (printed ink runs x1196-1241, y1127-1150, while the word's baseline slopes from y1122 at the left to y1136 at the right, so no horizontal cut separates them). Cropping to y1126 clips the word (bottom edge ink 0.228); cropping to x1240 clips the initial w. Same class as the 22.14(4) `Hamprecht` rejection. |
| `occupation` | (1274,1722,1601,1830) | GEOMETRICALLY THE BEST CARD ON THE PAGE — complete, isolated, no handwriting intrusion; its only neighbours within reach are FAINT PRINTED caption ghosts. REJECTED on the expect, not the geometry: at 10x the first two letters are confidently a capital N and a closed-bowl o, but the remaining strokes will not resolve into a countable letter sequence. "None" is the reading context invites, and inviting it is exactly what 22.15(a) forbids. An expect assigned from context rather than ink is the 22.10(6) wrong-word card, which voids good runs. **Derek's eye could settle this one word and unblock the whole read.** |

**The same-hand-different-frame fallback (22.20(4)) was tried and it fails
here, for a structural reason worth remembering.** Sheet 214
(`44494_350761-01502`, captured 3975x3287, 56/56 tiles,
`scratch/rt33_ctrl_01502.jpg`) is a different township and a visibly different,
much lighter hand. The reason: **this film is ordered ALPHABETICALLY BY
SURNAME** (213 = Knotts, 214 = Knox), not by township or registrar — so a
neighbouring image is a different county's registrar essentially always. The
German pattern (one scribe per register volume) does not transfer to a
statewide certificate film. Do not spend another capture on a neighbour.

**What would unblock it, in order of cost:** (a) Derek eyes the occupation word
at `scratch/_rt33_ink/_occ_x10.png` and names it — one word, and the read runs;
(b) a targeted Ancestry search inside collection 60716 for another 1917
Randolph Co. / Nettle Creek Twp certificate, which would share this registrar's
hand, then a clean word cut from it.

**Also recorded: the orchestrator's uncertified read of the band** (NOT
evidence, NOT quotable, must not move the chart) is a father and a mother
sharing one surname with "dont know" for both birthplaces — consistent with the
Ancestry index's David / Eliza. The decedent's own birth-year field also speaks
to C067 and reads 1851, which would favour image 381's "28 in June 1880" over
image 351's "April 1842". Both stay LEADS until two families read them.

## The one-line finish, once fable has credits
1. cut + eye two controls from ink (above)
2. `reading_engine.py ask --reader cowork-opus` and `--reader cowork-fable` on
   the target band with those controls
3. dispatch both through `tools/reader_isolation.py` (proven end-to-end 16 Sep)
4. `answer --run` each, then the identity block, then the event, then
   `queue_ledger.py close --slot 98` / `--slot 99`
