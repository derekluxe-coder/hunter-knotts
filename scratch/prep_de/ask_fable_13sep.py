"""Issue the cowork-fable ask for s1q1 with --new-evidence.

certify.py's cmd_ask has no --new-evidence passthrough, so the fable leg is
issued here with the identical command it builds, plus the justification.
The run id is written back into certify_progress.json so `certify.py collect 1`
sees both legs.

The new-evidence text is deliberately free of any name, date or word from the
target region -- it is logged to runs.json and must not become a contamination
channel.
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(ROOT)
steps = json.load(open('scratch/prep_de/certify_steps.json', encoding='utf-8'))
s = steps['1']

NEW_EV = (
    "Re-ask on a materially different image and a different control set, not a "
    "re-roll. (1) TARGET REGION REFRAMED: the earlier ask used [1567,1010,1448,330], "
    "which both readers independently reported as three consecutive entries "
    "spanning both pages; it is now [1840,995,980,285], one entry on the right "
    "page. The question 'the entry' was ambiguous on its face before and is not "
    "now. (2) CONTROL SET REBUILT: the earlier parocho card was a three-line band "
    "-- measured against the PAGE XML, the line above filled 77.5% of the card "
    "versus 50% for the intended word, and the failing answer is traceable "
    "verbatim to one of the intruding lines. It is replaced by a tight "
    "ink-segmented cut of the same word with no headroom (>=98.8% own-line ink). "
    "No reader is being re-run against the same pixels."
)

cmd = [sys.executable, 'tools/reading_engine.py', 'ask',
       '--id', 's1q1',
       '--image', s['frame'],
       '--region', ','.join(str(v) for v in s['region']),
       '--scale', str(s['scale']),
       '--question', s['questions'][0],
       '--script', s['script']]
for c in s['controls'][:2]:
    cmd += ['--control',
            'name=c;image=scratch/mcp_crops/%s.jpg;expect=%s;scale=1'
            % (c['card'], c['expect'])]
cmd += ['--reader', 'cowork-fable', '--new-evidence', NEW_EV]

r = subprocess.run(cmd, capture_output=True, text=True)
print(r.stdout.strip())
if r.stderr.strip():
    print("STDERR:", r.stderr.strip())
if r.returncode != 0:
    sys.exit("fable ask REFUSED (above)")

m = re.search(r'PENDING (\S+)', r.stdout)
if not m:
    sys.exit("no PENDING run reported")
run = m.group(1)

P = 'scratch/prep_de/certify_progress.json'
prog = json.load(open(P, encoding='utf-8'))
prog['1'].setdefault('asks', {}).setdefault('1', {})['runs']['cowork-fable'] = run
json.dump(prog, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print("\nrecorded cowork-fable run:", run)
print("runs now:", json.dumps(prog['1']['asks']['1']['runs'], indent=1))
