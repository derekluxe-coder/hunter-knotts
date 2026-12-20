import re, html, subprocess, urllib.parse, time

def grab(url, out):
    subprocess.run(["curl","-s","-L","-o",out,url], capture_output=True)
    return open(out, encoding="utf-8", errors="replace").read()

def text(raw):
    raw = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)
    t = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    return re.sub(r"[ \t]+", " ", t)

# 1. the list of legacy indexes -- what is index 4, who compiled it
raw = grab("https://digital.statelib.lib.in.us/legacy/", "scratch/_s22/_verif_legacy_home.html")
t = text(raw)
print("=== LEGACY HOME (len %d) ===" % len(raw))
for line in t.splitlines():
    line = line.strip()
    if line and len(line) > 3:
        print("  ", line[:200])
