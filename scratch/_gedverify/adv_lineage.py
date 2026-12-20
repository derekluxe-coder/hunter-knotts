from ged4py import GedcomReader
with GedcomReader('record/hunter-knotts.ged') as r:
    indi={rec.xref_id:rec for rec in r.records0('INDI')}
    for pid in ('@P0035@','@P0060@','@P0077@','@P0010@'):
        rec=indi[pid]
        f=rec.father; m=rec.mother
        fs = (f.xref_id+' '+f.name.format()) if f else 'None'
        ms = (m.xref_id+' '+m.name.format()) if m else 'None'
        print(pid, repr(rec.name.format()))
        print('    father ->', fs)
        print('    mother ->', ms)
