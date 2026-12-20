import sys, json
sys.path.insert(0,'tools')
import dna_crosscheck_gedmatch as G

def expect_fail(blob, label):
    try:
        G.assert_privacy_pool(blob)
    except SystemExit as e:
        print("PASS  %-34s -> gate fired: %s" % (label, str(e)[:70]))
        return
    print("FAIL  %-34s -> gate did NOT fire" % label)

u = G.pool_identifier_universe()
print("universe: %d unique name tokens, %d id values, %d gated"
      % (len(u["unique_name_tokens"]), len(u["id_values"]), len(u["id_values_gated"])))

for fn in ("RIC_TREE_6214816_SEARCHES.json", "RIC_PLACEMENT.json",
           "TREE_6214816_20260920.json", "TREE_8014119_20260920.json",
           "RIC_TREE_MORE_SURNAMES.json", "RIC_TREE_HUNTER_LINE.json"):
    leaks = G.filename_leaks(fn)
    ref = G.derived_ref(fn)
    ok = bool(leaks) and "WITHHELD" in ref
    print("%s  %-34s leaks=%d  ref_withholds=%s" % ("PASS" if ok else "FAIL", "<name>", len(leaks), "WITHHELD" in ref))

for fn in ("onetomany_20260919.json", "segments_20260919.csv", "CLUSTERS_SIDETAGGED.json",
           "X_MATCHES_MOTHERSIDE.json", "MANIFEST.md", "dna_crosscheck.py"):
    ok = not G.filename_leaks(fn)
    print("%s  safe name passes through: %-28s -> %s" % ("PASS" if ok else "FAIL", fn, G.derived_ref(fn)[:40]))

# deliberate failures
some_id = sorted(u["id_values_gated"], key=len, reverse=True)[0]
expect_fail({"note": "value %s here" % some_id}, "bare GEDCOM id in output")
expect_fail({"note": "see dna/gedmatch/RIC_PLACEMENT.json"}, "leaky filename in output")
expect_fail({"note": "see dna/gedmatch/TREE_6214816_20260920.json"}, "leaky filename #2")
# and a clean blob must pass
try:
    G.assert_privacy_pool({"note": "see dna/gedmatch/onetomany_20260919.json, 1900 rows"})
    print("PASS  clean blob passes")
except SystemExit as e:
    print("FAIL  clean blob rejected: %s" % e)
