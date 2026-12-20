# -*- coding: utf-8 -*-
"""Independent test of assert_privacy() in tools/dna_crosscheck.py.
Prints ONLY booleans/labels. Never prints a real name, email, kit or eKit value."""
import importlib.util, json, sys, os, re
sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"C:\users\derek\hunter-knotts"
spec = importlib.util.spec_from_file_location("dc", os.path.join(ROOT, "tools", "dna_crosscheck.py"))
dc = importlib.util.module_from_spec(spec); spec.loader.exec_module(dc)

def fires(blob, names=()):
    try:
        dc.assert_privacy(blob, must_not_appear=names)
        return False
    except SystemExit as e:
        return True

cases = [
 ("email value in a plain field",      {"leads":[{"moves":"contact me at jane.doe@example.com"}]}, ()),
 ("_ekit= token (profileUrl qs)",      {"leads":[{"moves":"/en/family-finder/x?_ekit=ABC"}]}, ()),
 ("kit number B1234567",               {"leads":[{"moves":"kit B1234567"}]}, ()),
 ("padded base64 (eKit-like)",         {"leads":[{"moves":"QUJDREVGR0hJSktMTU5P=="}]}, ()),
 ("sensitive name in normal field",    {"leads":[{"moves":"the match Zzyzxovic tested"}]}, ("Zzyzxovic",)),
]
print("=== documented branches ===")
for label, blob, names in cases:
    print(f"{'FIRES ' if fires(blob,names) else 'SILENT'}  {label}")

print("\n=== scope holes for the NAME test ===")
holes = [
 ("normalisation (documented hole)",              {"normalisation":["Zzyzxovic <- Zzyzxovich"]}),
 ("surname_join.unrecorded_near_variants_NOT_folded (documented hole)",
      {"surname_join":{"unrecorded_near_variants_NOT_folded":[{"spelling":"Zzyzxovic"}]}}),
 ("surname_join.rule  (POPPED IN CODE, NOT NAMED IN DOCSTRING)",
      {"surname_join":{"rule":["Zzyzxovic is folded to zzyzxovic"]}}),
]
for label, blob in holes:
    print(f"{'FIRES ' if fires(blob,('Zzyzxovic',)) else 'SILENT'}  {label}")

print("\n=== cases the claim's wording implies are covered ===")
more = [
 ("same surname, LOWERCASED (normalised join key)", {"leads":[{"moves":"zzyzxovic"}]}, ("Zzyzxovic",)),
 ("same surname, UPPERCASED (register quotation)",  {"leads":[{"moves":"ZZYZXOVIC"}]}, ("Zzyzxovic",)),
 ("matchResultId value (a FORBIDDEN_FIELD, 7 digits)", {"leads":[{"moves":"matchResultId 1234567"}]}, ()),
 ("ownerResultId value (a FORBIDDEN_FIELD, 7 digits)", {"leads":[{"moves":"ownerResultId 7654321"}]}, ()),
 ("eKit-like base64 with NO padding",               {"leads":[{"moves":"QUJDREVGR0hJSktMTU5PUA"}]}, ()),
 ("profileUrl path with no _ekit query string",     {"leads":[{"moves":"/en/family-finder/matches/jane-doe"}]}, ()),
 ("2-letter surname (len<3 guard)",                 {"leads":[{"moves":"the match Ng tested"}]}, ("Ng",)),
]
for label, blob, names in more:
    print(f"{'FIRES ' if fires(blob,names) else 'SILENT'}  {label}")
