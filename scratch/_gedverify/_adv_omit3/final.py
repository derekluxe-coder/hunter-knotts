import json,collections
ged=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
ev=json.load(open('record/events.json',encoding='utf-8'))
pj=json.load(open('record/persons_joined.json',encoding='utf-8'))
t=collections.Counter(l.split(' ')[1] for l in ged if l.startswith('1 '))
print("FROM THE BYTES ALONE: BIRT=%d DEAT=%d BURI=%d -> %d event slots"
      %(t['BIRT'],t['DEAT'],t['BURI'],t['BIRT']+t['DEAT']+t['BURI']))
print("FROM THE BYTES ALONE: MARR=%d CENS=%d RESI=%d OCCU=%d IMMI=%d EMIG=%d BAPM=%d CHR=%d PROB=%d EVEN=%d FACT=%d ASSO=%d NOTE=%d"
      %tuple(t[k] for k in 'MARR CENS RESI OCCU IMMI EMIG BAPM CHR PROB EVEN FACT ASSO NOTE'.split()))
reach={p[k]['event_id'] for p in pj if not p.get('living')
       for k in ('birth','death','burial') if p.get(k)}
print("events.json=%d  reachable=%d  UNREPRESENTED=%d  (%.0f%%)"
      %(len(ev),len(reach),len(ev)-len(reach),100*(len(ev)-len(reach))/len(ev)))
c=collections.Counter(e['type'] for e in ev if e['event_id'] not in reach)
print("top omitted types:", ' '.join(f"{t_}={n}" for t_,n in c.most_common(14)))
print("standard-tag classes omitted: marriage=%d household=%d residence=%d occupation=%d "
      "migration=%d military_service=%d baptism=%d census=%d probate=%d cause_of_death=%d"
      %tuple(c[k] for k in ('marriage','household','residence','occupation','migration',
                            'military_service','baptism','census','probate','cause_of_death')))
print("34 persons_joined records carry a computed p['marriage'] the emitter never writes:",
      sum(1 for p in pj if p.get('marriage')))
