import os, glob, json
S = os.sep
def norm(p): return p.replace(S, '/')
paths = ['record/readings.json', 'record/conflicts.json', 'record/sources.json', 'integrity.py', 'NEXT_SESSION.md',
         '.claude/session-reports/61a66725-365a-4705-a406-ce1559f21c3d.txt',
         'scratch/vision_test/engine/runs.json', 'scratch/vision_test/engine/reliability.json']
for base in ('deploy/main/', 'deploy/share/', 'snap/main/'):
    paths += [base + 'media/396_Mechenried_marriages_pp105-106_1813-1814_frame07_0027.jpg', base + 'mediacat/396_t.jpg']
runs = []
for f in ('runs_staged_idx.json', 'runs_staged_mr.json', 'runs_staged_mr2.json'):
    runs += [s['run_id'] for s in json.load(open('scratch/_s0930c/' + f))]
assert len(runs) == 32 and len(set(runs)) == 32
for r in runs:
    d = 'scratch/vision_test/engine/' + r
    paths += sorted(norm(p) for p in glob.glob(d + '/*') if os.path.isfile(p))
    if os.path.exists(d + '_key.json'):
        paths.append(d + '_key.json')
for p in sorted(glob.glob('scratch/_s0930c/**/*', recursive=True)):
    p = norm(p)
    if os.path.isfile(p) and not (p.startswith('scratch/_s0930c/frames/') and p.endswith('.jpg')) and '__pycache__' not in p:
        paths.append(p)
missing = [p for p in paths if not os.path.exists(p)]
print('paths', len(paths), 'missing', missing)
open('scratch/_s0930c/commit_paths.txt', 'w').write('\n'.join(paths) + '\n')
