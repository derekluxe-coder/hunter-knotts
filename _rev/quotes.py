import json, sys
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open(r'C:/Users/derek/hunter-knotts/scratch/_s0930c/preview_entries.json', encoding='utf-8'))
blob = {}
for cid, u in d['conflict_updates'].items():
    blob[cid] = u['text']
for k, v in d['sources'].items():
    for f in ('transcription', 'verified_against_image', 'caption_append'):
        blob[k[:9] + '.' + f] = v[f]
for r in d['readings']:
    blob[r['reading_id'] + '.note'] = r['note']
    blob[r['reading_id'] + '.text_read'] = r['text_read']
    for kk, vv in (r.get('exhausted') or {}).items():
        blob[r['reading_id'] + '.' + kk] = vv
qs = [
    "ENTRY 8, the last on the spread",
    "NOT asked: entries 1 and 3 to 7",
    "the other six entries of this spread (unread)",
    "ENTRY 8, THE LAST ON THE SPREAD",
    "the given name not at all",
    "same husband's name, same maiden-surname shape, same page, eight months apart",
    "Jacob Brünner's own marriage entry is read",
    "then 82 and 83 were first cousins",
    "THE PARENTS' MARRIAGE IS DATED BY THE REGISTER - 6 July 1814",
    "is therefore 6 July 1814 at the register",
    "the same parents the family book gives its lower Hausmutter",
    "The mother's surname in 1814 is Schmit[t?]",
    "STEP (i), the lower household is this couple",
    "agree on the groom's names",
    "the register's year resolves the family book's 181[4/6] as 1814",
    "THE REGISTER GIVES ONE OF THE KASPAR HOUSEHOLD'S CHILDREN - AND HER PARENTS - THE SURNAME BRÜNNER",
    "a second writing - in a register, not the compiled book - of the Caspar household's wife as Anna, née Bä?nlein",
    "the register resolves the family book's year 181[3/2/0/9] as 1813",
    "'Margaretha [v/n]. Glück[e]r[t]' (MR396-b-par)",
    "Margaretha Glück[e]r[t]",
    "Marg. Gl[ü/ö/u]cker[t/d])",
    "opus Bru[n/ck]ner",
    "date 'd 23 Nov[./:] 1813 / ſin[e/c] diſp.' (MR396-e2-date)",
    "'Bauern- / tochter / in Hum- / prechtshau[ſ/ß/s/e]n' (MR396-e2-b-a)",
    "Registrar's eye, not a read: another entry on this spread appears to carry, in the same column, a dispensation clause naming a degree of consanguinity",
    "Blum Andreas cum Eva Christina (written with an X-form abbreviation)",
    "{opus: ending unread | fable: Schi[e?]r[n/m?]}",
    "utrum cum d[unread]",
    "below the year heading 18[1/4]4",
    "with the index's firm 1814, the year is 1814",
    "a burial of a Caspar Brünner or an Anna Brünner between Nov 1813 and July 1814",
    "whether this Nicolaus is the shepherd of 1777 or a younger man of the same name",
    "(and never before: N010 used this page only to look for a Caspar)",
    "The chart's ahn 330/331 are Kaspar Brüner and Anna Bäuleinin",
    "unchanged from update_30sep, less the marriage entry now read",
    "entry 8's parents' cell ends 'pp. mm.'",
    "Caſpar / Brünner et / Anna n. Bä[nn/nu/um], / lein",
    "it calls her parents Caſpar BRÜNNER",
    "READ 30 Sep 2026 (session 61a66725): see the transcription and readings MR396-*.",
    "Caspar, et, Anna and n. agreed without a hedge",
    "testes 'Johann Schmitt incola / in H[u/a]mpr[e/a]chtsh[cut]",
    "Soluta column 'ſo[l/b][u/e]t.'",
    "Buhl[h/k]eller Johann cum Anna Schmi[tt/dt] | 11[1/2/7] | 1819",
]
for q in qs:
    where = [k for k, t in blob.items() if q in t]
    print(('OK  ' if where else 'MISS') + ' | ' + q[:70] + ' | ' + ', '.join(where))
