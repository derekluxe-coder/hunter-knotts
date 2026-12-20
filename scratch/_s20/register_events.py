"""Register the three events today's physician-band and burial-band reads support.

Until now the record held this woman's death CERTIFICATE but no death DATE:
ahn 49 carried a marriage, an attribute, a household and a parentage event and
nothing else, because the date-of-death band was registered as a DISPUTE on
17 Sep and therefore nothing was claimed from it. Both required reader families
have now read that date, independently and blind, on a differently-framed band.

GRADED PROBABLE, NOT CONFIRMED, DELIBERATELY. Three reasons, all recorded on
the events themselves: one source; the same field was DISPUTED at lower
magnification twenty-four hours ago; and the corroborating dates sit inside the
same crop, so the two readings of the month are not independent of that context.
PROBABLE attributes publish, and PROBABLE does not extend the chart - which is
correct here, because none of this adds a person or fills a slot.

Ids start at E0340: E0333, E0334 and E0337 appear in record/reviews.json as
PLANTED DECOY ids and must not be confused with real events.
"""
import json
import sys

sys.path.insert(0, "tools")
from atomic_json import write_atomic  # noqa: E402

IMG = "media/382_1917_death_certificate_Randolph_Co_Nettle_Creek_Twp_reg104.jpg"

WHY_PROBABLE = (
    "WHY PROBABLE AND NOT CONFIRMED, stated so no later session has to guess. "
    "(1) ONE SOURCE: there is exactly one Indiana State Board of Health "
    "certificate per death and no second document of this class exists to "
    "corroborate it. (2) THE SAME FIELD WAS DISPUTED YESTERDAY: reading "
    "E0332-dod-disputed records cowork-fable reading 'June [blotted] 3' and "
    "cowork-opus calling the month unresolvable on the narrow crop "
    "[1640,1000,1120,200]. That dispute STANDS and is not edited. (3) THE TWO "
    "NEW READINGS ARE NOT CONTEXT-INDEPENDENT: the band read today covers the "
    "whole medical-certificate column, so each reader saw the month beside four "
    "further dates in the same pen. That is how a paleographer reads a blotted "
    "word and it is legitimate, but it is weaker than two families resolving "
    "the word in isolation, and the difference is not recoverable later by "
    "adding confidence. WHAT WOULD RAISE THIS TO CONFIRMED: a second, "
    "independent document giving the date - the Indiana death index entry for "
    "Randolph County 1917 registered no. 104, or a cemetery or memorial record.")

COMMON_READ_BY = (
    "Blind two-family engine read, 18 Sep 2026, through tools/reader_isolation.py: "
    "cowork-opus and cowork-fable, one vote each, no control card offered "
    "(uncontrolled=true; this sheet was measured sheet-wide on 17 Sep as unable "
    "to supply a control-grade single word, and control cards became optional on "
    "Derek's word the same day). The two answers were compared MECHANICALLY by "
    "tools/agree.py per field and per word, not by eye.")

EVENTS = [
    {
        "event_id": "E0340",
        "type": "death",
        "person_ahn": 49,
        "person_name": "Susanna Knott(s)",
        "date": "1917-06-03",
        "date_precision": "day",
        "place": "Nettle Creek Township, Randolph County, Indiana",
        "source_ids": [IMG],
        "confidence": "PROBABLE",
        "quote": ("FULL NAME: Susan Knotts | DATE OF DEATH: June 3, 1917 | "
                  "I HEREBY CERTIFY, that I attended deceased from April 1, 1917 "
                  "to June 2, 1917 | that I last saw her alive on June 2, 1917 | "
                  "Signed F. E. Keith, M.D. | June 3, 1917 | Address: Modoc"),
        "basis": ("THE DATE OF DEATH, WHICH THIS RECORD HAS NEVER HELD. Before "
                  "today ahn 49 carried no death event at all - the certificate "
                  "was registered, her parents were read from it and slots 98 "
                  "and 99 closed on it, but the date band had come back DISPUTED "
                  "so no date was claimed. Both required reader families have now "
                  "read Month 'June', Day '3', Year '1917' without hedging, "
                  "independently and blind, on target in1917-cert104-physician. "
                  "THE DOCUMENT CORROBORATES ITSELF, which is the check this "
                  "record trusts on a single source: the attending physician "
                  "writes four further dates in his own hand on the same sheet - "
                  "attended from April 1 to June 2, last saw her alive June 2, "
                  "signed June 3 - and the undertaker's block, read as a separate "
                  "target from a separate crop, gives burial June 5. A death on "
                  "3 June 1917 is the only date consistent with all six. "
                  + WHY_PROBABLE),
        "note": ("NOT CLAIMED FROM THIS READING: the TIME of death. cowork-fable "
                 "reads '3 [a/p?] m'; cowork-opus calls it unresolvable because an "
                 "oversized '4' and '0' are written across that line. The two "
                 "families disagree and nothing is recorded. "
                 "THIS EVENT ADDS NO PERSON AND FILLS NO SLOT. It puts a date on "
                 "a person already on the chart."),
        "read_by": COMMON_READ_BY,
        "single_source_reason": (
            "An Indiana State Board of Health certificate of death is the "
            "determinate record class for a date of death after 1899, and only "
            "one exists per death, so there is no second document of this class "
            "to corroborate it with. What stands in for corroboration here is "
            "INTERNAL: six dates written by two different hands on the one sheet "
            "(the physician's five, the undertaker's one), read as three separate "
            "blind targets from three separate crops, all consistent with 3 June "
            "1917. The grade is PROBABLE rather than CONFIRMED precisely because "
            "internal consistency is not an independent source."),
        "reading_ids": ["E0332-physician", "E0332-burial", "E0332-identity"],
        "engine_targets": ["in1917-cert104-physician"],
        "supersedes_dispute": ("E0332-dod-disputed is NOT withdrawn and NOT "
                               "re-graded. It records what the narrow crop "
                               "produced and remains true of that crop."),
    },
    {
        "event_id": "E0341",
        "type": "burial",
        "person_ahn": 49,
        "person_name": "Susanna Knott(s)",
        "date": "1917-06-05",
        "date_precision": "day",
        "place": "[place of burial NOT ESTABLISHED - the cemetery name is disputed]",
        "source_ids": [IMG],
        "confidence": "PROBABLE",
        "quote": ("FULL NAME: Susan Knotts | DATE OF BURIAL: June 5, 1917 | "
                  "WAS THE BODY EMBALMED? No | EMBALMER'S LICENSE NO.: 37"),
        "basis": ("THE DATE OF BURIAL, from the undertaker's block, read blind as "
                  "its own target (in1917-cert104-burial) from its own crop. Both "
                  "required reader families read June 5 1917, that the body was "
                  "not embalmed, and licence number 37. Two days after the death "
                  "date read from the physician's band, and consistent with it. "
                  + WHY_PROBABLE),
        "note": ("THE PLACE OF BURIAL IS NOT ESTABLISHED AND IS NOT GUESSED. The "
                 "two families disagree on the cemetery name - cowork-fable reads "
                 "'Pisgah[?] Cemetry[?]', cowork-opus 'P[?]s[?]p[?]e Cemetery' - "
                 "and agree only on the word 'Cemetery'. Both readings are "
                 "recorded verbatim on E0332-burial and NEITHER is registered. "
                 "THE UNDERTAKER'S NAME IS ALSO DISPUTED ('Davis Merker[?]' "
                 "against 'N[?]ovis M[?]e[?]ker') and is not registered. "
                 "A WARNING FOR WHOEVER RESOLVES THIS: the address in the "
                 "undertaker's block reads 'Alexandria, Ind', which is in MADISON "
                 "county, while the certificate is filed in RANDOLPH county. That "
                 "is the undertaker's own address, NOT the place of burial, and it "
                 "must not be used to place the grave. "
                 "BOTH READERS HEDGED THE DAY FIGURE with a [?], so under the "
                 "house rule this is a hedged agreement and wants an eye before "
                 "anything leans on it."),
        "read_by": COMMON_READ_BY,
        "single_source_reason": (
            "The same certificate; see E0340. The burial block was read as a "
            "separate blind target from a separate crop, so it is a second "
            "independent READING, which is not the same thing as a second "
            "independent SOURCE and is not treated as one."),
        "reading_ids": ["E0332-burial", "E0332-identity"],
        "engine_targets": ["in1917-cert104-burial"],
    },
    {
        "event_id": "E0342",
        "type": "cause_of_death",
        "person_ahn": 49,
        "person_name": "Susanna Knott(s)",
        "date": "1917-06-03",
        "date_precision": "day",
        "place": "Nettle Creek Township, Randolph County, Indiana",
        "source_ids": [IMG],
        "confidence": "PROBABLE",
        "quote": ("FULL NAME: Susan Knotts | The CAUSE OF DEATH was as follows: "
                  "Carcinoma of Stomach | Contributory (SECONDARY): Involvement "
                  "of Liver | Signed F. E. Keith, M.D."),
        "basis": ("The attending physician's stated cause of death, read blind by "
                  "both required reader families on target "
                  "in1917-cert104-physician. Both read 'Carcinoma of Stomach' as "
                  "the primary cause and 'Involvement of Liver' as contributory. "
                  + WHY_PROBABLE),
        "note": ("THE QUALIFIER IS NOT REGISTERED because the families differ: "
                 "cowork-opus reads 'Probable Carcinoma', cowork-fable 'Probably "
                 "Carcinoma'. Either way the physician himself hedged the "
                 "diagnosis, and that hedge is his, not the readers'. "
                 "ALSO NOT REGISTERED: the word following 'Stomach with' - "
                 "cowork-fable reads 'Secondary', cowork-opus will not resolve it. "
                 "NO DURATION IS REGISTERED: both families report the duration "
                 "boxes empty or illegible."),
        "read_by": COMMON_READ_BY,
        "single_source_reason": (
            "The same certificate; see E0340. A cause of death is stated once, by "
            "the attending physician, on the one certificate."),
        "reading_ids": ["E0332-physician"],
        "engine_targets": ["in1917-cert104-physician"],
    },
]

path = "record/events.json"
events = json.loads(open(path, encoding="utf-8").read())
existing = {e.get("event_id") for e in events}
clash = [e["event_id"] for e in EVENTS if e["event_id"] in existing]
if clash:
    raise SystemExit("REFUSED: event ids already exist: %s" % clash)

events.extend(EVENTS)
write_atomic(path, events, indent=1)
print("registered %d event(s); events.json now holds %d" % (len(EVENTS), len(events)))
for e in EVENTS:
    print("  + %s  %-15s ahn %s  %s  %s"
          % (e["event_id"], e["type"], e["person_ahn"], e["date"], e["confidence"]))
