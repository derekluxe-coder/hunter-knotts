#!/usr/bin/env python3
"""Round 2 integration: Agnes narrowing, volume structure, variance flags."""
import json

R = 'C:/Users/derek/hunter-knotts/deploy/main/record'

ev = json.load(open(R + '/events.json', encoding='utf-8'))
have = {e['event_id'] for e in ev}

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
                 'remain uncharacterised. The record\'s calibration table stopped at fiche 08 and must be extended '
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
                                'be cited until the index row is verified at magnification.',
        'basis': 'ALIVE 6 Feb 1777: named as mother at Anna Dorothea\'s baptism (E0060). REPLACED by Jan 1780: '
                 'the baptism of that month names Anna née Beumlein (E0071), and Caspar\'s remarriage is recorded '
                 '(E0096, folio 39). The surviving death register from June 1777 through 1781 was machine-read in '
                 'full this night with NO Agnes, no Heinlein, and no Brünner woman of the right shape. The register '
                 'itself is missing March 1776 to June 1777 (E0205). Therefore her death falls in the only uncovered '
                 'slice of her window: 6 February to June 1777 — inside the lost months.',
        'quote': '1777 baptism: "Kaspari Brüner et Agnes nata Heinlein" || register gap: folio 45 ends March 1776, folio 46 begins June 1777',
        'note': 'THIS NARROWS C035\'S REMAINING QUESTION FROM A YEAR-WIDE WINDOW TO FOUR MONTHS INSIDE LOST PAGES. '
                'One faint index row in the death index first run (p.128, B-block, beside Brüner and Bäuerlein rows, '
                'place column unclear) reads "Agnes" to the machine; its year column is too faint to machine-read '
                'and it is the designated verification target at magnification next session. The machine negative '
                'search of June 1777-1781 is a finding-aid grade result, not yet a logged negative under the '
                'record\'s reading rules.',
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
        'single_source_reason': 'Two readings of the same word disagree; neither may be trusted over the other '
                                'until the image is re-opened at magnification.',
        'basis': 'Vol. 03159 marriage p.16 was read at 5x on 1 Sep 2026 as "vidua Eva Bäumleinin" (E0203). The '
                 'machine re-read of the same frame returns "vidua Eva Grünlein de Hamb." — one pen-stroke apart '
                 'in Kurrent. The prior magnified human reading is provisionally preferred; the variance is '
                 'recorded so the re-verification is not forgotten.',
        'quote': 'machine: "com prædica vidua Eva Grünlein de Hamb." || prior read: "cum pudica vidua Eva Bäumleinin de Hembr[echtshausen]"',
        'note': 'A variance flag, not a correction. Nothing downstream changes until the image decides.',
        'read_by': 'Machine reading (Text Titan II) of 03159 frame 04_0011 vs the recorded 5x reading, 2 Sep 2026.'
    })

json.dump(ev, open(R + '/events.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('events:', len(ev))
