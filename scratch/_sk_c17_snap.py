import os, sys, hashlib
SEP = chr(92)
out = sys.argv[1]
roots = ['record', 'dna']
rows = []
for root in roots:
    for dp, dn, fn in os.walk(root):
        dn[:] = sorted(dn)
        for f in sorted(fn):
            p = os.path.join(dp, f)
            st = os.stat(p)
            h = hashlib.md5(open(p, 'rb').read()).hexdigest()
            rows.append("%s %d %.6f %s" % (h, st.st_size, st.st_mtime, p.replace(SEP, '/')))
open(out, 'w', encoding='utf-8', newline='\n').write("\n".join(rows) + "\n")
print("snapped", len(rows), "files ->", out)
