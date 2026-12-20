import re, os
p=r"C:\users\derek\hunter-knotts\record\hunter-knotts.ged"
vals=[l[len("2 FILE "):].rstrip("\n") for l in open(p,encoding="utf-8") if l.startswith("2 FILE ")]
print("total 2 FILE lines:", len(vals))
ext=re.compile(r"\.(jpe?g|png|tiff?|gif|pdf|bmp)$", re.I)
withext=[v for v in vals if ext.search(v)]
noext=[v for v in vals if not ext.search(v)]
print("FORM 100%% derivable from the FILE value itself: %d (%.1f%%)" % (len(withext), 100*len(withext)/len(vals)))
print("not a filename at all (FORM would be fabricated): %d" % len(noext))
print()
print("--- the %d non-file FILE values ---" % len(noext))
for v in sorted(noext): print("   ", v)
print()
# does the media actually ship anywhere in the repo?
root=r"C:\users\derek\hunter-knotts"
hits=0
for d in ["media","out/media","deploy/main/media","deploy/share/media","record/media"]:
    fp=os.path.join(root,d)
    print("media dir %-28s exists=%s" % (d, os.path.isdir(fp)))
