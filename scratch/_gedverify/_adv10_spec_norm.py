import re

t = open("scratch/_gedverify/_spec551.txt", encoding="utf-8").read()

print("=== how often does the ENTIRE 5.5.1 spec mention truncation? ===")
hits = [m.start() for m in re.finditer(r"truncat", t, re.I)]
print("occurrences of 'truncat*' in the whole spec:", len(hits))

print()
print("=== every 'must not exceed' / 'maximum' length rule in the spec ===")
for m in re.finditer(r"must not exceed", t, re.I):
    print("  ...", t[max(0, m.start() - 190):m.end() + 90].replace("\n", " "))

print()
print("=== FORM cardinality: MULTIMEDIA_LINK grammar, spec p.37 ===")
pages = re.split(r"<<<PDFPAGE (\d+)>>>\n", t)
pg = {int(pages[i]): pages[i + 1] for i in range(1, len(pages), 2)}
p37 = pg[37]
i = p37.find("MULTIMEDIA_LINK")
print(p37[i:i + 420])

print()
print("=== does the .ged supply the required FORM under FILE? ===")
lines = [l.rstrip("\r") for l in open("record/hunter-knotts.ged", encoding="utf-8").read().split("\n")]
objе = 0
n_obje = sum(1 for l in lines if l == "1 OBJE")
n_file = sum(1 for l in lines if l.startswith("2 FILE "))
n_form3 = sum(1 for l in lines if l.startswith("3 FORM"))
n_form2 = sum(1 for l in lines if l.startswith("2 FORM"))
print("'1 OBJE' blocks      :", n_obje)
print("'2 FILE' lines       :", n_file)
print("'3 FORM' (req. {1:1} under FILE):", n_form3)
print("'2 FORM' lines       :", n_form2)
for i, l in enumerate(lines, 1):
    if l.startswith("2 FORM") or l.startswith("3 FORM"):
        print("   FORM found at line", i, repr(l), "| prev:", repr(lines[i - 2]))
