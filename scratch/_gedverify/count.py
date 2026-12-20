T1 = set('P0194 P0010 P0060 P0077 P0115 P0155 P0156 P0160 P0164 P0127 P0096 P0170 P0166 P0167 P0168 P0044 P0045 P0175 P0176 P0193 P0196'.split())
T2 = set('P0140 P0142 P0143 P0144 P0152 P0154 P0157 P0163 P0135'.split())
T3 = set('P0021 P0035 P0050 P0057 P0079 P0082 P0083 P0148 P0181 P0182 P0191'.split())
print('T1 wrong surname token        :', len(T1))
print('T2 nee-comma, given corrupted :', len(T2), 'overlap T1:', T1 & T2)
print('T3 given slot polluted        :', len(T3), 'overlap T1|T2:', (T1 | T2) & T3)
print('UNION                         :', len(T1 | T2 | T3), 'of 163 non-living')
import json
pj = json.load(open('record/persons_joined.json', encoding='utf-8'))
ids = {p['id'] for p in pj}
print('all ids exist:', (T1 | T2 | T3) <= ids)
print('clean names                   :', 163 - len(T1 | T2 | T3))
