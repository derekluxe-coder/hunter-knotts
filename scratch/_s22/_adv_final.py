import re, html, os, hashlib

root = r"C:\users\derek\hunter-knotts"
loc = os.path.join(root, "scratch", "_s22", "inobits", "INN19000210_p20_text.plain.txt")
liv = os.path.join(root, "scratch", "_s22", "_adv_live_text.html")

b = open(loc, "rb").read()
print("LOCAL FILE:", loc)
print("  exists=True bytes=%d" % len(b))
try:
    s = b.decode("utf-8")
    print("  DECODES as UTF-8: True")
except UnicodeDecodeError as e:
    s = b.decode("utf-8", "replace")
    print("  DECODES as UTF-8: False ->", e)
print("  lines=%d  chars=%d  sha1=%s" % (s.count("\n") + 1, len(s), hashlib.sha1(b).hexdigest()))

t = re.sub(r"(?is)<script.*?</script>", " ", open(liv, encoding="utf-8", errors="replace").read())
t = re.sub(r"(?is)<style.*?</style>", " ", t)
t = re.sub(r"(?s)<[^>]+>", " ", t)
t = html.unescape(t)

norm = lambda x: re.sub(r"\s+", " ", x).strip()
key = "New encampment# I. O. O. F. are proposed for Gilman, Delaware county; New Richmond. Montgomery county, and Rochester, Full on county."

print()
print("KEY SENTENCE present in LIVE fetch :", key in norm(t))
print("KEY SENTENCE present in LOCAL file :", key in norm(s))
print()
print("VERBATIM AS I READ IT (raw OCR, live fetch):")
i = norm(t).find("New encampment")
print("  " + norm(t)[i:i + 150])
