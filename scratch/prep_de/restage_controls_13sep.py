"""Step 1 control pool correction, 13 Sep evening eye pass.

The eye pass found that five of the six staged candidates are bands or
fragments, measured against the frame's own PAGE XML and ink. Only Ibidem
survived. This promotes one tight re-cut of parocho and records WHY each
voided card is void, with the measurement that shows it.
"""
import json

P = 'scratch/prep_de/certify_steps.json'
d = json.load(open(P, encoding='utf-8'))
s = d['1']

s['controls'] = [
    {"card": "ctrl_20260913_175857_01", "expect": "Ibidem"},
    {"card": "ctrl_20260913_194702_03", "expect": "parocho"},
]

s['controls_note'] = (
    "13 Sep EYE PASS (record session, Anthropic routing) rebuilt this pool. "
    "The two cards above are the only ones that PASS by eye AND by measurement: "
    "each is one complete isolated word whose crop is >=98.8% its own line's ink. "
    "ctrl_20260913_194702_03 is a NEW tight ink-segmented cut of parocho with no "
    "headroom -- it is not the card opus failed; that card (175857_00) was a "
    "3-line band. Re-asking against a corrected card is new evidence, not a "
    "re-roll of the same question."
)

s['controls_void'] = {
    "voided": [
        "ctrl_20260911_185418_00", "ctrl_20260911_185418_01",
        "ctrl_20260911_185418_02", "ctrl_20260911_185418_03",
        "ctrl_20260913_175857_00", "ctrl_20260913_191449_00",
        "ctrl_20260913_191516_00", "ctrl_20260913_191516_02",
        "ctrl_20260913_191516_03", "ctrl_20260913_191516_04",
    ],
    "reason": (
        "TWO SEPARATE DEFECTS. (1) The 11 Sep 185418_* set came from the pre-fix "
        "cutter's zip(want,segs) pairing and frames the wrong words entirely "
        "(eye pass 13 Sep, unchanged). (2) The 13 Sep sets are BANDS AND "
        "FRAGMENTS, measured against the PAGE XML: parocho (175857_00, and its "
        "byte-identical re-issues 191449_00 / 191516_00, md5 5ca2d341) carries "
        "FOUR TextLines -- the line above fills 77.5% of the card versus 50% for "
        "the intended word, and one intruder reads 'scrimary et dorbara nata "
        "Jacobum Hugu', which is verbatim where r0478's failing answer 'Jacobo' "
        "came from; 191516_02 'ein' is a 3-letter function word whose neighbour "
        "above fills 63.0% versus 56.2%; 191516_03 'Nagel' is straddled by "
        "'Humpp: v. Flues...' at 59.6% versus 62.8%; 191516_04 'Hartlingen' is a "
        "69 px box that cannot physically hold a 10-letter word on a page where "
        "5-letter Nagel measures 222 px, and its own expect line is the LEAST "
        "present of the three it catches (45.7%). "
        "ROOT CAUSE, new this pass and wider than the 13 Sep clamp fix: this "
        "frame's TextLine polygons INTERLEAVE vertically -- 'Borthe bapt. "
        "parocho' (y1680-1765) is overlapped by 'fity legitime...' (y1633-1712) "
        "above and 'Humpp:...' (y1715-1830) below, both sharing its columns. The "
        "neighbour clamp measures the gap only to lines strictly above/below, so "
        "a line that vertically OVERLAPS the word is never clamped against and "
        "contributes ink at ANY headroom, including zero. Cards on such lines "
        "cannot be rescued by tightening; they must be cut from ink, not boxes."
    ),
    "eye_by": "certify session 2026-09-13 (evening eye pass)",
}

json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print("step 1 controls now:")
for c in s['controls']:
    print("   %-28s expect=%s" % (c['card'], c['expect']))
print("voided: %d card(s)" % len(s['controls_void']['voided']))
