# CAPTURE VERIFICATION PROTOCOL — binding rules for the DNA harvest
**Written 18 Sep 2026, before any capture runs. These are in-flight checks that
happen DURING the work, not after. Derek can open any of these files at any
moment and see exactly where things stand — he should never have to ask.**

## The live scoreboard (replaces "trust me")
1. **The manifest is written IN REAL TIME, item by item.** Within one minute of
   any download, screenshot, or refusal, its row exists in
   dna/gedmatch/MANIFEST.md: item, file, row/entry count, checksum, timestamp,
   status (CAPTURED / VIEW-ONLY / N-A+reason / FAILED+reason+retries).
   The manifest is never reconstructed from memory at the end.
2. **Heartbeat log.** Every item appends a timestamped line to
   scratch/dna/capture_log_<date>.md. A delivery tracker, not a diary.
3. **Menu reconciliation is live.** The moment the logged-in tool menu is
   screenshotted, EVERY tool on it gets a manifest row — even if that row just
   says "pending." Nothing can silently fall off between menu and manifest.

## Per-item checks (before moving on, every time)
4. **Open-verify each artifact immediately:** file exists, opens, parses
   (CSV headers sane / JSON loads / ZIP enumerates / PNG non-trivial size),
   row count within expectation. A file that fails this is retried once, then
   written down as FAILED — never skipped silently.
5. **Count against the site's own numbers at every boundary:** match-list CSV
   rows vs the count the site displays; feed total vs rows captured; segment
   file rows vs match count sanity; cluster ZIP contents listed. The site's
   own totals are the referee, not my expectation.
6. **The "lazy version" attack, per phase.** Before any phase is called done:
   "what would a sloppy version of this phase have missed?" — run that check
   now (e.g., did we run BOTH one-to-many versions? was the probe log saved?
   did the GEDCOM land before the tree tools ran?).

## Whole-run integrity
7. **Tamper-seal re-checked at the halfway point**, not only at the end:
   record/ md5s re-run mid-capture; any drift = stop and investigate.
8. **Two-wave commits** — banked work is auditable mid-run; the background
   ICW tail lands as a second commit with its own counts.
9. **No guessed settings anywhere.** Any request whose parameters were not
   either September-proven or recorded live is REFUSED (the ICW script's gate
   is the template for this rule).
10. **Politeness is not a speed dial.** Pacing stays at the project's
    rule-backed spacing; compression comes only from overlap, bigger proven
    pages, and prep — never from hammering.

## Sequencing (final)
Public ten FIRST (need nothing, bank a commit) → logins (parallel cookie
restores) → GEDCOM upload → GEDmatch long jobs launched longest-first →
full FTDNA block (probe first, then pull/buttons/join/screenshots) → collect
GEDmatch results + fast tools + pairwise → start background ICW → paperwork
during the tail → final commit. Estimated critical path 55-80 min; the tail
finishes itself.

## The errors this protocol exists because of (18 Sep 2026, this session)
E1. Presented scan-level knowledge as settled fact (GEDmatch shared-matches
    flip-flop). -> Rules: sourced or labeled ASSUMED; live menu is referee.
E2. Demoted a dataset to "skip it" to sound simpler, instead of stating the
    trade-off. -> Rule: scope changes get written down, never narrated away.
E3. Gave a padded-sum time estimate while holding the fast machinery already
    read. -> Rule: estimates are critical paths with unknowns isolated.
E4. Jargon after plain-English requests. -> Rule: say it the kitchen way first.
E5. Started executing without narrating. -> Rule: narrate before acting.
E6. Treated one research pass as thorough. -> Rule: keep going until searches
    echo; write the checklist to a file.
E7. Planned to ASSUME the ICW filter values until writing the code forced the
    question. -> Rule 9 above: recorded-or-refused, everywhere.
