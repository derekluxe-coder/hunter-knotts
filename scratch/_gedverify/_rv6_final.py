import json,re
srcs=json.load(open('record/sources.json',encoding='utf-8'))
b={s['id']:s for s in srcs}
for GED in ('scratch/_gedverify/_audited_59bd9eb.ged','record/hunter-knotts.ged'):
    lines=open(GED,encoding='utf-8').read().split('\n')
    recs=[(lines[i+1][7:],lines[i+3][7:]) for i,L in enumerate(lines) if re.match(r'^0 @S\d+@ SOUR$',L)]
    tr=[(t,f) for t,f in recs if t.endswith('…')]
    loss=sum(len(re.sub(r'[\r\n\t]+',' ',b[f]['caption']).strip())-len(t) for t,f in tr if f in b)
    telem=sum(1 for t,f in tr if t.startswith('CAPTURED'))
    print(f'{GED}: SOUR {len(recs)}  truncated {len(tr)}  loss-over-truncated-only {loss}  telemetry-led {telem}')
