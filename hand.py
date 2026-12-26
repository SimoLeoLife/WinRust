"""List the hand edits of the Italian branch: differences from upstream that are not `it:` arms of t!/tf!."""
import sys, subprocess, re, difflib
sys.path.insert(0,'/home/claude/tools'); import rsi18n
def strip_it(src):
    out=src; edits=[]
    for c in rsi18n.calls(src):
        pass
    # remove ", it: <literal>" arms using the scanner's spans
    res=[]; i=0; n=len(src)
    for m in rsi18n.CALL.finditer(src):
        r=rsi18n.split_args(src,m.end())
        if not r: continue
        spans,close=r
        for a,b in spans:
            seg=src[a:b]; nm=rsi18n.NAMED.match(seg)
            if nm and nm.group(1)=='it': edits.append((a-1,b))  # include preceding comma
    for a,b in sorted(set(edits),reverse=True): out=out[:a]+out[b:]
    return out
def norm(s): return [re.sub(r'\s+',' ',l).strip() for l in s.replace('\r','').split('\n')]
def hand(base, tip, tipdir=None):
    files=subprocess.check_output(['git','diff','--name-only',base,tip] if tip!='WORK' else ['git','diff','--name-only',base],text=True).split('\n')
    res={}
    for f in files:
        if not f.endswith('.rs'): continue
        try: a=subprocess.check_output(['git','show',f'{base}:{f}'],stderr=subprocess.DEVNULL).decode()
        except subprocess.CalledProcessError: a=''
        try: b=open(f,encoding='utf-8').read() if tip=='WORK' else subprocess.check_output(['git','show',f'{tip}:{f}'],stderr=subprocess.DEVNULL).decode()
        except Exception: b=''
        x=''.join(strip_it(a).split()); y=''.join(strip_it(b).split())
        if x!=y:
            na=norm(strip_it(a)); nb=norm(strip_it(b))
            d=[l for l in difflib.unified_diff(na,nb,lineterm='',n=0) if l[:1] in '+-' and l[:3] not in ('+++','---')]
            res[f]=d
    return res
if __name__=='__main__':
    r=hand(sys.argv[1],sys.argv[2])
    for f,d in r.items():
        print('##',f,len(d))
        if len(sys.argv)>3:
            for l in d[:int(sys.argv[3])]: print('   ',l[:200])
