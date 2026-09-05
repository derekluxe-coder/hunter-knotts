#!/usr/bin/env python3
"""Integrate tonight's verified findings into the record (append-only)."""
import json

R = 'C:/Users/derek/hunter-knotts/deploy/main/record'

# ---- sources.json: two additions ----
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

# ---- events.json: three additions ----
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
                 'fiche start (frames 03_0000-03_0009, in processing) and is the likely home of the 1770-1783 block.',
        'quote': 'Bruner | Kunigunde | Mich. — bruner | Ana Maria — Truner | Susana — brune | Kisper — bruner | '
                 'Johannes | Im p. N14 — beuner | Margarethe — bruner | Maria Merz. — bruner | Peter — Brunch | Kasper',
        'note': 'The index rows above are MACHINE READINGS, provisional in spelling, listed to bound the search; '
                'none is accepted as a record fact until read at magnification. The recurring house number N14 '
                '(Humprechtshausen) beside bruner rows is a lead for the house-book volume that is not digitised.',
        'read_by': 'Machine reading (Text Titan II) of index frames 03_0010-03_0025, 2 Sep 2026, transcripts on disk.'
    })

json.dump(ev, open(R + '/events.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('events:', len(ev))

# ---- persons.json: paternal ladder note on Derek's card ----
p = json.load(open(R + '/persons.json', encoding='utf-8'))
container = p if isinstance(p, dict) else None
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
        print('Derek note added; notes count:', len(notes))
        break
json.dump(p, open(R + '/persons.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('persons written; derek-updated:', done)
