import json, collections, sys
m = json.load(open('record/idmap.json', encoding='utf-8'))
print('next =', m['next'])
ba = m['by_ahn']; bl = m['by_label']
print('by_ahn n =', len(ba), ' by_label n =', len(bl))
allids = list(ba.values()) + list(bl.values())
c = collections.Counter(allids)
print('--- ids used more than once across by_ahn + by_label ---')
for k, v in sorted(c.items()):
    if v > 1:
        print(' ', k, 'count', v,
              'ahn keys', [a for a, i in ba.items() if i == k],
              'label keys', [a for a, i in bl.items() if i == k])
nums = sorted(int(i[1:]) for i in set(allids))
mx = max(nums)
print('max P number =', mx, ' distinct ids =', len(set(allids)))
have = set(nums)
free = [n for n in range(mx + 1) if n not in have and n > 0]
print('unused P numbers below max:', free)
print('by_ahn for 98/99/165/330/331:',
      ba.get('98'), ba.get('99'), ba.get('165'), ba.get('330'), ba.get('331'))
print('by_label caspar:', bl.get('caspar brünner'))
print('by_label anna  :', bl.get('anna brünner, née bäulein'))
print('--- labels mapping to P0195/P0196 ---')
for a, i in bl.items():
    if i in ('P0195', 'P0196', 'P0117', 'P0135', 'P0086'):
        print('  label', repr(a), '->', i)
