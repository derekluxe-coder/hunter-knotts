import os
T = r"C:\users\derek\hunter-knotts\scratch\_gc_probe"
n = 0
b = 0
for r, d, f in os.walk(T):
    for x in f:
        n += 1
        try:
            b += os.path.getsize(os.path.join(r, x))
        except OSError:
            pass
print(n, "files", round(b / 1e6, 1), "MB")
