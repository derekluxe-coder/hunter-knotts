import json, re, subprocess

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
url = ('https://tile.loc.gov/text-services/word-coordinates-service?segment='
       '/service/ndnp/dlc/batch_dlc_franklin_ver01/data/sn82016187/00211102974/1884121101/0070.xml'
       '&format=alto_xml&full_text=1')
out = 'scratch/_s22/_adv_nt_alto.json'
subprocess.run(['curl', '-s', '-A', UA, '--compressed', url, '-o', out], check=True)

d = json.load(open(out, encoding='utf-8'))
ft = d[list(d.keys())[0]]['full_text']
open('scratch/_s22/_adv_nt_fulltext.txt', 'w', encoding='utf-8').write(ft)
print('chars', len(ft))

for m in re.finditer(r'Huts[oe]n', ft):
    s = max(0, m.start() - 1400)
    e = min(len(ft), m.end() + 400)
    print('=' * 70)
    print('MATCH at', m.start())
    print(ft[s:e])
