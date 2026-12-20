import re, collections, sys
for path in ['scratch/_gedverify/audited_59bd9ebf.ged','record/hunter-knotts.ged']:
    lines=open(path,encoding='utf-8-sig').read().split('\n')
    n_obje_ptr=n_obje_inline=0; file_under_obje=0; form_under_file=0
    noext=[]; blocks=[]
    i=0
    while i<len(lines):
        L=lines[i]
        m=re.match(r'^(\d+) OBJE\s*(.*)$',L)
        if m:
            lvl=int(m.group(1)); rest=m.group(2).strip()
            if rest.startswith('@'): n_obje_ptr+=1; i+=1; continue
            n_obje_inline+=1
            j=i+1; sub=[]
            while j<len(lines):
                mm=re.match(r'^(\d+) ',lines[j])
                if not mm or int(mm.group(1))<=lvl: break
                sub.append(lines[j]); j+=1
            for k,s in enumerate(sub):
                fm=re.match(r'^%d FILE (.*)$'%(lvl+1),s)
                if fm:
                    file_under_obje+=1
                    val=fm.group(1)
                    # does a FORM at lvl+2 immediately follow within this FILE?
                    has_form=False
                    for t in sub[k+1:]:
                        tm=re.match(r'^(\d+) (\w+)',t)
                        if not tm: break
                        if int(tm.group(1))<=lvl+1: break
                        if int(tm.group(1))==lvl+2 and tm.group(2)=='FORM': has_form=True; break
                    if has_form: form_under_file+=1
                    base=val.rsplit('/',1)[-1]
                    if '.' not in base: noext.append(val)
            blocks.append((i+1,[L]+sub))
            i=j; continue
        i+=1
    print('FILE:',path)
    print('  inline OBJE (no pointer):',n_obje_inline,' pointer OBJE:',n_obje_ptr)
    print('  FILE under inline OBJE  :',file_under_obje)
    print('  of those WITH FORM      :',form_under_file)
    print('  of those MISSING FORM   :',file_under_obje-form_under_file)
    print('  FILE values w/o extension:',len(noext),'distinct:',len(set(noext)))
    for v in sorted(set(noext))[:5]: print('     ',v)
    print('  first inline OBJE block at line',blocks[0][0],':')
    for s in blocks[0][1]: print('     ',repr(s))
    print()
