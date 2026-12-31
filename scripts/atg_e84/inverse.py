"""Finite monotone cuts on the offset coordinate of the original odds table."""
import sys,subprocess,concurrent.futures,bisect,re
from pathlib import Path
from cluster import cluster
from relink import link
def invert(r,t):
    out=r/t
    weights=[(i+j,j)for i,j in (map(int,v.split(',')) for v in (r/'micro/fit/paths.csv').read_text().splitlines())]
    cluster(out,t,weights)
    h=out/'Atg83Direct.h'
    s=h.read_text()
    odds=list(map(int,re.findall(r'\d+',re.findall(r'= \{([^}]+)\}',Path('source/Lib/CommonLib/AtgE4Table.inc').read_text())[2])))
    table={}
    def line(cut):
        if cut not in table:
            values=[]
            for q in range(512):
                a=odds[q::512]
                assert a==sorted(a)
                v=bisect.bisect_left(a,cut)-48
                assert -48<=v<=49
                assert all((o<cut)==(j-48<v) for j,o in enumerate(a))
                values.append(v)
            table[cut]='inline constexpr int8_t cut'+str(cut)+'[]={'+','.join(map(str,values))+'};\n'
        return f'cut{cut}[q]'
    def subst(m):
        return '(d < '+line(int(m[1]))+')'
    if 'x' in t:
        s=re.sub(r'AtgE4::odds\[\(48\+d\)\*512\+q\] < (\d+)u',subst,s)
    if 'y' in t:
        # Move prior tests into raw-row space. Use the same clipped offset as the rounded prior.
        for k in [0,1,2,6,9,10,13,15,16]:
            z=s.index(f'int delta83_{k}(')
            j=s.index('\n}',z)
            a=s[z:j]
            a=a.replace('unsigned c,unsigned q)','unsigned c,unsigned q,int shift)')
            a=re.sub(r'\bq < (\d+)u',lambda m:'(shift < '+line(int(m[1]))+')',a)
            s=s[:z]+a+s[j:]
            a1=s.index('static inline unsigned project'+str(k)+'(')
            a2=s.index('\n}',a1)
            s=s[:a1]+s[a1:a2].replace('unsigned q,Pending','unsigned q,int shift,Pending').replace(f'delta83_{k}(p,c,q)',f'delta83_{k}(p,c,raw,shift)')+s[a2:]
            s=s.replace(f'project{k}(p,c,q,primary,pending)',f'project{k}(p,c,q,primary,std::clamp(d+extra,-48,48),pending)')
    s=s.replace('struct Pending',''.join(table.values())+'struct Pending')
    if 'w' in t:
        s=s.replace('  if (p.prevPhase != g+1)\n  {\n    p.run=0;\n    p.external=p.prevPhase;\n    p.preceding=p.lastRow;\n    p.prevPhase=g+1;\n  }','''  const unsigned change=p.prevPhase!=g+1;
  p.run=change?0:p.run;
  p.external=change?p.prevPhase:p.external;
  p.preceding=change?p.lastRow:p.preceding;
  p.prevPhase=g+1;''')
    h.write_text(s)
    return out
def go(root,prev,args,kind):
    def build(t):
        out=invert(root,t)
        if kind=='native':
            link(out,Path('build/vscode-r'),[('BinDecoder.cpp','DecoderLib')])
        else:
            subprocess.run(['g++','-std=gnu++17','-O3','-fPIC','-msse4.1','-I'+str(out),'-Isource/Lib/CommonLib',str(Path(__file__).with_name('trace.cpp')),'-o',str(out/'trace')],check=True)
    with concurrent.futures.ThreadPoolExecutor(4)as ex:list(ex.map(build,args))
    if kind!='native':
        from trees import run
        for t in ['ref',*args,'ref']:run(root,prev,t,5)
if __name__=='__main__':go(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[4:],sys.argv[3])
