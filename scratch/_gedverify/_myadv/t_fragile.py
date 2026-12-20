import io, os, traceback
import gedcom

D = r"C:\users\derek\hunter-knotts\scratch\_gedverify\_myadv"
HDR = ("0 HEAD\n1 SOUR T\n1 GEDC\n2 VERS 5.5.1\n2 FORM LINEAGE-LINKED\n"
       "1 CHAR UTF-8\n1 SUBM @S1@\n0 @S1@ SUBM\n1 NAME T\n")


def trial(label, nameval):
    p = os.path.join(D, "_frag.ged")
    io.open(p, "w", encoding="utf-8", newline="\n").write(
        HDR + "0 @I1@ INDI\n1 NAME %s\n1 SEX M\n0 TRLR\n" % nameval)
    try:
        g = gedcom.parse(p)
        ind = list(g.individuals)[0]
        print("  %-34s -> %r" % (label, ind.name))
    except Exception as e:
        print("  %-34s -> RAISED %s: %s" % (label, type(e).__name__, e))


print("gedcompy 0.2.9 on SPEC-LEGAL NAME_PERSONAL forms (ged551 line 2605-2609):")
trial("'John /Smith/'  (form 3)", "John /Smith/")
trial("'/Smith/'       (form 2)", "/Smith/")
trial("'John'          (form 1)", "John")
trial("'/Smith/ John'  (form 4)", "/Smith/ John")
trial("'John /Smith/ Jr' (form 5)", "John /Smith/ Jr")
print("and on the file's actual line 953 value:")
trial("'[G/H]ilbert /Kilgore/'", "[G/H]ilbert /Kilgore/")
