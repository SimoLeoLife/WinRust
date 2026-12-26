"""Build en->it maps from the already translated tree (/home/claude/old)."""
import sys, re, json, os, collections
sys.path.insert(0, '/home/claude/tools'); import rsi18n
OLD = '/home/claude/old'
def build():
    plain = collections.defaultdict(collections.Counter); ctx = {}
    for c in rsi18n.scan(OLD):
        it = c['arms'].get('it')
        if c['en'] is None or it is None: continue
        plain[c['en']][it] += 1
        ctx[(c['en'], c['arms'].get('fr'))] = it
        ctx[(c['en'], 'file:' + os.path.basename(c['file']))] = it
    multi = {en for en, cnt in plain.items() if len(cnt) > 1}
    return {en: cnt.most_common(1)[0][0] for en, cnt in plain.items()}, ctx, multi
def tables():
    s = open(OLD + '/common/src/tables.rs', encoding='utf-8').read()
    a = s.index('        Lang::It => match en {'); b = s.index('            _ => return None,', a)
    out = {}
    for ln in s[a:b].split('\n')[1:]:
        lits = re.findall(r'"(?:[^"\\]|\\.)*"', ln)
        if len(lits) == 2: out[rsi18n.decode(lits[0])] = rsi18n.decode(lits[1])
    return out
def catalog():
    s = open(OLD + '/common/src/shortcuts/catalog.rs', encoding='utf-8').read()
    a = s.index('actions! {'); b = s.index('\n}', a); out = {}
    for l in s[a:b].split('\n'):
        if l.rstrip().endswith('");'):
            lits = re.findall(r'"(?:[^"\\]|\\.)*"', l[l.rindex('("'):])
            out[rsi18n.decode(lits[1])] = rsi18n.decode(lits[-1])
    return out
if __name__ == '__main__':
    p, c, m = build(); t = tables(); k = catalog()
    print('plain', len(p), 'ctx', len(c), 'multi', len(m), 'tables', len(t), 'catalog', len(k))
    json.dump({'plain': p, 'tables': t, 'catalog': k}, open('/home/claude/work_maps.json', 'w'), ensure_ascii=False)
    nt = json.load(open('/home/claude/work_tables.json'))['keys']
    print('NEW table keys:', [x for x in nt if x not in t])
    s = open('/home/claude/winrust/common/src/shortcuts/catalog.rs', encoding='utf-8').read()
    a = s.index('actions! {'); b = s.index('\n}', a); rows = [l for l in s[a:b].split('\n') if l.rstrip().endswith('");')]
    ens = [rsi18n.decode(re.findall(r'"(?:[^"\\]|\\.)*"', l[l.rindex('("'):])[1]) for l in rows]
    print('catalog rows', len(rows), 'NEW catalog:', [e for e in ens if e not in k])
