"""Exact sparse-column regrouping. No occurrence counts are needed."""
import sys,re,collections,subprocess,concurrent.futures
from pathlib import Path
from inverse import invert
from relink import link
def make(r,t,kind):
    out=invert(r,t)
    src=Path('source/Lib/CommonLib')
    p=(src/'AtgE4Table.inc').read_text()
    o,rec,_=[list(map(int,re.findall(r'\d+',z))) for z in re.findall(r'= \{([^}]+)\}',p)]
    keys=collections.defaultdict(dict)
    for n,x in enumerate(rec):
        if x:
            k=(x>>8)-1;v=((x&255)^128)-128
            assert v and 0<=n-o[k]<=2725
            keys[k][n-o[k]]=v
    h=out/'Atg83Direct.h';s=h.read_text()
    cuts=[]
    def array(ty,nm,vals):
        lo,hi=min(vals),max(vals)
        if ty=='int8_t':assert lo>=-128 and hi<128
        if ty=='uint16_t':assert lo>=0 and hi<65536
        if ty=='uint8_t':assert lo>=0 and hi<256
        return 'alignas(64) inline constexpr '+ty+' '+nm+'[]={\n'+''.join('  '+','.join(str(w) for w in vals[i:i+32])+',\n' for i in range(0,len(vals),32))+'};\n'
    if 't' in t:
        # Zero tags for empty columns, and a single compact quotient rank for each history token.
        ranks=[0]*2726
        for j,v in enumerate(sorted({x for z in keys.values() for x in z})):ranks[v]=j+1
        cuts.append(array('uint16_t','rank84',ranks))
        w=max(ranks)+1
        offsets=[0]*len(o)
        dense=[0]*w
        for k,adj in sorted(keys.items()):
            offsets[k]=len(dense)//w
            dense.extend([0]*w)
            for x,y in adj.items():dense[offsets[k]*w+ranks[x]]=y
        cuts.extend([array('uint16_t','index84',offsets),array('int8_t','sparse84',dense)])
        if 'r' in t:
            cuts.append('inline unsigned storedRank(const State &p,unsigned i) {return uint16_t((i<2?p.sinceSig:p.sinceGt)>>(16*(i&1)));}\n')
            s=s.replace('  unsigned u=','  unsigned u=')
            b=out/'Atg82.h';x=b.read_text()
            x=x.replace('inline void push(',cuts.pop(0)+'inline void push(')
            x=x.replace('  p.history=AtgE4::advance(p.history,c,x);','''  p.sinceGt=(p.sinceGt<<16)|(p.sinceSig>>16);
  p.sinceSig=(p.sinceSig<<16)|(rank84[2+2*c+x]^1u);
  p.history=AtgE4::advance(p.history,c,x);''')
            b.write_text(x)
            dense[:w]=[0]*w
            start=ranks[0]
            s=s.replace('uint16_t((i<2?p.sinceSig:p.sinceGt)>>(16*(i&1)))','uint16_t((i<2?p.sinceSig:p.sinceGt)>>(16*(i&1)))')
            cuts.append('inline int fetch84(unsigned k,const State &p,unsigned i){const unsigned ix=storedRank(p,i);return sparse84[index84[k]*'+str(w)+'+(ix^1u)];}\n')
        else:
            cuts.append('inline int fetch84(unsigned k,const State &p,unsigned i){return sparse84[index84[k]*'+str(w)+'+rank84[p.token(i)]];}\n')
    else:
        # One mutually exclusive row per group of nearby contexts. Columns that cannot affect it share the zero entry.
        group=32 if 'q' in t else 128
        dirs=[];idx=[0]*len(o);dense=[]
        for begin in range(0,1362,group):
            z=[k for k in range(4*begin,min(4*(begin+group),len(o))) if k in keys]
            vis=sorted({v for k in z for v in keys[k]})
            row=[0]*2726
            for j,v in enumerate(vis):row[v]=j+1
            dirs.extend(row)
            main=len(dense);dense.extend([0]*(len(vis)+1))
            for k in range(4*begin,min(4*(begin+group),len(o))):
                idx[k]=main
                if k not in keys:continue
                idx[k]=len(dense)
                dense.extend([0]*(len(vis)+1))
                for v,w in keys[k].items():dense[idx[k]+row[v]]=w
        cuts+=[array('uint8_t' if max(dirs)<256 else 'uint16_t','rank84',dirs),array('uint32_t','index84',idx),array('int8_t','sparse84',dense)]
        cuts.append('inline int fetch84(unsigned k,const State &p,unsigned i){return sparse84[index84[k]+rank84[2726*(k/'+str(4*group)+')+p.token(i)]];}\n')
    for k in range(4):
        key='4*c'+('+'+str(k) if k else '')
        x='AtgE4::adjustment('+key+','+('p.token('+str(k)+')' if k else ' h')+')'
        assert s.count(x)==20,(x,s.count(x))
        s=s.replace(x,'fetch84('+key+',p,'+str(k)+')')
    s=s.replace('using Atg83::bits;', 'using Atg83::bits;\n'+''.join(cuts))
    h.write_text(s)
    if kind=='native':link(out,Path('build/vscode-r'),[('BinDecoder.cpp','DecoderLib')])
    else:subprocess.run(['g++','-std=gnu++17','-O3','-fPIC','-msse4.1','-I'+str(out),'-I'+str(src),str(Path(__file__).with_name('trace.cpp')),'-o',str(out/'trace')],check=True)
if __name__=='__main__':
    a,b,k,*tags=sys.argv[1:];r=Path(a)
    with concurrent.futures.ThreadPoolExecutor(3)as ex:list(ex.map(lambda c:make(r,c,k),tags))
    if k=='micro':
        from trees import run
        for t in ['ref','nixBZ',*tags,'nixBZ','ref']:run(r,Path(b),t,5)
