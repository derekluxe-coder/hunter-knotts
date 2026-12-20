# -*- coding: utf-8 -*-
"""INDEPENDENT re-measurement of every shape/vocab count in the survey."""
import json, re, collections

d = json.load(open('scratch/_s19/groundtruth.json', encoding='utf-8'))
S = {'opus': [], 'fable': []}
for p in d['pairs']:
    for a in p['answers']:
        S[a['family']].append(a['answer'])


def rep(name, fn, claim=None):
    o = (sum(1 for x in S['opus'] if fn(x)), sum(fn(x) for x in S['opus']))
    f = (sum(1 for x in S['fable'] if fn(x)), sum(fn(x) for x in S['fable']))
    got = 'opus %d/%d fable %d/%d' % (o[0], o[1], f[0], f[1])
    mark = ''
    if claim:
        mark = '  CLAIM ' + claim + ('  <<< MATCH' if claim == got else '  <<< MISMATCH')
    print('%-34s %s%s' % (name, got, mark))


print('--- UNCERTAINTY MARKUP ---')
rep("'[?]' wildcard", lambda x: len(re.findall(r'\[\?\]', x)), 'opus 19/54 fable 12/46')
rep("'[a/b]' alt set", lambda x: len(re.findall(r'\[[^\]]{0,12}?/[^\]]{0,12}?\]', x)), 'opus 2/3 fable 17/30')
rep("'[a|b]' alt set", lambda x: len(re.findall(r'\[[^\]]{0,12}?\|[^\]]{0,12}?\]', x)), 'opus 2/3 fable 5/32')
rep("'[abc]' letters", lambda x: len(re.findall(r'\[[A-Za-z]{1,3}\]', x)), 'opus 28/76 fable 22/75')
rep("'[x?]' trailing-?", lambda x: len(re.findall(r'\[[^\]]{0,10}\?\]', x)), 'opus 21/65 fable 17/66')
rep("'(...)' parenthetical", lambda x: len(re.findall(r'\([^)]+\)', x)), 'opus 16/? fable 15/?')
rep("long [] notes >12 chars", lambda x: len([m for m in re.findall(r'\[([^\]]+)\]', x) if len(m) > 12]), 'opus 18/34 fable 26/51')

print('--- LABELLING / PRESENTATION ---')
rep("markdown **bold**", lambda x: len(re.findall(r'\*\*', x)), 'opus 2/11 fable 0/0')
rep("wrapped in literal quotes", lambda x: 1 if x.strip().startswith('"') and x.strip().endswith('"') else 0, 'opus 2/2 fable 0/0')
rep("Label: value", lambda x: len(re.findall(r'\b[A-Z][a-z]+ ?: ', x)), 'opus 5/? fable 5/?')
rep("value then label (54 Years)", lambda x: len(re.findall(r'\d+ (?:Years|Months|Days)', x)), 'opus 0/? fable 1/?')
rep("'line N:' prefix", lambda x: len(re.findall(r'line \d+\s*[:\-]', x)), 'opus 2/? fable 1/?')
rep("'[N]' row prefix", lambda x: len(re.findall(r'\[\d+\]', x)), 'opus 4/? fable 5/?')

print('--- REFUSAL VOCABULARY (strings containing) ---')
for w in ['unresolvable', 'unresolved', 'illegible', 'unreadable', 'not separable',
          'cut off', 'clipped', 'cropped', 'blank', 'minims']:
    o = sum(1 for x in S['opus'] if w in x.lower())
    f = sum(1 for x in S['fable'] if w in x.lower())
    print('  %-16s opus %d  fable %d' % (w, o, f))

print('--- DITTO / BLANK ---')
rep('ditto as \'"\'', lambda x: x.count('"'), 'opus 10/73 fable 9/73')
rep("ditto as german low quote", lambda x: x.count('„'), 'opus 3/13 fable 3/17')
rep("word 'ditto'", lambda x: len(re.findall(r'ditto', x, re.I)), 'opus 4/6 fable 3/4')
rep("'Do'/'do' ditto", lambda x: len(re.findall(r'\b[Dd]o\b', x)), 'opus 5/9 fable 5/13')

print('--- NUMBER FORMS ---')
rep("decimal comma d,dd", lambda x: len(re.findall(r'\d,\d\d(?!\d)', x)), 'opus 3/7 fable 5/13')
rep("decimal point d.dd", lambda x: len(re.findall(r'\d\.\d\d(?!\d)', x)), 'opus 4/8 fable 5/16')
rep("ledger bar 123|45", lambda x: len(re.findall(r'\d\|\d', x)), 'opus 2/20 fable 0/0')
rep("vulgar 1/2 glyph", lambda x: x.count('½'), 'opus 9/23 fable 8/19')
rep("' 1/2' ascii fraction", lambda x: len(re.findall(r'\d 1/2', x)), 'opus 3/5 fable 7/12')

print('--- ORTHOGRAPHY ---')
rep("long-s ſ", lambda x: x.count('ſ'), 'opus 2/6 fable 3/17')
rep("caret superscript ^", lambda x: x.count('^'), 'opus 3/5 fable 5/21')
