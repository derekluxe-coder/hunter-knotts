import json
d = json.load(open('record/persons.json', encoding='utf-8'))
ahns = set()
for p in d:
    a = p.get('ahn')
    if not a:
        continue
    for x in (a if isinstance(a, list) else [a]):
        ahns.add(int(x))
N = len(ahns)
roots = [A for A in sorted(ahns) if (A // 2) not in ahns]
occupied_parent_slots = sum(1 for A in ahns if (A // 2) in ahns)
print('N (occupied ahns) = %d' % N)
print('roots (ahn whose child-ahn floor(A/2) is NOT occupied) = %s' % roots)
print('total parent slots 2N = %d' % (2 * N))
print('parent slots that ARE occupied = %d  (== N-1? %s)' % (occupied_parent_slots, occupied_parent_slots == N - 1))
print('empty = 2N - occupied = %d ; N+1 = %d ; equal? %s'
      % (2 * N - occupied_parent_slots, N + 1, (2 * N - occupied_parent_slots) == N + 1))
# connectivity: walk down from root
reach = set()
stack = list(roots)
while stack:
    x = stack.pop()
    if x in reach:
        continue
    reach.add(x)
    for c in (2 * x, 2 * x + 1):
        if c in ahns:
            stack.append(c)
print('reachable from root(s) = %d of %d -> connected? %s' % (len(reach), N, len(reach) == N))
print('is 1 occupied? %s ; is 128 an empty slot? %s ; 129? %s'
      % (1 in ahns, 128 not in ahns and 64 in ahns, 129 not in ahns and 64 in ahns))
