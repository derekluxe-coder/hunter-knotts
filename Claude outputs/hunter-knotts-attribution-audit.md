# Hunter–Knotts Family Record — Document Attribution Audit (CORRECTED)

> **START HERE — new or compacted session.** The durable state of this work is in files, not in any chat memory. Before touching attributions:
> 1. The website renders each person's documents from `person.source_ids`, **NOT** `source.attached_to`. Audit `source_ids` only. The two fields disagree on 132/265 docs; `attached_to` is vestigial and unread by the pipeline.
> 2. **DO NOT re-flag these — they are FALSE POSITIVES, already investigated and withdrawn:** `media/265`, `media/272` (May Philomena records "on" Evaline Brunton) and `media/293` (German index "on" Louisa Bently). They live only in the ignored `attached_to` field and do **not** render on those cards. Re-"finding" them re-breaks the record.
> 3. **Stage 1 is DONE, LIVE, COMMITTED (`40b1b87`).** The 8 misfilings in the table below are already fixed on both sites and pushed to GitHub. Do not redo them.
> 4. **Guard is DONE and LIVE (commit `7de6ab7`, 7 Sep):** Check S refuses to publish any document sitting on a person it is not attributed to. Still open (polish, not misattribution): research-context *labeling* on the site (Stage 3), `media/141` surname swap, note-pseudo-people count, dropping `attached_to`. See "Fix plan / status" at the bottom.

**Date:** 7 Sep 2026 · **Scope:** the live record (`dmhtree.netlify.app`, commit `1aafa02`)
**Verdict:** Derek was right — documents are attributed to the wrong people. This version is corrected to the field the website actually renders.

---

## Correction to the first version
The first pass keyed on the source field `attached_to`. **The website renders each person's documents from `source_ids`, a different field, and the two are out of sync.** Re-checked against `source_ids`:
- The "cross-branch" cases I flagged first — **May Philomena's records on Evaline Brunton (`media/265`,`272`), the German index on Louisa Bently (`media/293`)** — are **not real**. They existed only in the ignored `attached_to` field and do not appear on those people's cards. Withdrawn.
- The genuinely-rendered errors are the cleaner set below. Every one was read by eye and confirmed present in the person's rendered `source_ids`.

The `attached_to`/`source_ids` disagreement is itself a structural bug (two representations of one link), and the new gate addresses it.

## Confirmed mis-attributions (rendered on the wrong person's card)
| Document | Wrongly filed on | What it actually is | Correct home |
|---|---|---|---|
| `media/118` 1935 "Pioneer Adam Bouse" article | Alexis Asberry Bouse (ahn 18) | Biography of **Adam Bouse** (d.1877); names son **William Asbury Bouse**. Name echo Asbury→Asberry. | Adam Bouse (72) + Annis Dolley (73) |
| `media/009` 1800 marriage bond | Paulina Reynolds (ahn 33) | Marriage of **Thomas Reynolds & Catherine Willis** (her grandparents) | Thomas Reynolds (132) + Catherine Willis (133) |
| `media/012` burial-ground photo | Paulina Reynolds (ahn 33) | Photo of **Thomas Reynolds's grave** (no names) | Thomas Reynolds (132) |
| `media/068` 1796 marriage bond | Mary "Polly" Murphy (ahn 35) | Marriage of **John Murphy & Polly Yarbrough** (grandparents). Name echo Polly→Polly. | John Murphey Sr (140) + Polly Yarbrough (141) |
| `media/036` Stephens gravestone | Harry Stephens (ahn 22) | Gravestone of **Hugh A. & Artamesia Stephens** — a different couple | detach |
| `media/016` Walker–Kilgore marriage index (1786–1810) | William W. Walker (ahn 34) | Index two generations too early; he is not named | detach |
| `media/197` 1776 baptism | Dorothea Brünner (ahn 165) | Baptism of **Dorothea Brückner** — different surname ("NOT our Dorothea") | detach |
| `media/145` PA cemetery "Helm" index | Lucinda Ellen Helm (ahn 63) | Modern PA cemetery index of unrelated Helms b.1928–65 | detach |

## Research-context documents on a direct ancestor
These render on the ancestor's card but name **other same-surname people** (candidates/context/negatives), so the ancestor looks documented when they are not. Decision: reclassify into a labeled "research / candidate" bucket so they stop reading as evidence.
- **Thomas Hunter (ahn 64):** `113,130,131,147,148,149,150,152,153,155,156,346,347,348,349,350` (Jessamine/Madison Hunter candidates & will-index).
- **Jacob Brünner (ahn 166):** `190,194,196,198,199,200,201,202,206,208,210` (every one names a *different* Brünner).
- **Valentin Werb (ahn 164):** `187,203,205,207,209`.
- **Margaretha/Michael Werb (41/82):** `181,182,183,184,185,188,211,212,213`.

## Data-entry error
- `media/141` — **Charles Kilgore (ahn 56)** and **Mary J. Leer (ahn 57)** carry **swapped surnames**. The 1889 record is **Charles M. Leer** married **Mary J. Kilgore**. Fix requires confirming which person carries the direct Kilgore line before renaming — not a blind swap.

## Identity concerns (research, may change/remove chart people)
- **Jacob Brünner (ahn 166):** no reviewed document names a "Jacob" Brünner (documented men are Peter, Caspar, Johannes, Nicolaus, Andreas, Lorenz). Given name may be unsourced.
- **Valentin Werb (ahn 164):** the house-86 couple in the records is **Georg Werb + Margaretha Bäumlein**; the 1826 marriage names the bride's father as **Georg**, not Valentin. Node may be mis-built.
- **Thomas Hunter (ahn 64):** parents (128/129) unproven — every attached Hunter document is a candidate. (Already a known open question.)

## Root causes (why gates missed all of this)
1. **Two-to-three incompatible ID systems** (`I…` hashed, `P0xxx`, 33 null ids in `persons.json`), reconciled only at build.
2. **Two out-of-sync link fields** (`attached_to` vs `source_ids`), and **no gate reads either** to check a document names the person it's filed on.
3. The person count is inflated by research-note pseudo-entries.

## Whole-project integrity sweep (7 Sep 2026)
Ran across the entire record (144/161 persons, 305 events, 265 sources, 61 conflicts, 42 negatives, 127 readings).

**Sound (verified):**
- Ahnentafel structure: **0 inconsistencies** (every father at 2n, mother at 2n+1).
- **No** duplicate persons, duplicate ahn positions, or broken parent links.
- Event integrity clean: 0 events cite an unknown source; 0 events on a missing person.

**Issues found:**
- **ID namespace:** `persons.json` = 100 hashed `I…` ids + **33 records with no id** + 11 `P0xxx`; the build normalizes all to `P0xxx`. Fragile; needs one namespace.
- **Two link fields disagree:** `attached_to` ≠ `source_ids` membership on **132 of 265 documents.** `source_ids` is what renders; `attached_to` is unused. Drop `attached_to`.
- **7 research notes counted as people** (e.g., "The lost fifteen months of the Sterbebuch"), inflating the 161.
- **44 orphan sources** — captured & registered media attached to no one (e.g., `media/222 NOT_our_Caspar`, the NARA Bybee pages, the 1950 census duplicate).
- **2 `source_ids` entries** point to a source not in `sources.json`.
- **32 of 122 chart persons** have zero documents (frontier, not corruption).

**Guards to add (so the nightly run self-corrects):**
1. A document may sit in a person's `source_ids` only if an event on that person cites it or the source's new `names` list includes them — else the publish fails.
2. A "person" must have a real personal name, not a sentence/note — else fail (and it's excluded from the count/GEDCOM).
3. One link field only (`source_ids`); regenerate/drop `attached_to`.
4. Orphan captured media is reported every publish so it can't silently rot.
5. One id namespace across `persons.json`, `sources`, and `idmap`.

## Fix plan / status
1. **Stage 1 — mechanical: ✅ DONE, LIVE, COMMITTED (`40b1b87`, 7 Sep).** The 8 confirmed mis-attributions were removed from the wrong cards and moved to the people they actually name; published and live-verified on both sites; git and live now match.
2. **Stage 2 — the permanent gate: ✅ DONE, LIVE, COMMITTED (`7de6ab7`, 7 Sep).** Check S (`rules/checks/check_attribution.py`) is live in publish.py and fixture-proven in rules_gate.py; both sites redeployed and live-verified. `sources.people` (`{id, basis}`, basis event/named/context) now records who each of the 265 documents is about; a publish refuses if a rendered document is not in its source's `people`, or if a `named` placement's person is not in the document. Two broken source links fixed in passing (Franz Engelbrecht `media/212` filename; a dangling James Brunton 1900-census ref removed). Design detail below:
   Computed on the live built record (`persons_joined.json`): **389** document→person placements render; only **197** are backed by an event (a verified reading); **192** placements (**121** distinct docs, **83** people) render with **no** event backing. The 8 misfilings slipped through precisely because the pipeline stores **no record of who each document is about** — nothing can tell a right placement from a wrong one.
   **Design:** give every source a curated allowlist `people` = the ahns it may render on, each with a basis (SELF / SPOUSE / PARENT / CHILD / HOUSEHOLD / CEMETERY / NEGATIVE / CONTEXT-RESEARCH). New fixture-proven check **S (attribution)** in `rules/checks/`: for every source S and person ahn A, `S.id ∈ person.source_ids` ⟺ `A ∈ S.people`. Any mismatch fails the publish. `attached_to` is regenerated FROM `people` (one source of truth) and the drifted legacy field retired.
   **Before the gate goes hard,** adjudicate all 192 unbacked placements (worklist saved on the laptop at `scratch/attr_worklist.json`; event-backed 197 auto-accept as basis EVENT), then fixture-prove the check fails on an injected misfiling and passes clean on the real record, dry-publish READY, deploy.
   **Adjudication COMPLETE (7 Sep):** all 106 documents / 192 unbacked placements read in full. Every current placement verified legitimate (own record / parent-or-child named in a vital record / spouse / household census / family gravestone / negative evidence / labeled research candidate). **Zero new misfilings beyond the 8 already fixed.** The two flags both resolved from the record itself: `media/016` is negative evidence on Anna Duncan (the claimed Walker×Duncan marriage is a documented Tipton negative); `media/179` is Hazel's children's 1950 household (daughter Peggy "Mrs. Lester Bitner" + son Robert Wayne, per Hazel's own note). Side-findings for Stage 4: `media/218` documents Valentin Werb's 1801 marriage (ahn 164 likely real), `media/191` names "Jacob Brünner" — both temper the identity worries.
   **Build:** `source.people` = list of `{id, basis}` keyed by stable person id (P0xxx; handles pedigree-collapse multi-ahn and non-chart people). basis ∈ event / named / context. Check S enforces: rendered placement ⟺ `people` membership; a `named` placement re-verifies the name is in the doc; a placement absent from `people` fails. `attached_to` retired.
3. **Stage 3 — research-context:** move the Category-C docs into a labeled research bucket.
4. **Stage 4 — identities:** investigate Jacob Brünner, Valentin Werb, Thomas Hunter as evidence questions (no guessing; withdraw only what the records don't support).
5. **`media/141` (Kilgore/Leer): ✅ RESOLVED (`3cf8099`, 7 Sep).** Derek confirmed the direct line is **Kilgore** (grandmother Carolyn Sue Kilgore → Fred → Elmer → Charles Kilgore, ahn 7/14/28/56). Conflict **L010** resolved with evidence; the chart stands; the 1889 Tipton index transposed the surnames. One date wrinkle left for the verification pass: Elmer b.1882 predates the 1889 marriage.

---

## Forward protocol — how runs should work now (7 Sep 2026)
Priority is **ACCURACY FIRST, then careful growth** — two verified results beat five thin ones.
1. **Prove the base first:** run `python verify_all.py` through the runner (on Windows). It must print **ALL PASS** (attribution on record · structural integrity · live==record on both sites · attribution on live). If any stage FAILS, stop and fix before growing. Run it on Windows — recorded read-paths are Windows paths and a Linux shell mis-scores the negatives check.
2. **Keep the guard green:** when you attach a document to a person, add that person to the source's `people` list in `record/sources.json` — basis `named` if the document names them, `context` if it is a spouse/household/cemetery/negative/research placement — or `check_attribution.py` refuses the publish.
3. **Accuracy work (first each night):** `integrity.py` reports ~159 of 228 CONFIRMED facts resting on a single uncorroborated document. Take a batch (priority lines, closest generations first) and corroborate each with a second independent source or a two-reader blind re-read. A fact a second look contradicts becomes a conflict, never a silent change.
4. **Growth (second):** priority lines, quality over quota; a slot is FILLED only from a captured, registered document that NAMES the relationship.
5. **Finish:** publish → deploy → commit (ASCII) → push, then `verify_all.py` must print ALL PASS.

**SETTLED — Kilgore vs Leer:** Derek's line is Kilgore; the chart stands; do not re-question (L010 RESOLVED).
**NIGHTLY:** the scheduled-task laptop binding does not auto-approve here (a scheduled task comes up "cloud only"), so a nightly run is **Derek-started** — laptop on, runner + Chrome open, he sends "run the nightly." The old paused trigger was deleted; a disabled "verify + grow" trigger holds the full accuracy-first prompt for if/when binding is fixed.

**Scaffolding committed:** attribution guard `7de6ab7` · `verify_all.py` `790ec0d` · Kilgore + `attached_to` removal `3cf8099` — all on GitHub, all on the laptop, all live-verified on both sites.
