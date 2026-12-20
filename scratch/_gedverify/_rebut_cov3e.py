import json, collections
pj=json.load(open('record/persons_joined.json',encoding='utf-8'))
EV=json.load(open('record/events.json',encoding='utf-8'))
emitted=set()
for p in pj:
    for k in ('birth','death','burial'):
        f=p.get(k)
        if f and f.get('event_id'): emitted.add(f['event_id'])
missing=[e for e in EV if e['event_id'] not in emitted]

STD={'marriage':'MARR','household':'CENS/RESI','residence':'RESI','occupation':'OCCU',
     'migration':'IMMI/EMIG','cause_of_death':'DEAT.CAUS','baptism':'BAPM/CHR','probate':'PROB',
     'census':'CENS','military_service':'_MILT/EVEN','birth':'BIRT','death':'DEAT','burial':'BURI'}
PROCESS={'method_finding','index_entry','lead','published_account','negative_search_result',
         'conflict_note','correction','CORRECTION','date_correction','finding_aid','archival_finding',
         'identity_resolution','identity_statement','supporting_evidence','name_recovery','dna',
         'court_finding','burial_index','marriage_index','family_roster','marital_status',
         'marital_history','household_member','attribute','obituary','court_record','pension_claim',
         'pension_award','bounty_land_award','marriage_bond','parentage'}

std=[e for e in missing if e['type'] in STD]
proc=[e for e in missing if e['type'] in PROCESS]
print('missing total:', len(missing))
print('  map to a standard vital/event tag:', len(std))
print('  research-process / non-event-tag types:', len(proc))
print('  neither bucket:', len(missing)-len(std)-len(proc), [e["type"] for e in missing if e["type"] not in STD and e["type"] not in PROCESS])

print()
print('of the', len(std), 'standard-taggable missing events, payload present:')
print('  with a date:', sum(1 for e in std if e.get('date')))
print('  with a place:', sum(1 for e in std if e.get('place')))
print('  with date AND place:', sum(1 for e in std if e.get('date') and e.get('place')))
print('  with neither:', sum(1 for e in std if not e.get('date') and not e.get('place')))

print()
par=[e for e in missing if e['type']=='parentage']
print('parentage:', len(par), '| with source_ids:', sum(1 for e in par if e.get('source_ids')),
      '| with quote:', sum(1 for e in par if e.get('quote')),
      '| with date:', sum(1 for e in par if e.get('date')),
      '| with place:', sum(1 for e in par if e.get('place')))
hh=[e for e in missing if e['type']=='household']
print('household :', len(hh), '| date AND place:', sum(1 for e in hh if e.get('date') and e.get('place')))
mar=[e for e in missing if e['type']=='marriage']
print('marriage  :', len(mar), '| with date:', sum(1 for e in mar if e.get('date')),
      '| with place:', sum(1 for e in mar if e.get('place')),
      '| with source_ids:', sum(1 for e in mar if e.get('source_ids')))
