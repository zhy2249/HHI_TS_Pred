"""Compile alternative but identical predicates. Only use fit events as branch weights."""
from pathlib import Path
import re,sys,csv,subprocess,statistics,concurrent.futures
from entropy import gen,link
root=Path('source/Lib/CommonLib')
here=Path(__file__).resolve().parent
def branch(s):
    if re.fullmatch(r'-?[0-9]+',s):return int(s)
    assert s[0]=='(' and s[-1]==')',s[:110]
    level=0;i=-1
    for k,c in enumerate(s[1:-1],1):
        if c=='(':level+=1
        elif c==')':level-=1
        elif level==0 and s[k:k+3]==' ? ':
            assert i==-1
            i=k
        elif level==0 and s[k:k+3]==' : ' and i>=0:
            return (s[1:i],branch(s[i+3:k]),branch(s[k+3:-1]))
    raise RuntimeError(s[:112])
def code(out,tag,weights=None):
    gen(out,'P' if 'P' in tag else '')
    modes=['Atg82.h','Atg83Direct.h']
    keys=[]
    def part(s,stem):
        group=0
        single=False
        def node(e,level):
            if isinstance(e,int):return str(e),0
            cond,l,r=e
            j=len(keys)
            keys.append((stem,group,i,level,cond))
            a,u=node(l,level+1)
            b,v=node(r,level+1)
            if tag=='fit':
                cond=f'obs84({j},({cond}))'
            elif weights:
                n,y=weights[j]
                p=(y+0.5)/(n+1)
                if 'C' in tag and max(u,v)>0 and max(u,v)<=2 and min(p,1-p)>.21:
                    return f'(({b})+int({cond})*(({a})-({b})))',max(u,v)+1
                if 'F' in tag and max(u,v)>0 and max(u,v)<=3 and min(p,1-p)>.24 and min(u,v)==0:
                    return f'(({b})^((-int({cond}))&(({a})^({b}))))',max(u,v)+1
                if ('D' in tag or 'K' in tag or 'V' in tag or 'L' in tag) and max(u,v)>0 and max(u,v)<=(1 if 'D' in tag else 2 if 'K' in tag else 4) and (min(p,1-p)>.22 or 'L' in tag):
                    return f'(({b})^((-int({cond}))&(({a})^({b}))))',max(u,v)+1
                if 'H' in tag and (p<0.15 or p>0.85) and n>20:
                    cond=f'__builtin_expect(({cond}),{int(p>0.5)})'
                if 'B' in tag and max(u,v)==1 and 0.17<=p<=0.83:
                    return f'((({cond})*({a}))+((!({cond}))*({b})))',2
                if 'M' in tag and max(u,v)==0:
                    return f'({b}+({int(a)-int(b)})*int({cond}))',1
            return '('+cond+' ? '+a+' : '+b+')',1+max(u,v)
        result=[]
        for line in s.splitlines():
            m=re.match(r'(?:static unsigned family|  case |static inline int delta83_)(\d+)',line)
            if m:
                group=int(m[1])
                single='delta83_' in line
            if 'const int extra = (' in line or (single and line.startswith('    return (')):
                active=True; i=0
            elif not line.strip().startswith('('):active=False
            if active:
                k=line.index('(')
                last= -2 if line.endswith(' +') else -1
                assert last==-2 or line.endswith(';'),line[:106]
                tree=branch(line[k:last])
                expr,_=node(tree,0)
                line=line[:k]+expr+line[last:]
                i+=1
            result.append(line)
        return '\n'.join(result)+'\n'
    for f in modes:
        p=out/f
        text=part(p.read_text(),f)
        if 'Z' in tag:
            text=text.replace('return d ? AtgE4::odds[512*(48+d)+row] : row;', 'return AtgE4::odds[512*(48+d)+row];').replace('z?AtgE4::odds[512*(48+std::clamp(z,-48,48))+q]:q;', 'AtgE4::odds[512*(48+std::clamp(z,-48,48))+q];')
        if 'J' in tag:
            text=text.replace('if (p.prevPhase != g+1)','if (p.prevPhase != g+1)')
            text=text.replace('p.external=p.token(0);','p.external=p.prevPhase;').replace('gr(p.external)','p.external')
            text=text.replace('p.miss=x ? 0 : p.miss+1;', 'p.miss=(p.miss+1)&(x-1u);')
        p.write_text(text)
    if tag=='fit':
        p=out/'Atg82.h'
        p.write_text('''#include <cstdio>
inline unsigned count84[5000][2]={};
inline bool obs84(int i,bool b){++count84[i][int(b)];return b;}
'''+p.read_text())
        (out/'hintdump.h').write_text('void dump(){for(unsigned i=0;i<'+str(len(keys))+';++i)fprintf(stderr,"%u,%u\\n",count84[i][0],count84[i][1]);}\n')
        with (out/'nodes.csv').open('w') as fp:csv.writer(fp,lineterminator='\n').writerows(keys)
    return len(keys)

def compile(t,tag):
    out=t/tag
    weights=[(a+b,b) for a,b in (map(int,s.split(',')) for s in (t/'fit/paths.csv').read_text().splitlines())] if tag!='fit' and (t/'fit/paths.csv').exists() else None
    n=code(out,tag,weights)
    args=['-DLABELED=1'] if tag=='fit' else []
    subprocess.run(['g++','-O3','-fPIC','-msse4.1','-std=gnu++17','-I'+str(out),'-I'+str(root),*args,str(here/'trace.cpp'),'-o',str(out/'trace')],check=True)
    print(tag,n,'done')
def run(t,r3,tag,rep=4):
    if tag=='fit':
        a=[s.split()[1] for s in (r3/'fit.txt').read_text().splitlines()]
    else:
        a=['BQMall_s256_q22','PartyScene_s16_q37','Johnny_s64_q27','KristenAndSara_s64_q37']
    z=subprocess.run(['taskset','-c','10',str(t/tag/'trace'),str(rep),'2',*[str(r3/'data'/p) for p in a]],check=True,capture_output=True,text=True)
    if tag=='fit':(t/tag/'paths.csv').write_text(z.stderr)
    else:
        rows=[s.split(',') for s in z.stdout.splitlines()]
        print(tag,rows[0][2],statistics.median(float(x[3]) for x in rows),flush=True)
        assert all(v[2]=='11320149703519563928' for v in rows)
    return z.stdout
if __name__=='__main__':
    t=Path(sys.argv[1]);prior=Path(sys.argv[2]);tags=sys.argv[3:]
    if 'fit' in tags:
        compile(t,'fit');run(t,prior,'fit',1);tags.remove('fit')
    with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(lambda z:compile(t,z),tags))
    for tag in tags:run(t,prior,tag)
