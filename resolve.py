"""resolve(path, choices): choices[i] is 'both' (main then italian), 'main', 'italian' or a replacement string."""
import re
PAT = re.compile(r'<<<<<<< main\n(.*?)=======\n(.*?)>>>>>>> italian\n', re.S)
def resolve(path, choices):
    s = open(path, encoding='utf-8', newline='').read()
    assert '\r\n' not in s, path
    it = iter(choices); n = 0
    def rep(m):
        nonlocal n; n += 1; c = next(it)
        return {'both': m.group(1) + m.group(2), 'main': m.group(1), 'italian': m.group(2)}.get(c, c)
    s = PAT.sub(rep, s)
    assert n == len(choices), (path, n, len(choices))
    assert '<<<<<<<' not in s and '>>>>>>>' not in s, path
    open(path, 'w', encoding='utf-8', newline='').write(s)
def show(path):
    s = open(path, encoding='utf-8').read()
    for i, m in enumerate(PAT.finditer(s)):
        print(f'--- {path} #{i}\nMAIN:\n{m.group(1)[:900]}ITALIAN:\n{m.group(2)[:900]}')
