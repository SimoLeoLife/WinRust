import sys, re, json
sys.path.insert(0, '/home/claude/tools'); import rsi18n
cs = rsi18n.scan('/home/claude/winrust')
PH = re.compile(r'\{\{|\}\}|\{([^{}]*)\}')
out = ['#![allow(unused, clippy::all)]', 'use std::fmt;', 'struct D;',
       'impl fmt::Display for D { fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result { f.pad("x") } }',
       'impl fmt::Debug for D { fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result { f.pad("x") } }',
       'impl fmt::UpperHex for D { fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result { f.pad("x") } }',
       'impl fmt::LowerHex for D { fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result { f.pad("x") } }',
       'fn main() {']
n = 0
for c in cs:
    it = c['arms'].get('it')
    if it is None: continue
    if c['macro'] == 't':
        out.append(f'    let _: &str = {rsi18n.encode(it)};')
        continue
    def need(s):
        pos, names, implicit = 0, set(), 0
        for m in PH.finditer(s):
            if m.group(1) is None: continue
            arg = m.group(1).split(':')[0].strip()
            if arg == '': implicit += 1
            elif arg.isdigit(): pos = max(pos, int(arg) + 1)
            else: names.add(arg)
            for w in re.findall(r'([A-Za-z_]\w*|\d+)\$', m.group(1).split(':', 1)[1] if ':' in m.group(1) else ''):
                (names.add(w) if not w.isdigit() else None)
        return max(pos, implicit), names
    pe, ne = need(c['en']); pi, ni = need(it)
    assert (pe, ne) == (pi, ni), (c['file'], c['line'], c['en'], it)
    assert pe == c['nargs'] or ne, (c['file'], c['line'], pe, c['nargs'])
    lets = ''.join(f'let {x} = D; ' for x in sorted(ni))
    args = ''.join(', D' for _ in range(pi))
    out.append(f'    {{ {lets}let _ = format!({rsi18n.encode(it)}{args}); let _ = format!({rsi18n.encode(c["en"])}{args}); }}')
    n += 1
out.append('}')
open('/home/claude/harness/main.rs', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('tf templates', n)
