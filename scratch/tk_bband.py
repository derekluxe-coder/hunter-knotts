import sys as _sys
_sys.exit("RETIRED 14 Sep 2026: this script used the synchronous Transkribus path (no ink-profile check, no journal, no credit cap) - never-rule 8. Use: python tools/tk_broker.py submit <image> [--model N]; results collect via tk_broker.py collect.")
import sys, json, time, re
sys.path.insert(0, 'scratch'); sys.path.insert(0, 'tools')
import tk_pipeline as tk

OUT = 'scratch/tk_results'
for fr in ['03168_01_0004', '03168_01_0005', '03168_01_0006', '03168_01_0007']:
    xml_path = f'{OUT}/{fr}.page.xml'
    try:
        xml, lines = tk.read_image(f'scratch/matricula/{fr}.jpg', title=fr)
        open(xml_path, 'w', encoding='utf-8').write(xml)
        open(f'{OUT}/{fr}.txt', 'w', encoding='utf-8').write("\n".join(lines))
        hits = [l for l in lines if re.search(r'bru', l, re.I)]
        print(fr, 'HTR done,', len(lines), 'lines; brun lines:', hits[:6])
    except Exception as e:
        print(fr, 'FAILED', repr(e)[:160])
