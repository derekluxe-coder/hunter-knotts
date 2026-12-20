from ged4py.parser import GedcomReader
import collections
p="scratch/_gedverify/_audited_59bd9eb.ged"
with GedcomReader(p) as g:
    inds=list(g.records0("INDI")); fams=list(g.records0("FAM")); srcs=list(g.records0("SOUR"))
    print("parsed OK -> INDI:",len(inds),"FAM:",len(fams),"SOUR:",len(srcs))
    links=0; famsour=0
    for f in fams:
        for sub in f.sub_tags("HUSB","WIFE","CHIL"): links+=1
        if f.sub_tag("SOUR"): famsour+=1
    print("lineage pointers resolved by importer:",links,"| FAM records with a SOUR:",famsour)
    # orphan sources as the importer sees them
    cited=set()
    for i in inds:
        for st in i.sub_records:
            for s2 in st.sub_records:
                if s2.tag=="SOUR": cited.add(s2.value)
    print("sources cited by importer:",len(cited),"| orphan SOUR records:",len(srcs)-len(cited))
