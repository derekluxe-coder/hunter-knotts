import sys, io
from ged4py.parser import GedcomReader
path = r"C:\users\derek\hunter-knotts\record\hunter-knotts.ged"
n_sour=n_obje=n_file=0
errs=[]
try:
    with GedcomReader(path) as g:
        for rec in g.records0():
            if rec.tag == "SOUR":
                n_sour += 1
                for sub in rec.sub_records:
                    if sub.tag == "OBJE":
                        n_obje += 1
                        for s2 in sub.sub_records:
                            if s2.tag == "FILE":
                                n_file += 1
                                if n_file <= 2:
                                    print("  FILE value:", s2.value, "| FORM subtags:",
                                          [x.tag for x in s2.sub_records])
except Exception as e:
    errs.append(repr(e))
print("ged4py parse -> SOUR=%d OBJE=%d FILE=%d exceptions=%s" % (n_sour,n_obje,n_file,errs or "NONE"))
