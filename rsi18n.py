"""Find t!/tf! invocations in Rust sources, decode their texts, and insert `it:` arms."""
import os, re, sys, json

SKIP_DIRS = {'.git', 'target', 'vendor', 'payload'}
ARMS = {'ja', 'pt', 'zh', 'cs', 'tw', 'ko', 'tr', 'fr', 'de', 'es', 'uk', 'ar', 'pl', 'it'}


def rust_files(root):
    for d, dirs, files in os.walk(root):
        dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS)
        for f in sorted(files):
            if f.endswith('.rs'):
                yield os.path.join(d, f)


def skip_string(s, i):
    """s[i] starts a string literal (", r", r#", b", br"); return index after it, or None."""
    n = len(s)
    j = i
    if s[j] == 'b':
        j += 1
    if j < n and s[j] == 'r':
        k = j + 1
        h = 0
        while k < n and s[k] == '#':
            h += 1
            k += 1
        if k < n and s[k] == '"':
            end = s.find('"' + '#' * h, k + 1)
            return None if end < 0 else end + 1 + h
        return None
    if j < n and s[j] == '"':
        k = j + 1
        while k < n:
            c = s[k]
            if c == '\\':
                k += 2
                continue
            if c == '"':
                return k + 1
            k += 1
    return None


def skip_trivia(s, i):
    """If s[i] starts a comment, string or char literal, return the index after it; else None."""
    n = len(s)
    c = s[i]
    if c == '/' and i + 1 < n:
        if s[i + 1] == '/':
            e = s.find('\n', i)
            return n if e < 0 else e
        if s[i + 1] == '*':
            depth, k = 1, i + 2
            while k < n and depth:
                if s.startswith('/*', k):
                    depth += 1; k += 2
                elif s.startswith('*/', k):
                    depth -= 1; k += 2
                else:
                    k += 1
            return k
    if c == '"':
        return skip_string(s, i)
    if c in 'rb' and (i == 0 or not (s[i - 1].isalnum() or s[i - 1] == '_')):
        m = re.match(r'b?r#*"|b"', s[i:i + 12])
        if m:
            return skip_string(s, i)
    if c == "'":
        m = re.match(r"'(\\x[0-9a-fA-F]{2}|\\u\{[0-9a-fA-F_]+\}|\\.|[^\\'\n])'", s[i:i + 14])
        if m:
            return i + m.end()
    return None


def decode(lit):
    """Value of a Rust string literal (normal or raw). None if not a plain literal."""
    lit = lit.strip()
    m = re.fullmatch(r'r(#*)"(.*)"\1', lit, re.S)
    if m:
        return m.group(2)
    if not (len(lit) >= 2 and lit[0] == '"' and lit[-1] == '"'):
        return None
    body = lit[1:-1]
    out = []
    i = 0
    n = len(body)
    while i < n:
        c = body[i]
        if c != '\\':
            out.append(c); i += 1; continue
        d = body[i + 1]
        if d == 'n': out.append('\n'); i += 2
        elif d == 't': out.append('\t'); i += 2
        elif d == 'r': out.append('\r'); i += 2
        elif d == '0': out.append('\0'); i += 2
        elif d in '\\"\'': out.append(d); i += 2
        elif d == 'x': out.append(chr(int(body[i + 2:i + 4], 16))); i += 4
        elif d == 'u':
            e = body.index('}', i)
            out.append(chr(int(body[i + 3:e].replace('_', ''), 16))); i = e + 1
        elif d == '\n' or d == '\r':
            i += 2
            while i < n and body[i] in ' \t\r\n':
                i += 1
        else:
            return None
    return ''.join(out)


def encode(text):
    out = ['"']
    for c in text:
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\t': out.append('\\t')
        elif c == '\r': out.append('\\r')
        elif c == '\0': out.append('\\0')
        else: out.append(c)
    out.append('"')
    return ''.join(out)


def split_args(s, start):
    """s[start] is just after '('. Returns (list of (a, b) arg spans, index of ')') or None."""
    depth = 0
    i = start
    n = len(s)
    spans = []
    a = start
    while i < n:
        j = skip_trivia(s, i)
        if j is not None:
            i = j
            continue
        c = s[i]
        if c in '([{':
            depth += 1
        elif c in ')]}':
            if depth == 0:
                spans.append((a, i))
                return spans, i
            depth -= 1
        elif c == ',' and depth == 0:
            spans.append((a, i))
            a = i + 1
        i += 1
    return None


CALL = re.compile(r'(?<![A-Za-z0-9_])(tf?)!\s*\(')
NAMED = re.compile(r'\s*([a-z]{2})\s*:(?!:)\s*', re.S)


def calls(src):
    """Yield dicts for each t!/tf! call whose first two arguments are string literals."""
    i = 0
    n = len(src)
    while i < n:
        j = skip_trivia(src, i)
        if j is not None:
            i = j
            continue
        m = CALL.match(src, i)
        if not m:
            i += 1
            continue
        res = split_args(src, m.end())
        if not res:
            i = m.end()
            continue
        spans, close = res
        if spans and src[spans[-1][0]:spans[-1][1]].strip() == '':
            spans = spans[:-1]  # trailing comma
        if len(spans) < 2:
            i = m.end()
            continue
        ru = decode(src[spans[0][0]:spans[0][1]])
        en = decode(src[spans[1][0]:spans[1][1]])
        arms = {}
        aspans = {}
        last = 1
        for k in range(2, len(spans)):
            seg = src[spans[k][0]:spans[k][1]]
            nm = NAMED.match(seg)
            if nm and nm.group(1) in ARMS:
                arms[nm.group(1)] = decode(seg[nm.end():])
                aspans[nm.group(1)] = (spans[k][0] - 1, spans[k][1])
                last = k
            else:
                break
        yield {
            'macro': m.group(1), 'pos': m.start(), 'spans': aspans, 'ru': ru, 'en': en, 'arms': arms,
            'insert': spans[last][1], 'nargs': len(spans) - 1 - last,
            'line': src.count('\n', 0, m.start()) + 1,
            'multiline': '\n' in src[m.start():close],
            'indent_of_last': spans[last][0],
        }
        i = m.end()  # nested calls inside arguments are found too


def scan(root):
    out = []
    for f in rust_files(root):
        src = open(f, encoding='utf-8').read()
        if 't!' not in src and 'tf!' not in src:
            continue
        for c in calls(src):
            c['file'] = os.path.relpath(f, root)
            out.append(c)
    return out


if __name__ == '__main__':
    root = sys.argv[1]
    cs = scan(root)
    lit = [c for c in cs if c['en'] is not None]
    print('calls', len(cs), 'with literal en', len(lit), 'non-literal en', len(cs) - len(lit))
    print('already it', sum('it' in c['arms'] for c in cs))
    uniq = {c['en'] for c in lit}
    print('unique en', len(uniq), 'chars', sum(len(u) for u in uniq))
    for c in cs:
        if c['en'] is None:
            print('NONLIT', c['file'], c['line'])
    json.dump(cs, open(sys.argv[2], 'w'), ensure_ascii=False)
