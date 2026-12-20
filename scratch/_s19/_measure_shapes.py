"""Measure, per reader family, the literal formatting conventions in the
cross-family answer strings. Everything printed here is a count over the 83
cross-family round-pairs built by _build_pairs.py."""
import json, re, collections, statistics, importlib.util, sys

spec = importlib.util.spec_from_file_location('bp', 'scratch/_s19/_build_pairs.py')
bp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bp)
entries = bp.build()

PATS = {
    "pipe delim ' | '":        r' \| ',
    "semicolon delim '; '":    r'; ',
    "slash delim ' / '":       r' / ',
    "em/en-dash delim ' - '":  r' [-–—] ',
    "comma delim ', '":        r', ',
    "bracket wildcard '[?]'":  r'\[\?\]',
    "bracket alt '[a/b]'":     r'\[[^\]]+/[^\]]+\]',
    "bracket alt '[a|b]'":     r'\[[^\]]+\|[^\]]+\]',
    "bracket assert '[abc]'":  r'\[[A-Za-z0-9.,À-ɏ]{1,12}\]',
    "trailing-? '[x?]'":       r'\[[^\]]*\?\]',
    "paren caveat '(...)'":    r'\([^)]{4,}\)',
    "square note '[...]' long": r'\[[^\]]{13,}\]',
    "markdown bold '**'":      r'\*\*',
    "long-s 'ſ'":              r'ſ',
    "superscript caret '^d'":  r'\^',
    "label+colon 'Xxx:'":      r'\b[A-Z][a-z]+:',
    "decimal comma '123,45'":  r'\d,\d\d\b',
    "decimal point '123.45'":  r'\d\.\d\d\b',
    "money col '123|45'":      r'\d\|\d\d',
    "vulgar frac ½¾":       r'[½¾¼]',
    "ascii frac '1/2'":        r'\b\d/\d\b',
    "ditto '\"'":              r'"',
    "ditto '„' (Ger.)":        r'„',
    "ditto word 'ditto'":      r'ditto',
    "'Do'/'do' ditto":         r'\bDo\b',
}
UNRES = ['unresolvable', 'unresolved', 'illegible', 'unreadable', 'not separable',
         'cut off', 'clipped', 'cropped', 'blank', 'dont know', "don't know",
         'no FINAL', 'minims']

fam_strings = collections.defaultdict(list)
for e in entries:
    for a in e['answers']:
        fam_strings[a['family']].append(a['answer'])

print('cross-family round-pairs:', len(entries),
      ' answer strings: opus=%d fable=%d' % (len(fam_strings['opus']), len(fam_strings['fable'])))
print()
print('%-28s %14s %14s' % ('pattern', 'opus (str/ hits)', 'fable (str/hits)'))
for name, pat in PATS.items():
    row = []
    for f in ('opus', 'fable'):
        ss = fam_strings[f]
        nstr = sum(1 for s in ss if re.search(pat, s))
        nhit = sum(len(re.findall(pat, s)) for s in ss)
        row.append('%3d /%5d' % (nstr, nhit))
    print('%-28s %14s %14s' % (name, row[0], row[1]))

print()
print('%-28s %14s %14s' % ('unresolved vocabulary', 'opus', 'fable'))
for w in UNRES:
    row = ['%3d' % sum(1 for s in fam_strings[f] if w.lower() in s.lower())
           for f in ('opus', 'fable')]
    print('%-28s %14s %14s' % (repr(w), row[0], row[1]))

print()
for f in ('opus', 'fable'):
    L = sorted(len(s) for s in fam_strings[f])
    print('%s answer length chars: min=%d median=%d mean=%.0f p90=%d max=%d'
          % (f, L[0], statistics.median(L), statistics.mean(L), L[int(.9 * len(L))], L[-1]))

print()
print('newline chars in any answer:', sum(s.count('\n') for f in fam_strings for s in fam_strings[f]))
print('answers wrapped in literal double quotes:',
      {f: sum(1 for s in fam_strings[f] if s.startswith('"') and s.endswith('"')) for f in fam_strings})
print('byte-identical cross-family pairs:',
      sum(1 for e in entries if len({a['answer'] for a in e['answers']}) == 1))
print('identical after casefold+ws+punct squash:', sum(
    1 for e in entries
    if len({re.sub(r'[^a-z0-9]', '', a['answer'].lower()) for a in e['answers']}) == 1))
