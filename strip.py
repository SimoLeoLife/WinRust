"""strip_it(text): the Rust source with every `, it: "..."` arm of t!/tf! removed."""
import sys
sys.path.insert(0, '/home/claude/tools'); import rsi18n
def strip_it(src):
    cuts = [c['spans']['it'] for c in rsi18n.calls(src) if 'it' in c['spans']]
    for a, b in sorted(cuts, reverse=True):
        assert src[a] == ',', src[a-20:b]
        b = a + len(src[a:b].rstrip())
        src = src[:a] + src[b:]
    return src
