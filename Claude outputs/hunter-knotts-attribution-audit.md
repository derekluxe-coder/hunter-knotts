# Hunter–Knotts Family Record — Document Attribution Audit (CORRECTED)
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
2. **Stage 2 — the permanent gate:** add `names` (who each document actually names) to sources; a publish check fails if any document sits in a person's `source_ids` without that person in `names` or a same-doc event — so a stray attachment can no longer ship. Reconcile `attached_to` to match.
3. **Stage 3 — research-context:** move the Category-C docs into a labeled research bucket.
4. **Stage 4 — identities:** investigate Jacob Brünner, Valentin Werb, Thomas Hunter as evidence questions (no guessing; withdraw only what the records don't support).
5. Fix `media/141` after confirming the Kilgore line direction.
