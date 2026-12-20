import sys, io, traceback
from gedcom.parser import Parser
import gedcom.tags as T
from gedcom.element.individual import IndividualElement
from gedcom.element.family import FamilyElement

GED = r"C:\users\derek\hunter-knotts\record\hunter-knotts.ged"

p = Parser()
try:
    p.parse_file(GED, strict=True)
    print("STRICT PARSE: OK")
except Exception as e:
    print("STRICT PARSE RAISED:", type(e).__name__, e)
    traceback.print_exc()

root = p.get_root_child_elements()
print("top-level elements:", len(root))
from collections import Counter
c = Counter(e.get_tag() for e in root)
print("tags:", dict(c))

# pointer resolution
ptrs = set()
defined = set()
def walk(e, depth=0):
    v = e.get_value()
    if e.get_pointer():
        defined.add(e.get_pointer())
    if isinstance(v, str) and v.startswith('@') and v.endswith('@') and len(v) > 2:
        ptrs.add((e.get_tag(), v))
    for ch in e.get_child_elements():
        walk(ch, depth+1)
for e in root:
    walk(e)
missing = sorted(set(v for t, v in ptrs) - defined)
print("distinct pointers referenced:", len(set(v for t,v in ptrs)))
print("dangling pointers:", missing)
unref = sorted(defined - set(v for t,v in ptrs))
print("defined-but-never-referenced xrefs:", len(unref), unref[:20])

# individuals
inds = [e for e in root if isinstance(e, IndividualElement)]
print("IndividualElement count:", len(inds))
nosex = []
for i in inds:
    tags = [c.get_tag() for c in i.get_child_elements()]
    if 'SEX' not in tags:
        nosex.append(i.get_pointer())
print("INDI without SEX:", len(nosex), nosex)

fams = [e for e in root if e.get_tag() == 'FAM']
nohusb = [f.get_pointer() for f in fams if 'HUSB' not in [c.get_tag() for c in f.get_child_elements()]]
nowife = [f.get_pointer() for f in fams if 'WIFE' not in [c.get_tag() for c in f.get_child_elements()]]
nochil = [f.get_pointer() for f in fams if 'CHIL' not in [c.get_tag() for c in f.get_child_elements()]]
print("FAM w/o HUSB:", len(nohusb), nohusb)
print("FAM w/o WIFE:", len(nowife), nowife)
print("FAM w/o CHIL:", len(nochil), nochil)

# API smoke: names / birth data
bad = 0
for i in inds[:5]:
    print("  ", i.get_pointer(), i.get_name(), i.get_gender(), i.get_birth_data())
