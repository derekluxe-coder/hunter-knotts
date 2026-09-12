# Triage the 397 prepped work-ledger items into:
#   (a) thread-critical for certification
#   (b) duplicate / superseded / dead (empty reads, blank-page re-pays, failed crops, tests)
#   (c) breadth-only
# Reads record/work_ledger.json (read-only), scratch/triage_dump.json, crop manifest.
# Writes scratch/prep_de/triage_draft.json. No record/ writes.
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
dump = json.load(open(os.path.join(ROOT, 'scratch', 'triage_dump.json'), encoding='utf-8'))

# crop manifest: basename -> purpose
mani = {}
with open(os.path.join(ROOT, 'scratch', 'mcp_crops', 'manifest.jsonl'), encoding='utf-8') as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        m = json.loads(line)
        mani[os.path.basename(m.get('file', ''))] = m.get('purpose', '')

# ---- handoff-derived thread frames -------------------------------------
# Cert steps 1-2 (folio frames + their control crops) and make_control targets 3-4
CERT_FRAMES = {
    '216_folio97_1777', '225_folio43_1779',
    '03168_03_0009R',   # C035 couple p.103 (cert step 3)
    '03168_03_0019L',   # Lorenz household (cert step 4)
}
# Two-Kaspars / C035 / Lorenz / Heinlein / W-household frames named in handoff 5,6c-6q
THREAD_FRAMES = {
    # two-Kaspars crucible (E0060)
    '03168_03_0006R', '03168_03_0019R', '03168_03_0021R', '03168_03_0022R',
    '03168_04_0002R', '03168_04_0006R', '03168_04_0006L', '03168_04_0009R',
    '03168_04_0012R',  # Stephanus children, copulirt 1810 Joh. Gg. Stephan (6o)
    '08_0025_folios44-45', '228_folio39_1776',
    '220_death_index_1770-1783', '08_0027_folios48-49', '08_0028_folios50-51',
    '03161_03_0009',   # kurrent27457 read: B-register rows (Lorenz x Kunigunde class)
    # B/C index cells (Kaspar cells, Lorenz, Baeunlein wives) + 0014 Barb. Brunner
    # column + 0024 Werk/Werb 156.157 row - section-2 KWS hits
    '03168_01_0004', '03168_01_0005', '03168_01_0006',
    '03168_01_0014', '03168_01_0024',
    # 6j/6k named index leads (verification round: 0023R Niclaus Brunner,
    # 0026R Kaspar Glueckorf + Baeumlein-cluster wives, 0029R Glueckert/Stinus
    # Kaspar, 02_0001R W index, 02_0002R Anton Kaspar)
    '03168_01_0023R', '03168_01_0026R', '03168_01_0029R',
    '03168_02_0001R', '03168_02_0002R',
    # W-household thread (6p owed #2, section-7 policy; 6q vol-07 p.374)
    '03168_07_0001R',
    # Heinlein/Heinisch census (6m list + 4a/4b) + the Bruenner-lines frame (section 2)
    # NOTE 03161_03_0016/0017 DEMOTED: 4a explicit negative 'no Hein- names'
    # (kept noted in HANDOFF prose; 4b caveat - absence proves nothing)
    '03161_03_0007',
    '03161_03_0018', '03161_03_0019',
    '03168_01_0013', '03168_01_0017', '03168_01_0033R',
    # S/W index rows with thread names (Schnaus x Bruehner; Wohlfart/Werb refs)
    '03168_01_0029L', '03168_01_0035',
    # vol 02 Baeumlein household tables pp.64-82 + Barth Nr.3/4 (ref Nr.4) + Jochim Dauelin
    '03168_02_0007R', '03168_02_0009R', '03168_02_0019R',
    '03168_02_0015', '03168_02_0021', '03168_02_0022', '03168_02_0025',
    '03168_02_0026',
    # round-one parish prep (216/225/228/08_002x/220 staged 10.6d ago for cert path)
    'crop_folio48_top_1777', 'crop_folio45_bottom',
    # Werb x Baeurlein + Haeuringer (04_0007R); vol04 thread pages
    '03168_04_0001R', '03168_04_0007R',
}
# special keys verified unique-content by the adversarial round (not bucketable by frame rules)
SPECIAL_A = {
    'entry_dispute_2x': 'UNIQUE CONTENT in a test artifact: the only read anywhere of "vidua Eva '
                        'Brunlein de Homb[rechtshausen]" - C035 surname at the C035 parish; '
                        're-stage as an evidence crop before any ledger cleanup',
    'p128_agnes_half': 'UNCERTAIN READ, kept on thread: the only Agnes-named artifact; handoff 5 '
                       'step 3b makes a Heinlein daughter Agnes x Bruenner cell decisive for the '
                       'two-Kaspars reading - re-aim the crop, do not bury (doctrine 5)',
}
# whole-volume thread runs: 03168_03 right-page Br-block 0003R-0027R (incl. Nro.20-23)
def is_br_block(stem):
    m = re.match(r'^03168_03_(\d{4})R$', stem)
    return bool(m) and 3 <= int(m.group(1)) <= 27
# vol 02 frames 0013-0026 = Baeumlein/Baendlein household tables pp.64-83
def is_v02_baeumlein(stem):
    m = re.match(r'^03168_02_(\d{4})(R|L|\.jpg)?$', stem)
    return bool(m) and 13 <= int(m.group(1)) <= 26
# variant suffixes that denote the SAME frame as the bare stem (bucket consistency)
def canonical(stem):
    return re.sub(r'_(deathindex7783|deathindex|b1783|kurrent27457|household|baptism_index|index)$', '', stem)

# blank pages machine-verified (do-not-re-pay, 4c/6j/reconcile)
BLANK = {
    '03168_01_0012R', '03168_01_0025L', '03168_03_0018L',
    '03158_01_0001', '03159_01_0001', '03159_01_0004', '03160_11_0001',
    '03161_03_0000', '03168_01_0000',
}
# machine-unreadable, content-bearing -> HUMAN EYES (6p item 3)
HUMAN_EYES = {'03168_01_0009L', '03168_01_0013L'}

TEST_KEYS = {'0009_kurrent27457_test', 'entry_dispute_2x'}

def norm_stem(key):
    s = key
    for suf in ('_titan', '.jpg', '.txt'):
        if s.endswith(suf):
            s = s[:-len(suf)]
    return s

def txt_state(art):
    tot_lines, tot_chars = 0, 0
    for a in art:
        if a.endswith('.txt') and os.path.exists(a):
            t = open(a, encoding='utf-8', errors='replace').read()
            tot_chars += len(t.strip())
            tot_lines += sum(1 for ln in t.splitlines() if ln.strip())
    if tot_chars < 40 or tot_lines <= 1:
        return 'EMPTY', tot_lines
    return ('THIN' if tot_lines < 6 else 'REAL'), tot_lines

# garble-token -> frame (handoff sections 2 + 6b)
GARBLE_FRAME = {
    'FIRJBVHVQGUCLTHOCCMOBELD': '03168_01_0004',
    'UQKGGIYKZKUBSWWKREOLHTHD': '03168_01_0005',
    'YPOZBBLIWDBEBFGYVYLRQUNK': '216_folio97_1777',
    'CQHTMUUSTLFXUGQRVFAAZDGU': '03161_03_0007',
    'OJUYIIQHHDKRWFLGWWFBTRBT': '03168_01_0035',
    'HESMMTQWLOWDKMUOKNDFVRCW': '08_0025_folios44-45',
    'ZHMSGIZBCZNMXCZMKERNKVXZ': '225_folio43_1779',
}

buckets = {'a': [], 'b': [], 'c': []}
# pass 0: which canonical frames have a REAL surviving transcript among reads
real_frames = set()
for o in dump:
    if o['type'] == 'transkribus_read' and o['key'] not in TEST_KEYS:
        st, _ = txt_state(o['art'])
        if st != 'EMPTY':
            real_frames.add(canonical(norm_stem(o['key'])))
for o in dump:
    key, typ, art = o['key'], o['type'], o['art']
    reason = ''
    if typ == 'transkribus_read':
        if key in SPECIAL_A:
            buckets['a'].append((o, SPECIAL_A[key]))
            continue
        if key in TEST_KEYS:
            buckets['b'].append((o, 'duplicate test read (byte-identical primary artifact to the '
                                    'kept real read; zero marginal content; second artifact empty)'))
            continue
        state, nl = txt_state(art)
        stem = canonical(norm_stem(key))
        if state == 'EMPTY':
            if stem in BLANK:
                buckets['b'].append((o, 'EMPTY read of machine-verified BLANK page - do not re-pay'))
            elif stem in HUMAN_EYES:
                buckets['b'].append((o, 'EMPTY read x2 of a CONTENT-BEARING page - machine can never read it; frame goes to HUMAN EYES list'))
            elif stem in real_frames:
                buckets['b'].append((o, 'EMPTY re-read; superseded by the surviving real transcript of the same frame (do not re-pay)'))
            elif stem.startswith('03168_01_0008L'):
                buckets['b'].append((o, 'EMPTY left page (one-live-page spread); E/F right page has a real read in (c) - check E/F completeness there'))
            else:
                buckets['b'].append((o, f'EMPTY machine read ({nl} lines) - dead artifact (shell/strip/blank)'))
            continue
        # real/thin read -> classify by frame
        if stem in CERT_FRAMES:
            bucket, reason = 'a', 'CERTIFICATION PATH (handoff order step or make_control target)'
        elif stem in THREAD_FRAMES:
            bucket, reason = 'a', 'thread-critical (handoff 6c-6q: two-Kaspars/C035/Lorenz/Heinlein/W)'
        elif is_br_block(stem):
            bucket, reason = 'a', 'thread-critical: 03168_03 Br-block right page (Bruenner cluster at table grade)'
        elif is_v02_baeumlein(stem):
            bucket, reason = 'a', 'thread-critical: vol-02 Baeumlein household tables pp.64-83'
        else:
            bucket, reason = 'c', 'breadth-only'
        if stem.startswith('03161_03_0013') or stem.startswith('03161_03_0014'):
            reason += ' [PROMOTE to (a) for C035 children if 1779 marriage certifies: baptisms 1783 = the children window]'
        if stem.startswith('03161_03_0016') or stem.startswith('03161_03_0017'):
            reason += ' [4a explicit negative: no Hein- names on machine read; kept out of (a) but 4b caveat applies - KWS absence proves nothing]'
        if state == 'THIN':
            reason += f' [THIN: {nl} lines - re-aim/re-read before certifying off it]'
        buckets[bucket].append((o, reason))
    elif typ == 'crop':
        base = os.path.basename(art[0]) if art else ''
        purpos = mani.get(base, '')
        # classify crop by its first artifact's manifest purpose + key
        if key == 'matricula:03168_01_0012':
            buckets['b'].append((o, 'SUPERSEDED by corrected 4c: 0012 right half + bottom-left are BLANK/shadow (crops 201739_08/09)'))
            continue
        if key == 'crop_folio48_top_1777':
            buckets['a'].append((o, 'round-one certification prep (folio 48 top, 1777 deaths context)'))
            continue
        frame = GARBLE_FRAME.get(key)
        if frame is None:
            m = re.match(r'^(?:matricula:|tk:)(.+?)(\.jpg)?$', key)
            frame = canonical(norm_stem(m.group(1) if m else key))
        if frame in CERT_FRAMES:
            bucket, reason = 'a', 'certification-path crop'
        elif frame in THREAD_FRAMES or is_br_block(frame):
            bucket, reason = 'a', 'thread crop'
        else:
            bucket, reason = 'c', 'breadth crop'
        if any(s == 0 for s in o['sz']):
            bucket, reason = 'b', 'zero-byte failed crop'
        purpos_short = purpos[:90] if purpos else 'no manifest purpose'
        buckets[bucket].append((o, f'{reason} | {purpos_short}'))
    else:  # german_prep
        buckets['a'].append((o, 'prep_de tooling/purpose bundle (section 1 auth lane + collection intel)'))

out = {k: [{'id': o['id'], 'key': o['key'], 'type': o['type'], 'created': o['created'][:10],
            'why': r} for o, r in v] for k, v in buckets.items()}
json.dump(out, open(os.path.join(ROOT, 'scratch', 'prep_de', 'triage_draft.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
for k in 'abc':
    print(f'--- bucket ({k}): {len(out[k])} items')
for k in 'abc':
    print(f'\n=== ({k}) ===')
    for e in out[k]:
        print(f"  {e['key'][:44]:44s} {e['why'][:86]}")
