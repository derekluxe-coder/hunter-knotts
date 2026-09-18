"""Three gaps in the operating file, found by Derek asking whether the hand-off
paste covered all outstanding work. It did not.

(a) THE BEST NEW LEAD OF 18 SEP IS NOWHERE IN THE FILE. Correcting the
    birthplace misreport turned up that one reader family read a word beginning
    "Sout" in both parental birthplace boxes - consistent with SOUTH CAROLINA -
    where the other read the informant's "Dont Know". That is cheap positive
    evidence on an ancestor's origin and it existed only inside a reading's note
    and a commit message. A lead nobody is pointed at is a lead nobody works.

(b) THE PHANTOM DOCUMENT IS UNRECORDED. conclude.py now refuses to rest a
    conclusion on it, but the registration itself is still sitting in
    sources.json, so nothing tells anyone to either capture the image or drop
    the entry.

(c) QUEUE ITEM 6 OVERSTATES THE GERMAN PILE and would send a session down a bad
    path. It reads "397 prepped items ... UNBLOCKED", implying a conveyor ready
    to run. Measured 18 Sep: of 351 machine transcripts, roughly EIGHT carry a
    parentage statement; the rest are household or status lists with no
    relationship words. An agent first reported 80 and its own artifacts
    contradicted it.
"""
import io

P = "NEXT_SESSION.md"
s = io.open(P, encoding="utf-8").read()

# ---------------------------------------------------------------- (a) + (b) ---
OLD_HEAD = """**BEFORE THIS LIST, two cheap items found on 17 Sep that are already on disk and
need no login, no credit and no capture — both written up in full in section 7:**"""
NEW_HEAD = """**BEFORE THIS LIST, three cheap items already on disk needing no login, no
credit and no capture — all written up in full in section 7:**"""
assert OLD_HEAD in s
s = s.replace(OLD_HEAD, NEW_HEAD, 1)

OLD_TAIL = """Both were hidden behind a stale-run warning
that was counting eight deliberately-abandoned folders as owed work."""
NEW_TAIL = """**(iii)** re-read the two PARENTAL BIRTHPLACE boxes on
`media/382` blind — **the best new lead of 18 Sep and it is cheap.** One family
read a word beginning **"Sout"** in the father's box and `[?]out[?]` in the
mother's — both consistent with **SOUTH CAROLINA** — while the other family read
the informant's handwritten "Dont Know". Nothing is claimed from either yet. If a
third blind read says South Carolina, that is POSITIVE evidence on David Sherry's
origin (ahn 98) and bears directly on slots 196/197, his own parents. The 17 Sep
record wrongly asserted "either way the certificate records ignorance"; that
claim is withdrawn in six places (see the correction on
`readings.json` E0332-parents).
(i) and (ii) were hidden behind a stale-run warning that was counting eight
deliberately-abandoned folders as owed work."""
assert OLD_TAIL in s
s = s.replace(OLD_TAIL, NEW_TAIL, 1)

# ------------------------------------------------------------------- (c) ------
OLD6 = """**6. THE GERMAN CONVEYOR IS UNBLOCKED** — 397 prepped items, 0 certified, held
six days by the control-card rule. `scratch/prep_de/RUNSHEET.md` steps 1–10.
C035 still waits for Derek's eye; do not spend his attention elsewhere."""
NEW6 = """**6. THE GERMAN PILE IS THINNER THAN THIS ENTRY USED TO CLAIM — MEASURED
18 Sep.** The original wording ("397 prepped items ... UNBLOCKED") is kept below
because the unblocking is real, but it implied a conveyor ready to run and that
is false. Of the 351 machine transcripts, **roughly EIGHT carry a parentage
statement**; the rest are household or status lists with no relationship words.
An agent first reported 80 and its own working files contradicted it. The
transcripts are also FRAGMENTARY (sample lines: "Ilam", "Nro", "Bergrhunted").
Where parentage IS present it is in LATIN, not German — "Laurentii Brünner et
… nata Bäuleinin **legitima Filia**" — so a search for German relationship words
finds nothing and wrongly writes the lane off. The slots it could reach are very
deep (660s, 1320s), i.e. NOT the reachable frontier in section 11.
**A proposed German closure was refused on 18 Sep by an adversarial check**
which found it would have closed two genuinely-open slots while putting nobody on
the chart, and that the identity it rested on is already an OPEN HIGH-severity
conflict (C049) stating that no document read so far says in words that the 1718
groom is the shepherd. Do not re-run that closure without reading C049 first.
*Original entry, still true as far as it goes:* 397 prepped items, 0 certified,
held six days by the control-card rule. `scratch/prep_de/RUNSHEET.md` steps 1–10.
C035 still waits for Derek's eye; do not spend his attention elsewhere."""
assert OLD6 in s
s = s.replace(OLD6, NEW6, 1)

# ------------------------------------------------------- (b) as a real debt ---
ANCHOR = "- **`tools/queue_ledger.py` HAS NO REOPEN OR UNCLOSE"
DEBT = """- **A PHANTOM DOCUMENT IS REGISTERED: `media/census_1950_ed3442_sh24.jpg`.** It
  is in `record/sources.json` and exists under NEITHER `deploy/main/media` NOR
  `snap/main/media`. `tools/conclude.py` now REFUSES to rest a graded conclusion
  on it (fixed 18 Sep — it had been checking citations against the source list
  and never against the filesystem, so a closure could have rested on a file
  nobody holds). The registration itself is untouched, because deleting a
  source entry is a record edit that needs a decision: either capture the image
  or withdraw the entry, and say which. Find it with
  `python -c "..."` over sources.json, or just re-read this line.
  **The general lesson is worth more than the one file:** a gate that checks a
  name against a list and never against the world is checking spelling. Audit
  the other citation gates for the same shape.

"""
assert ANCHOR in s
s = s.replace(ANCHOR, DEBT + ANCHOR, 1)

io.open(P, "w", encoding="utf-8", newline="").write(s)
print("closed three gaps: the South Carolina lead, the phantom source, the German overstatement")
print(f"{P}: {len(s.splitlines())} lines")
