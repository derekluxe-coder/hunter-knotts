import io, re, collections
lines = io.open("record/hunter-knotts.ged", encoding="utf-8").read().split("\n")
defined = set(re.match(r"^0 @([^@]+)@ SOUR", l).group(1) for l in lines if re.match(r"^0 @[^@]+@ SOUR", l))
refs = collections.Counter()
for l in lines:
    m = re.match(r"^(\d+) SOUR @([^@]+)@", l)
    if m: refs[m.group(2)] += 1
print("SOUR records defined            :", len(defined))
print("distinct SOUR records referenced:", len(set(refs)))
print("ORPHAN SOUR records (0 pointers) :", len(defined - set(refs)))
print("total pointer lines (n SOUR @..@):", sum(refs.values()))
lv = collections.Counter(l.split(" ",2)[0] for l in lines if re.match(r"^\d+ SOUR @", l))
print("pointer lines by level:", dict(lv))
# dangling pointers?
print("DANGLING pointers (ref w/o record):", sorted(set(refs)-defined))
