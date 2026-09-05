#!/usr/bin/env python3
"""Apply ALL of tonight's record additions to the CANONICAL files (ROOT/record/).

Background (2 Sep 2026, ~3:45 AM): the earlier integrate scripts wrote to
deploy/main/record/ — a deploy tree copy — and publish.py syncs ROOT/record/
OVER both trees, wiping them. This script is idempotent: safe to re-run.
"""
import json

R = 'C:/Users/derek/hunter-knotts/record'   # THE canonical store

# ---------------- sources ----------------
src = json.load(open(R + '/sources.json', encoding='utf-8'))
src_ids = {s['id'] for s in src}

if 'derek:23andMe-raw-y-calls' not in src_ids:
    src.append({
        'id': 'derek:23andMe-raw-y-calls',
        'image': None, 'thumb': None, 'on_server': False, 'image_pending': True,
        'caption': "Derek's own 23andMe raw data file, Y chromosome. 2,433 callable Y positions matched "
                   "position-by-position against the ISOGG 2016.01.04 variant table that 23andMe's own yhaplo "
                   "tool uses (20,904 definitions), on 2 Sep 2026 — read directly from the raw file, not from "
                   "any third-party report.",
        'repository': "Derek's own genetic data",
        'citation': '23andMe raw data, Y calls vs ISOGG 2016.01.04 ladder, read 2 Sep 2026.',
        'transcription': 'R1b-M269> L23+ > L51+ > P312 (inferred) > DF27 (inferred) > M167/SRY2627+; trunk '
                         'negatives U106-, U152-, L21-. Sporadic derived calls at known paralog/ambiguous Y '
                         'positions were dismissed as mapping artefacts, each noted in the analysis file.',
        'image_pending_reason': "A data file, not a document image. It is Derek's own and is not published.",
        'capture_attempted': 'Analysis performed in session from genome_Derek_Hunter_v4_Full_20250214212024.txt; '
                             'ladder-walk scripts and intermediate files in dna/23andme/.'
    })

if 'matricula:03160-deaths-08_0025-08_0026-tt2' not in src_ids:
    src.append({
        'id': 'matricula:03160-deaths-08_0025-08_0026-tt2',
        'image': None, 'thumb': None, 'on_server': False, 'image_pending': True,
        'caption': 'Mechenried vol. 03160 death register, frames 08_0025 (folios 44-45) and 08_0026 (folios 46-47), '
                   'machine-read by Text Titan II (model 579509) on 2 Sep 2026. The two frames are the calendar '
                   'boundary: folio 45 ends with deaths of early March 1776, folio 46 begins with deaths of June '
                   '1777. Fifteen months of deaths are recorded nowhere between them.',
        'repository': 'Diözesanarchiv Würzburg via Matricula Online, frames downloaded at full resolution',
        'citation': 'Pfarrmatrikel Mechenried, vol. 03160, Sterbefälle, folios 44-47, 1775-1777; Matricula frames 08_0025-08_0026.',
        'transcription': 'folio 45 last entries: Anno Domini MDCCLXXVI ... 26 Jan ... 11 feb: obiit ... Joannes Lutz '
                         '... 2. Marti — folio 46 first entries: Anno MDCCLXXVII ... [1]0 Juny ... 20 July ... 22 July Ursula Schmittin',
        'image_pending_reason': 'Frames are downloaded at native resolution to scratch/calibration/; machine '
                                'transcripts to scratch/tk_results/. Not yet cropped and published to the sites.',
        'capture_attempted': 'Machine reading graded finding-aid (~48 percent word accuracy on a known page, '
                             'measured the same night). Names are provisional until read at magnification from the image.'
    })

json.dump(src, open(R + '/sources.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('sources:', len(src))

# ---------------- events ----------------
ev = json.load(open(R + '/events.json', encoding='utf-8'))
have = {e['event_id'] for e in ev}

if 'E0204' not in have:
    ev.append({
        'event_id': 'E0204', 'type': 'dna', 'person_ahn': 1, 'person_name': 'Derek Michael Hunter',
        'date': '2026-09-02', 'date_precision': 'day', 'place': None,
        'source_ids': ['derek:23andMe-raw-y-calls'],
        'confidence': 'CONFIRMED',
        'single_source_reason': 'One data file, but every rung of the ladder is an independently checkable genotype call within it.',
        'basis': "Y calls from Derek's raw file matched position-by-position against the same ISOGG variant table "
                 "23andMe's own yhaplo uses. Every branch-defining position was called derived or ancestral "
                 "explicitly in the file; P312 and DF27 are reached by inference from the pattern because their "
                 "defining SNPs are not on the v4 chip, and the inference is pinned by M167/SRY2627 being directly "
                 "positive — a SNP that sits under DF27 and nowhere else. U106, U152 and L21 are directly negative, "
                 "excluding the other P312 trunks.",
        'quote': 'R1b-M269 > L23 > L51 > P312 (inferred) > DF27 (inferred) > M167/SRY2627+ ; U106- U152- L21-',
        'note': 'THE PATERNAL LADDER, READ FROM THE SAME FILE AS THE MATERNAL ONE. M167 (SRY2627) is a rare '
                'Atlantic-facing branch concentrated in Iberia, southern France and the British Isles — a genuine '
                'deep-origin clue for the Hunter male line. Sporadic derived calls at known paralog/ambiguous '
                'positions were dismissed as mapping artefacts; the reasoning is in dna/23andme/.',
        'read_by': 'Computed from the raw genotype file by script, 2 Sep 2026; the ladder and the negatives were '
                   'each read from explicit SNP calls, not from any company report.'
    })

if 'E0205' not in have:
    ev.append({
        'event_id': 'E0205', 'type': 'method_finding',
        'person_ahn': None,
        'person_name': 'The death register is missing fifteen months — March 1776 to June 1777',
        'date': '2026-09-02', 'date_precision': 'day', 'place': 'Mechenried',
        'source_ids': ['matricula:03160-deaths-08_0025-08_0026-tt2'],
        'confidence': 'PROBABLE',
        'single_source_reason': 'The boundary is read on the two frames that carry it; whether the months were '
                                'lost, never recorded, or sit elsewhere in the volume is not yet known.',
        'basis': 'Machine transcripts of frames 08_0025 and 08_0026 (folio numbers and year headings read directly '
                 'from the pages). Folio 45 ends in early March 1776; folio 46 begins in June 1777. The death '
                 'index volumes are being read to locate any deaths of the missing window wherever they were recorded.',
        'quote': 'folio 45: Anno Domini MDCCLXXVI ... 2. Marti || folio 46: Anno MDCCLXXVII ... 10 Juny',
        'note': "THIS IS THE AGNES HEINLEIN WINDOW. Her death (Feb 1777 - Jan 1780 by the record's own logic) "
                'either falls inside the missing months or in an index block not yet located. The search is NOT '
                'a failure and NOT complete; it is precisely bounded.',
        'read_by': 'Machine reading (Text Titan II) of the two boundary frames, 2 Sep 2026, transcripts on disk.'
    })

if 'E0206' not in have:
    ev.append({
        'event_id': 'E0206', 'type': 'method_finding',
        'person_ahn': None,
        'person_name': 'How the 03161 death index is built — and where its Brüner rows sit',
        'date': '2026-09-02', 'date_precision': 'day', 'place': None,
        'source_ids': ['matricula:03160-deaths-08_0025-08_0026-tt2'],
        'confidence': 'PROBABLE',
        'single_source_reason': 'Structure established from the printed page numbers and surname runs of nine '
                                'index frames read the same night.',
        'basis': 'Volume 03161 fiche 03 carries the death index as CHRONOLOGICAL BLOCKS, each with its own '
                 'A-to-Z run. The run on pages 129-160 (frames 03_0010-03_0025) is the later era (years '
                 '1799-1816 visible); its Brüner/Brückner rows sit on pages 129-134. An earlier run begins at '
                 'fiche start (frames 03_0000-03_0009, read: A and B sections) and is the likely home of the '
                 '1770-1783 block.',
        'quote': 'Bruner | Kunigunde | Mich. — bruner | Ana Maria — Truner | Susana — brune | Kisper — bruner | '
                 'Johannes | Im p. N14 — beuner | Margarethe — bruner | Maria Merz. — bruner | Peter — Brunch | Kasper',
        'note': 'The index rows above are MACHINE READINGS, provisional in spelling, listed to bound the search; '
                'none is accepted as a record fact until read at magnification. The recurring house number N14 '
                '(Humprechtshausen) beside bruner rows is a lead for the house-book volume that is not digitised.',
        'read_by': 'Machine reading (Text Titan II) of index frames 03_0010-03_0025, 2 Sep 2026, transcripts on disk.'
    })

if 'E0207' not in have:
    ev.append({
        'event_id': 'E0207', 'type': 'method_finding',
        'person_ahn': None,
        'person_name': 'The volume did not end at fiche 08 — fiches 09-12 identified',
        'date': '2026-09-02', 'date_precision': 'day', 'place': 'Mechenried',
        'source_ids': ['matricula:03160-deaths-08_0025-08_0026-tt2'],
        'confidence': 'CONFIRMED',
        'single_source_reason': 'Page-level year and folio headings read directly from the frames.',
        'basis': 'Volume 03160 carries TWELVE fiches, not eight. Fiche 09 opens a SECOND DEATH BOOK at the year '
                 '1783 with its own foliation (folio 54 at 09_0001, reaching 1797 by 09_0012). Fiche 10 opens as a '
                 'tabular register of a different kind (271 dense lines, column headers incl. Nomen). Fiches 11-12 '
                 "remain uncharacterised. The record's calibration table stopped at fiche 08 and must be extended "
                 'before any negative search of 1783+ deaths is claimed.',
        'quote': '09_0001 heading: "1783 54" · 09_0012 heading: "76 / 1797."',
        'note': 'Found by probing the frame map beyond the calibrated range on 2 Sep 2026.',
        'read_by': 'Machine reading (Text Titan II) of frames 09_0001, 09_0006, 09_0012, 10_0001, 2 Sep 2026.'
    })

if 'E0208' not in have:
    ev.append({
        'event_id': 'E0208', 'type': 'death', 'person_ahn': 331,
        'person_name': 'Agnes Heinlein (chart: Agnes Brünner, née Heinlein)',
        'date': '1777-02-06/1777-06', 'date_precision': 'range', 'place': 'Mechenried',
        'source_ids': ['matricula:03160-deaths-08_0025-08_0026-tt2'],
        'confidence': 'PROBABLE',
        'single_source_reason': 'The boundary is arithmetic from three records plus a bounded machine search; '
                                'the death itself falls in pages that no longer survive, so no direct entry can '
                                'be cited until an index row is verified at magnification.',
        'basis': "ALIVE 6 Feb 1777: named as mother at Anna Dorothea's baptism (E0060). REPLACED by Jan 1780: "
                 'the baptism of that month names Anna née Beumlein (E0071), and Caspar\'s remarriage is recorded '
                 '(E0096, folio 39). The surviving death register from June 1777 through 1781 was machine-read in '
                 'full this night with NO Agnes, no Heinlein, and no Brünner woman of the right shape. The register '
                 'itself is missing March 1776 to June 1777 (E0205). Therefore her death falls in the only uncovered '
                 'slice of her window: 6 February to June 1777 — inside the lost months.',
        'quote': '1777 baptism: "Kaspari Brüner et Agnes nata Heinlein" || register gap: folio 45 ends March 1776, folio 46 begins June 1777',
        'note': "THIS NARROWS C035'S REMAINING QUESTION TO FOUR MONTHS INSIDE LOST PAGES. Update 2 Sep: the faint "
                "index 'Agnes' row on p.128 was row-reconstructed against its neighbours and sits inside a "
                "BAUDEMLEIN/Baumerlein surname block (rows above 'Bauerlein mechnerin', below 'Barchen Mich / "
                "Bruner Joh. Lorenz') — most likely an Agnes OF THE BAUMLIN FAMILY, not Agnes Heinlein; DOWNGRADED "
                'as a pointer for her. The conclusion stands on the window arithmetic alone: alive 6 Feb 1777, '
                'absent from every surviving page to 1781, remarriage on record. The machine negative search of '
                "June 1777-1781 remains finding-aid grade, not a logged negative under the record's reading rules.",
        'read_by': 'Synthesis of recorded events E0060/E0071/E0096 with machine transcripts of frames 08_0025-08_0028, 2 Sep 2026.'
    })

if 'E0209' not in have:
    ev.append({
        'event_id': 'E0209', 'type': 'method_finding',
        'person_ahn': None,
        'person_name': '1703 marriage — machine re-read challenges one surname',
        'date': '2026-09-02', 'date_precision': 'day', 'place': None,
        'source_ids': ['matricula:03160-deaths-08_0025-08_0026-tt2'],
        'confidence': 'UNVERIFIED',
        'single_source_reason': 'Readings of the same word disagree; the standing read is preferred on stated '
                                'grounds until the image is re-opened at magnification.',
        'basis': 'Vol. 03159 marriage p.16 was read at 5x on 1 Sep 2026 as "vidua Eva Bäumleinin" (E0203). Machine '
                 're-reads of the same frame returned "Eva Grünlein" (full page) and "Eva Brunlein" (2x entry '
                 'crop) — one pen-stroke apart in Kurrent. RESOLUTION: the prior magnified read (BAUDEMLEIN) '
                 'STANDS on two stated grounds: (1) the record hierarchy — a direct 5x read outranks a machine '
                 'pass; (2) corroboration — Bäumlein is an attested Humprechtshausen family in this record '
                 '(Sigismund Bäumlein, E0098/E0107-108), while Grünlein and Brunlein are unattested anywhere in '
                 'the parish materials read so far. Final confirmation remains a 5x image re-read.',
        'quote': 'machine full-page: "com praedica vidua Eva Grünlein de Hamb." || machine 2x entry crop: "com '
                 'podica vidua Eva Brunlein de Homb" || prior 5x human read: "cum pudica vidua Eva Bäumeinin de Hembr[echtshausen]"',
        'note': 'A variance flag with a stated resolution, not a correction. E0203 remains as filed. Next machine '
                'help owed: 4x upscale + adaptive binarization of the name region, a Kurrent-specialist model, '
                "and the same surname in Eva's children's baptisms (03159, 1703-1710) where the word repeats.",
        'read_by': 'Machine arbitration: full page + 2x enlarged entry crop (Text Titan II), 2 Sep 2026; decision '
                   'per CONFIDENCE_POLICY hierarchy.'
    })

json.dump(ev, open(R + '/events.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('events:', len(ev))

# ---------------- persons: Derek's paternal-ladder note ----------------
p = json.load(open(R + '/persons.json', encoding='utf-8'))
people = p if isinstance(p, list) else p.get('persons', p)
items = people.items() if isinstance(people, dict) else ((x.get('id', i), x) for i, x in enumerate(people))
done = False
for pid, per in items:
    if isinstance(per, dict) and per.get('id') == 'IC8E0CDDF33':
        notes = per.get('notes') or []
        if not any('THE PATERNAL LADDER' in str(n) for n in notes):
            notes.append(
                'THE PATERNAL LADDER, FROM THE SAME FILE: Y-DNA R1b-M269 > L23 > L51 > P312 (inferred) > DF27 '
                '(inferred) > M167/SRY2627+, with U106, U152 and L21 all directly negative. Every rung is an '
                'explicit genotype call in the raw file except P312/DF27, whose inference is pinned by M167 '
                'being directly positive — M167 sits under DF27 and nowhere else. M167 (SRY2627) is a rare '
                'Atlantic branch concentrated in Iberia, southern France and the British Isles: a deep-origin '
                'clue for the Hunter male line. Sporadic derived calls at paralog/ambiguous Y positions were '
                'dismissed as mapping artefacts, reasoning in dna/23andme/. Read 2 Sep 2026; mirrors the '
                'maternal ladder below.')
        per['notes'] = notes
        done = True
        print('Derek note added; notes:', len(notes))
        break
json.dump(p, open(R + '/persons.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('persons written; derek-updated:', done)
