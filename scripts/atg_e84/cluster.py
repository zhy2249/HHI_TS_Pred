"""Code generation with one F routine per family, preserving all rounding boundaries."""
from pathlib import Path
import sys,re,concurrent.futures,subprocess
from relink import link
from trees import code
src=Path('source/Lib/CommonLib')
def cluster(out,tag,weights):
    code(out,tag,weights)
    x=(out/'Atg82.h').read_text()
    h=(out/'Atg83Direct.h').read_text()
    d=h.index('inline unsigned decision(')
    prefix=h[:d]
    state=h[d:h.index('  if(c == 1223',d)]
    tail=h[h.index('inline unsigned row83',d):]
    calls=[]
    cases=''
    for k in range(20):
        if k in (6,10,12,13,16):
            body=x[x.index(f'static unsigned family{k}('):]
            body=body[body.index('{')+1:body.index('\n}')]
        else:
            p=h.index(f'  case {k}: {{',d)
            body=h[h.index('{',p)+1:h.index('\n  }',p)]
        i=body.index('    return ') if '    return ' in body else body.index('  return ')
        rv=body[body.index('return ',i)+7:].strip().removesuffix(';')
        if rv.startswith('project'):rv=rv.split('p,c,q,',1)[1].removesuffix(',pending)')
        assert rv.startswith('AtgE4::odds[') and rv.endswith(']'),rv
        if k==14:rv='(c==1223 && a.mask==8) ? 0 : '+rv
        body=body[:i]+"  const unsigned primary="+rv+";\n"
        if k in (0,1,2,6,9,10,12,13,14,15,16):body+=f'  return project{k}(p,c,q,primary,pending);'
        else:body+='  return primary;'
        at='__attribute__((noinline))' if 'n' in tag else 'inline'
        cases+=f'''static {at} unsigned f{k}(State &p, unsigned c, unsigned q,Pending &pending)
{{
  [[maybe_unused]] constexpr unsigned g={k};{body}
}}
'''
        calls.append(f'  case {k}: return f{k}(p,c,q,pending);')
    if 'f' in tag:
        cases=re.sub(r'^static [^\n]+ f(\d+)\(.*?\n\{',r'  case \1: {',cases,flags=re.M)
        cases=re.sub(r'  \[\[maybe_unused\]\] constexpr unsigned g=\d+;',r'',cases)
        calls=[cases]
        cases=''
    prefix=prefix.replace('if (p.mode==6) return 0;', 'if (__builtin_expect(p.mode==6,0)) return 0;')
    if 'i' in tag:prefix=prefix.replace('static inline int delta','static inline __attribute__((always_inline)) int delta')
    h=prefix+cases+state+'  switch (g) {\n'+'\n'.join(calls)+'\n  default: return q;\n  }\n}\n'+tail
    h=re.sub(r'uint16_t\(q>>3\) <= (\d+)',lambda m:'q < '+str((int(m[1])+1)*8)+'u',h)
    if 'u' in tag:
        # Exchange an odds threshold for an exact inverse cut depending on the small offset.
        odds=list(map(int,re.findall(r'\d+',re.findall(r'= \{([^}]+)\}',(src/'AtgE4Table.inc').read_text())[2])))
        import bisect
        tables={}
        def inv(m):
            k=int(m[1])
            data=[]
            for shift in range(97):
                row=odds[shift*512:shift*512+512]
                assert sorted(row)==row
                data.append(bisect.bisect_left(row,k))
            tables[k]='static constexpr uint16_t inverse'+str(k)+'[]={'+','.join(map(str,data))+'};\n'
            return 'q < inverse'+str(k)+'[48+d]'
        h=re.sub(r'AtgE4::odds\[\(48\+d\)\*512\+q\] < (\d+)u',inv,h)
        h=h.replace('struct Pending',''.join(tables.values())+'struct Pending')
    if 'm' in tag:
        h=h.replace('uint16_t(bucket(std::min(a.bpos,a.rpos))) <= 1','std::min(a.bpos,a.rpos) <= 1')
        h=re.sub(r'uint16_t\(delta\(([^,]+),([^)]+)\)\) <= (\d+)',lambda m:f'((!{m[1]})|(!{m[2]})|(uint16_t(8u+{m[1]}-{m[2]})<={m[3]}))',h)
    (out/'Atg83Direct.h').write_text(h)
    s=(out/'BinDecoder.cpp').read_text()
    if 'R' in tag:
        s=s.replace('probModel.getRenormBitsLPS(lps) & mask','unsigned(__builtin_clz(lps|4)-23) & mask')
    (out/'BinDecoder.cpp').write_text(s)

def micro(r,a,tags,kind):
    weights=[(i+j,j)for i,j in (map(int,v.split(',')) for v in (r/'micro/fit/paths.csv').read_text().splitlines())]
    def build(t):
        out=r/t
        if t!='ref':cluster(out,t,weights)
        else:code(out,'ref',weights)
        if kind=='native':link(out,Path('build/vscode-r'),[('BinDecoder.cpp','DecoderLib')])
        else:
            subprocess.run(['g++','-O3','-msse4.1','-std=gnu++17','-fPIC','-I'+str(out),'-I'+str(src),str(Path(__file__).with_name('trace.cpp')),'-o',str(out/'trace')],check=True)
    with concurrent.futures.ThreadPoolExecutor(4)as ex:list(ex.map(build,tags))
    if kind!='native':
        from trees import run
        for t in tags:run(r,a,t,5)
if __name__=='__main__':
    path,prior,kind,*tags=sys.argv[1:]
    micro(Path(path),Path(prior),tags,kind)
