import json, collections
d = json.load(open('scratch/flashcards/deck.json'))
cards, dr = d['cards'], d['dropped_cards']
FAM = ('cowork-opus', 'cowork-fable')

print('TWO_FAMILIES =', FAM)
print('totals: shipped=%d dropped=%d sum=%d  deck says distinct=%d' % (
    len(cards), len(dr), len(cards) + len(dr),
    d['counts']['distinct_english_cards_after_dedup']))
print()

# --- the 57 bar, recomputed from the reads themselves ---
ok = 0
for r in cards:
    fams = set(r['reads']) & set(FAM)
    allex = all(rd['exact'] for f in fams for rd in r['reads'][f])
    if len(fams) == 2 and allex:
        ok += 1
print('shipped cards with BOTH families and every family read exact:', ok, '/', len(cards))
print()

# --- split the 8 by how many families actually read them ---
byn = collections.Counter()
for r in dr:
    if 'both families' not in r['reason']:
        continue
    nfam = len(set(r['readers']) & set(FAM))
    byn[nfam] += 1
print('drops on the two-family rule, by NUMBER OF FAMILIES THAT READ THEM:')
for n in sorted(byn):
    print('   read by %d of the two families : %d card(s)' % (n, byn[n]))
print()
print('reader labels on those drops:',
      sorted({x for r in dr if 'both families' in r['reason'] for x in r['readers']}))
print('is "claude-opus" one of TWO_FAMILIES?', 'claude-opus' in FAM)
print()
print('drops with reason "not EXACT on every family read":',
      sum(1 for r in dr if r['reason'] == 'not EXACT on every family read'))
