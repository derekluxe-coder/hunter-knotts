# Confidence policy — Hunter–Knotts Family Record

Adopted 30 August 2026, on Derek's approval, after he caught an inconsistency:
PROBABLE facts were being published on the chart for some people (Thomas Hunter's
birth year, Levi and Martha's marriage year) while a PROBABLE parent link was
being held off it — without that stricter standard ever being written down or
stated. A standard applied silently cannot be audited. This is that standard,
written down.

---

## The three grades

**CONFIRMED** — a document states the fact about this person, and the person's
identity in that document is not in dispute.

**PROBABLE** — the fact rests on inference: an age computed from a census, a
duration statement, two records reconciled, a name matched within one parish.
The reasoning must be written into the `basis` field, in full, every time.

**UNVERIFIED** — asserted somewhere, never seen in a record. Never published as
a fact; carried only as a lead.

---

## What publishes to the chart

**PROBABLE ATTRIBUTES publish, with the grade shown on the card.**
An attribute hangs on a person already firmly on the chart — a birth year, a
marriage year, an occupation, a place. If it turns out wrong, one field is
wrong, and the error cannot travel. Thomas Hunter's "about 1800" cannot mislead
a future search; it can only be refined.

**PROBABLE LINKS do NOT extend the chart.**

> **AMENDED 17 Sep 2026, on Derek's explicit word.** This rule stands as written for an
> UNGROUNDED probable link, and that is still the common case: inference alone, a member
> tree, or a plausible name extends nothing, ever. ONE EXCEPTION was added, because this
> rule as an absolute is what stopped the chart: a PROBABLE link MAY extend the chart when
> it is backed by a registered **GRADED CONCLUSION** (`tools/conclude.py`, id `GC...`) - a
> written argument citing at least two registered documents, naming at least one excluded
> alternative WITH its reason, and stating what would overturn it. It is graded PROBABLE,
> never CONFIRMED, renders in ochre against confirmed's green with its own legend entry,
> and is withdrawable in one command. `tools/queue_ledger.py` re-validates the conclusion at
> the moment of closing, so it cannot be weakened after the slot has shut.
> WHY: measured on 17 Sep, the chart had gained no person since 10 Sep and no event since
> 11 Sep, with zero slot closures in the project's life. For American records before 1850
> the single-document bar is reachable perhaps one time in five; the other four times the
> correct genealogical answer is a reasoned conclusion across several documents, which this
> rule forbade outright. The fix makes a RIGHT answer reachable; it does not lower care.
> See `record/policy.json` -> `closures`. Full reasoning: `NEXT_SESSION.md` section 1.

A link creates a new person and a new branch. If it turns out wrong, every
ancestor found beyond it inherits the error, and the mistake compounds with each
generation added. These are flagged on the card and named in `conflicts.json`,
visible to anyone reading, but the ahn slot stays empty until CONFIRMED.

**A link is CONFIRMED when a document names the relationship for the person
themselves** — a marriage entry naming the bride's father, a death certificate
naming the deceased's parents, a baptism naming both parents. Not when a name
merely matches at the right time and place, however well it fits.

---

## Worked examples from this record

| Fact | Grade | On the chart? | Why |
|---|---|---|---|
| Thomas Hunter b. ~1800 | PROBABLE | Yes | Attribute, from a census age |
| Levi × Martha m. ~1881 | PROBABLE | Yes | Attribute, from two duration statements |
| Clara's stone reads 1886–1900 | PROBABLE | Yes | Attribute; given name illegible |
| Anna Dorothea = the 1777 infant | PROBABLE | Flagged, not extended | Link, resting on a unique name match |
| Caspar Brünner is her father | **CONFIRMED** | **Yes, ahn 330** | Her OWN 1801 marriage entry names him |
| Her mother's name | DISPUTED | ahn 331 left empty | Agnes Heinlein (1777) vs Anna B[eu]llein (1801) |

The Caspar row is the point of the whole policy. The 1777 baptism would only
ever have made him PROBABLE. Her own marriage record makes him CONFIRMED — and
that is a difference in kind, not in degree.

---

## Standing obligations

- Every PROBABLE fact carries its reasoning in `basis`. No exceptions.
- Every conflict gets an id, a status, and a `resolves_if` naming the record
  that would settle it.
- A grade may be raised only by a new document, never by accumulated confidence.
- Any departure from this policy is stated in the session report, in the turn it
  happens.

---

## The limits of checking itself

Adopted 30 Aug 2026, after Derek asked the question that exposed it: *if a check
encodes a wrong assumption, doesn't it then enforce the mistake forever?*

Yes. And it had already happened. Within an hour of `integrity.py` being
written, two of its findings were "fixed" by **editing the quotes from memory**
rather than re-opening the images — while the `read_by` field still claimed a
direct image read. The check went green. The record looked *more* verified than
before. That is the failure mode exactly.

Three rules follow.

**1. A check may encode an INVARIANT. It may never encode a CONCLUSION.**
Invariants are things that must be true of any correct record regardless of who
these people were: nothing in the database may be missing from an output, a
death may not precede a birth, a quote must name the person it makes a claim
about, an open conflict must have a route out. Those are safe to enforce.
A conclusion — *Caspar Brünner is Anna Dorothea's father* — must never become a
check. Encode a conclusion and the machine will defend it against the evidence.

**2. Never satisfy a check by editing the data. Satisfy it by verifying the
fact, or by withdrawing the claim.** If a quote must change, the image is
re-opened and `read_by` records that re-reading. Check **G** now enforces this:
any event whose note says the quote was widened, edited or corrected must carry
a re-verification in `read_by`, or the publish aborts. This check was tested by
restoring the false provenance and confirming it fires.

**3. A green run means "conforms to the checks that exist," never "correct."**
Every check in `integrity.py` names the specific mistake it was built from, so a
later session can judge whether the premise still holds — and delete it if it
does not. Checks are evidence of past errors, not proof of present truth. Report
them that way: *"no contradictions, no impossible dates"* — not *"verified."*

The residue is real and it does not go to zero. What must never happen is the
residue being hidden by a passing test.
