"""Add the missing it: arms in the working tree, from the translated tree in /home/claude/old plus EXTRA."""
import sys, re, os, json
sys.path.insert(0, '/home/claude/tools'); import rsi18n, maps
ROOT = '/home/claude/winrust'
EXTRA = json.load(open('/home/claude/tr/extra.json', encoding='utf-8')) if os.path.exists('/home/claude/tr/extra.json') else {}
plain, ctx, multi = maps.build(); plain = {**EXTRA, **plain}
PH = re.compile(r'\{\{|\}\}|\{[^{}]*\}'); ph = lambda s: sorted(m for m in PH.findall(s) if m not in ('{{', '}}'))
n = 0; miss = []
for f in rsi18n.rust_files(ROOT):
    src = open(f, encoding='utf-8', newline='').read()
    if 't!' not in src and 'tf!' not in src: continue
    edits = []
    for c in rsi18n.calls(src):
        en = c['en']
        if en is None or 'it' in c['arms']: continue
        text = None
        if en in multi: text = ctx.get((en, c['arms'].get('fr'))) or ctx.get((en, 'file:' + os.path.basename(f)))
        text = text or plain.get(en)
        if text is None: miss.append((os.path.relpath(f, ROOT), c['line'], en)); continue
        assert ph(en) == ph(text), (f, c['line'], en, text)
        seg = src[c['indent_of_last']:c['insert']]; sep = seg[:len(seg) - len(seg.lstrip())] or ' '
        if '\n' not in sep: sep = ' '
        edits.append((c['insert'], f',{sep}it: {rsi18n.encode(text)}'))
    for pos, ins in sorted(edits, reverse=True): src = src[:pos] + ins + src[pos:]
    if edits: open(f, 'w', encoding='utf-8', newline='').write(src); n += len(edits)
print('filled', n, 'missing', len(miss))
for m in miss: print('  MISS', m)
