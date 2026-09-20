# REPLY PROTOCOL — what happens when a DNA match writes back

Written 20 Sep 2026, **before the first letter was sent and before any reply existed**
(verified against the mailbox by the orchestrator: 0 of 8 sent, 0 replies). This is the
instrument, not a catalogue of replies.

Eight letters are approved (`scratch/dna/MESSAGES_TO_SEND.md`, 19 Sep 2026): four to men
carrying the father-line rare Y branch (bearing on conflict **L001** and open slot **128**,
the father of Thomas Hunter ahn 64) and four to carriers of the exact mother-line branch
H13a1a1a (bearing on open slot **511**, the mother of Bathsheba Cartwright ahn 255).

Ledger: `scratch/dna/REPLY_TRACKER.json` · Tool: `tools/dna_reply_log.py`

---

## 0. THE ANSWER TO THE HARD QUESTION: what IS a reply?

A reply is **testimony from a living stranger**: an assertion made in 2026 by a person about
their own family. It is not a record made by a record-keeper at the time of the event, and no
amount of good faith on the correspondent's part changes that.

In this record's grammar it is therefore, exactly and only, an **UNVERIFIED lead** —
`record/CONFIDENCE_POLICY.md:21-23`: *"UNVERIFIED — asserted somewhere, never seen in a
record. Never published as a fact; carried only as a lead."*

Its register is **TESTIMONY (living correspondent)**, and it lives in three places, none of
them the evidence chain:

| Where | What it is there | Tool |
|---|---|---|
| `scratch/dna/REPLY_TRACKER.json` | the correspondence ledger — **outside `record/`, which is the point** | `tools/dna_reply_log.py reply` |
| `record/routes_log.jsonl` | an **RT route**: the document hunt the reply aims, named BEFORE anything is opened | `tools/route.py` |
| `record/conflicts.json` | at most a **typed POSITION** whose `type` says it is testimony, under a conflict carrying a `resolves_if` that names the document which would settle it | hand edit by the orchestrator (Opus, Anthropic routing), never by a reader |

### Can it FILL a slot (E…)? **No. Never. Not under any circumstance.**
`record/CONFIDENCE_POLICY.md:58-61` — *"A link is CONFIRMED when a document names the
relationship for the person themselves … Not when a name merely matches at the right time and
place, however well it fits."* `record/policy.json:184` (`closures.FILLED`) — *"a registered
document names the relationship for that person (event id, E….)"*. A reply is not a registered
document, so there is no E… it could ever support. `record/CONFIDENCE_POLICY.md:87` closes the
back door: *"A grade may be raised only by a new document, never by accumulated confidence"* —
so eight correspondents agreeing is still zero documents.

### Can it CLOSE a slot as an enumerated negative (N…)? **No — and the exact conditions are worth stating, because they are never met by a reply.**
`record/policy.json:185` (`closures.CLOSED`) requires *"a logged negative enumerates every unit
of a record series"*. A negative's verdict is **computed, not written**: `tools/negative.py:2-6`
and its `TEMPLATE` (`tools/negative.py:27-48`) require `coverage.units`, each unit carrying
`read_by` = engine run ids, with `record/policy.json:162-163` demanding at least 1 strong reader
per unit and **2 strong readers to close**, drawn from `record/policy.json:151` (`claude-opus`,
`cowork-opus`, `cowork-fable`). A correspondent is not an engine run; an email is not a coverage
unit; *"our family has no record of that"* enumerates nothing. `record/policy.json:165`
additionally forbids categorical prose (`ruled out`, `does not exist`, `exhausted`, `closed`)
that a report has not earned.

The only legitimate contact between a reply and a negative is one-directional: **a reply may
name the record series that should then be enumerated**, after which the negative rests
entirely on those enumerated units read by two strong readers. The reply itself never appears
in `coverage`, and `reopen_when` (`record/policy.json:180`) must name a record, not a person.

### Can it be one of the ≥ 2 registered documents a graded conclusion cites (GC…)? **No — this is the trap, and it is closed in code.**
`tools/conclude.py:63` sets `MIN_DOCS = 2`, and `tools/conclude.py:153-169` requires every cited
document to be **registered in `record/sources.json` AND present on disk** under `deploy/main/`
or `snap/main/` — `tools/conclude.py:95-123`: *"Registration is not possession."* An email has no
such image. And registering an email *as a source in order to cite it* is the precise
promotion-by-paperwork this record exists to prevent: `record/policy.json:65` requires a source
to carry `route_id` + `captured`, i.e. a captured document, not a message. Even if someone
forced such a row in, `tools/queue_ledger.py:122-135` re-validates the conclusion **at the
moment of closing**, so the hole cannot be opened later either.

**The one-sentence rule for a GC:** *a graded conclusion must remain valid word-for-word if
every sentence mentioning a reply is deleted from its `argument`.* A reply may be named in the
argument only as provenance for how the hunt was aimed — never as support for the proposition,
never in `documents[]`.

### Can it BLOCK a slot (ID…)? No.
`record/policy.json:186` — a blocker is an identity record, and `record/policy.json` `identity`
requires ≥ 3 facts with ≥ 1 non-name fact drawn from `source_ids`, i.e. documents.

### So what CAN it do — and this is not small
1. **AIM a document hunt.** Name a county, a parish, a surname, a date window, a repository.
   That is what moves slot 128 and slot 511, and it is the whole reason the letters were sent.
2. **EXCLUDE an alternative candidate**, when what the correspondent reports makes a proposed
   common ancestor impossible.
3. **BOUND a generation depth**, combined with the shared-cM total and the GEDmatch generation
   estimate already held in `dna/gedmatch/onetomany_20260919.json`.
4. **Stand as a typed position in a conflict**, so a reader can see the testimony and its weight.

`tools/dna_crosscheck.py:27-33` states the same limit for the DNA itself: a match *"can BOUND a
question … and it can CORROBORATE a documented link. It can never CONFIRM one."* A reply is
weaker than the DNA, not stronger.

---

## 1. WHEN A LETTER GOES OUT

```
python tools/dna_reply_log.py sent --tag RIC_R-M167 --at 2026-09-21T09:14:00
```
Idempotent: the same tag + same timestamp twice records nothing new. A second send needs
`--resend`. (Sending itself is Derek's or the orchestrator's mailbox action; this tool never
touches the mailbox.)

---

## 2. WHEN A REPLY ARRIVES — the seven steps, in order

**Step 1 — Read it in the mailbox. Change nothing yet.**
Note the mailbox message id. The unredacted original stays in the mailbox; that is the source of
truth for the raw words.

**Step 2 — Log it verbatim, with its received timestamp.**
```
python tools/dna_reply_log.py reply \
  --tag Cogar_H13a1a1a \
  --at 2026-09-24T08:31:00 \
  --text-file scratch/dna/_reply_cogar_20260924.txt \
  --message-ref <mailbox message id>
```
The tool scrubs any email address, kit number, eKit token or DNA-site URL **in place**, leaves a
visible `[REDACTED:<class>]` marker, counts each redaction in the entry, and stores a
`verbatim_sha256` of what it kept. Nothing is silently dropped. Status becomes `REPLIED`,
disposition `PENDING_TRIAGE`.

**Step 3 — State what it BOUNDS / EXCLUDES / AIMS, in reported speech.**
```
python tools/dna_reply_log.py reply --tag Cogar_H13a1a1a --at 2026-09-24T08:31:00 \
  --text-file scratch/dna/_reply_cogar_20260924.txt \
  --bounds "the correspondent states his earliest documented maternal-line ancestor was born in Greenbrier County, Virginia, before 1800" \
  --aims "Greenbrier County VA marriage bonds and county court orders, 1780-1820, for the surname he names"
```
Re-running with the same tag + timestamp + text is idempotent; only new `--route` ids are added.
Any promotion word (`confirms`, `proves`, `settles`, `establishes`, `is the father of`, a grade
word) and any document/closure id (`E0312`, `N047`, `ID013`, `GC001`, `media/…`) in these fields
is a **hard failure, exit 3**, with the citation printed. There is no `--force`.

**Step 4 — Write the route BEFORE opening anything.**
`tools/route.py:2-19` — the route is named first, and every document registered afterwards
carries that `route_id`, which check P enforces.
```
python tools/route.py --slot 511 --person 255 \
  --question "Who was the mother of Bathsheba Cartwright (ahn 255)?" \
  --record "Greenbrier County, Virginia marriage bonds 1780-1820" \
  --holder "Greenbrier County Clerk via FamilySearch film ..." \
  --hypothesis \
  --confirm-if "a bond or consent names Bathsheba's mother, or names a woman of this surname as her mother" \
  --kill-if "no bond for this surname exists in Greenbrier 1780-1820 (every year enumerated)" \
  --lane A
```
Then record the id against the reply:
```
python tools/dna_reply_log.py reply --tag Cogar_H13a1a1a --at 2026-09-24T08:31:00 \
  --text-file scratch/dna/_reply_cogar_20260924.txt --route RT0042
```

**Step 5 — Optionally add a typed position to the conflict.**
Only for the father-line targets does an open conflict already exist (**L001**, subject ahn 1,
status `LEGACY — UNTRIAGED`). The mother-line wall is carried as **open slot 511**, not as a
conflict. If a position is added to `record/conflicts.json`, it must read:

```json
{ "claim": "<what the correspondent SAID, in reported speech>",
  "support": "testimony of a living DNA correspondent (tag <TAG>), <date>; logged at scratch/dna/REPLY_TRACKER.json <reply_id>. No document seen.",
  "type": "testimony (living correspondent, unverified) - a lead, not a record" }
```
and the conflict must carry a `resolves_if` naming the **document** that would settle it
(`record/CONFIDENCE_POLICY.md:85-86`). The record already types positions this way
(`record/conflicts.json` uses `lead`, `inference`, `record (informant statement)`, …).
**Record work is Opus-under-Anthropic-routing only** (CLAUDE.md, Lanes and models), only after
`python tools\night_owner.py` reports QUIET, and never while routing is Z.ai (never-list 1).

**Step 6 — Hunt the document. That is the only thing that can move a slot.**
Capture it, register it in `record/sources.json` with its `route_id` + `captured`, read it by
the required two reader families under `tools/reader_isolation.py`, register the event, and only
then:
```
python tools/queue_ledger.py close --slot 511 --via E0xxx     # FILLED, by the DOCUMENT
```
The `--via` id is an `E…`/`N…`/`ID…`/`GC…` (`tools/queue_ledger.py:162-180`). **The reply is
never the `--via`.** If the hunt finds nothing, the route is dead and the reply's disposition
becomes `NO_ACTION`; a dead route is not a negative.

**Step 7 — Report the state.**
```
python tools/dna_reply_log.py check
```
One line per target: tag, line, the conflict id or open slot it bears on, status, sent, replied,
reply count — plus the standing footer `slots moved by a reply 0 (structurally impossible)`.

---

## 3. THE MUST-NOT LIST (each one is enforced, not merely discouraged)

| Must NOT | Enforced by | Cite |
|---|---|---|
| Put a name from a reply into `record/persons.json`, an ahn slot, or the frontier column | orchestrator discipline + the closure gate | `record/CONFIDENCE_POLICY.md:34-56`; CLAUDE.md standing order ("Never a member tree, a compiled genealogy, or a plausible name", CLAUDE.md:12) |
| `queue_ledger.py close --via <anything that is not E/N/ID/GC>` | `tools/queue_ledger.py:162-180` refuses | `tools/queue_ledger.py:173-180` |
| Register a reply, screenshot of a reply, or exported email thread in `record/sources.json` | `record/policy.json:65` (`route_id` + `captured` = a captured document) and `tools/conclude.py:95-123` | `tools/conclude.py:117-123` |
| Cite a reply in a graded conclusion's `documents[]` | `tools/conclude.py:153-169`, re-validated at close by `tools/queue_ledger.py:122-135` | `tools/conclude.py:63` |
| Write a negative whose coverage rests on what a correspondent said | `tools/negative.py` computes the verdict from engine runs only | `tools/negative.py:2-6,27-48`; `record/policy.json:163` |
| Raise any existing grade because a reply agrees with it | standing obligation | `record/CONFIDENCE_POLICY.md:87` |
| Mark a reply `FILLED` / `CLOSED` / `CONCLUDED` / `BLOCKED` / `CONFIRMED` / `PROBABLE` | `tools/dna_reply_log.py` hard-fails (exit 3) | `.claude/PIN.md:17-21`; `tools/queue_ledger.py:54` |
| Encode any of this as a *conclusion* inside a check | the checks may encode invariants only | `record/CONFIDENCE_POLICY.md:106` |
| Emit an email, kit number, eKit token or profileUrl — including inside a verbatim reply | `assert_privacy()` in `tools/dna_reply_log.py`; same gate as `tools/dna_crosscheck.py:35-44` | record/ standing privacy rule |
| Name the correspondent by personal name in any report | refer to the match by **tag** and by reproducible **query** | `tools/dna_crosscheck.py:41-44` |
| Send, forward, auto-reply, or scrape on a reply's strength | ToS + never-list 6 | CLAUDE.md never-list 6 |
| Let a reader (blind reading lane) see a reply | replies are testimony and would contaminate a blind read | CLAUDE.md, Lanes and models |
| Treat narration of any of the above as completion | never-list 7 | CLAUDE.md:48 |

---

## 4. THE FAILURE MODE THIS IS BUILT AGAINST

A friendly stranger writes: *"Yes — my 4x-great-grandmother was Mary Cartwright of Madison
County; she was Bathsheba's mother."* That sentence is a plausible name attached to the exact
slot that has been empty for the life of this project. It is the single most dangerous
sentence that can arrive in the mailbox.

Under this protocol it becomes: a logged testimony entry, a bounded statement, an RT route to
Madison County guardianship and marriage records, and **an empty slot 511 until a document
names the relationship for Bathsheba herself**. The tool cannot be argued into anything else,
and it prints the citation for the refusal so the next session does not have to re-derive it.

---

## 5. HOUSEKEEPING

- Re-seeding is safe: `python tools/dna_reply_log.py seed` preserves `date_sent`, statuses and
  every logged reply, and refreshes the measured DNA fields from the held pull.
- `python tools/dna_reply_log.py selftest` triggers all 27 checks — every refusal path, the
  idempotency of both `sent` and `reply`, and the privacy gate — against a temp file. Real files
  are never touched by the selftest.
- The tracker is written atomically (`tools/atomic_json.py`), so a killed session never leaves
  a half-written ledger.
