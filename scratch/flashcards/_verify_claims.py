import os, sys
WS = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(WS, "tools"))
import reading_engine as RE
checks = [
    ("_agrees('f???t','Head')", RE._agrees("f???t", "Head"), True),
    ("_agrees('Witness','Witnesses')", RE._agrees("Witness", "Witnesses"), True),
    ("_agrees('Clerks','Clerk')", RE._agrees("Clerks", "Clerk"), True),
    ("_agrees('Ba','Balance')", RE._agrees("Ba", "Balance"), True),
    ("_agrees('Cr','Credits')", RE._agrees("Cr", "Credits"), True),
    ("_agrees('Go','God')", RE._agrees("Go", "God"), True),
    ("_agrees('18','16')  digits exact", RE._agrees("18", "16"), False),
    ("_agrees('48','48-77') digits exact", RE._agrees("48", "48-77"), False),
    ("_norm('48-77').isdigit()", RE._norm("48-77").isdigit(), True),
    ("_norm('f???t')", RE._norm("f???t"), "ft"),
]
bad = 0
for name, got, want in checks:
    ok = got == want
    bad += not ok
    print(("PASS " if ok else "FAIL ") + f"{name} -> {got!r} (expected {want!r})")
print("failures:", bad)
sys.exit(1 if bad else 0)
