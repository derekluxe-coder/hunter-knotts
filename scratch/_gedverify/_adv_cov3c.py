import json, re, collections
R='record/'
ev=json.load(open(R+'events.json',encoding='utf-8'))
pj=json.load(open(R+'persons_joined.json',encoding='utf-8'))
src=json.load(open(R+'sources.json',encoding='utf-8'))
ged=open(R+'hunter-knotts.ged',encoding='utf-8').read()
byid={e['event_id']:e for e in ev}
reach=set()
for p in pj:
    for k in ('birth','death','burial'):
        f=p.get(k)
        if f and f.get('event_id') and not p.get('living'): reach.add(f['event_id'])
missing=set(byid)-reach

# 1. do the DOCUMENTS of the dropped events still appear in the .ged as SOUR records?
files=set(re.findall(r'^2 FILE (.+)$', ged, re.M))
need=set()
for i in missing:
    for s in (byid[i].get('source_ids') or []): need.add(s)
print('distinct source_ids cited by the 259 dropped events:',len(need))
print('  present as a 2 FILE line in the .ged      :',len(need & files))
print('  absent from the .ged entirely             :',len(need - files))
print('  examples absent:',sorted(need-files)[:6])

# 2. persons_joined carries a computed marriage best-fact that the emitter never uses
mj=[p for p in pj if p.get('marriage')]
print('\npersons with a computed "marriage" best-fact in persons_joined.json:',len(mj))
print('  of those, non-living:',sum(1 for p in mj if not p.get('living')))
print('  MARR lines in .ged:',len(re.findall(r'^1 MARR', ged, re.M)))
print('  example:',mj[0]['name'],json.dumps(mj[0]['marriage']))

# 3. quotes: total characters of transcription in dropped events
q=sum(len(byid[i].get('quote') or '') for i in missing)
qa=sum(len(e.get('quote') or '') for e in ev)
print('\nquote chars in dropped events: %d of %d (%.0f%%)'%(q,qa,100*q/qa))

# 4. how many dropped events are "research metadata" with no standard 5.5.1 tag?
meta={'method_finding','index_entry','lead','dna','published_account','negative_search_result',
 'conflict_note','correction','CORRECTION','finding_aid','identity_statement','identity_resolution',
 'archival_finding','date_correction','supporting_evidence','name_recovery','court_finding',
 'family_roster','burial_index','marriage_index','household_member','marital_history','marital_status'}
nm=sum(1 for i in missing if byid[i]['type'] in meta)
print('\ndropped events of research-metadata type (no standard tag):',nm)
print('dropped events of a type with a standard 5.5.1 tag        :',len(missing)-nm)
