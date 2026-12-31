"""Frozen-law interventions, independent integer paths; no fitting or parameter tuning."""
from pathlib import Path
import sys,subprocess
from version_b import emit,basis
t=Path(__file__).resolve().parent
def replace(v,e):
 return ['/'.join(e(item) for item in st.split('/')) for st in v]
def prepare(r):
    plans={a:b for a,*b in (s.split() for s in (t/'final.spec').read_text().splitlines())}
    base=dict(**basis)
    for k,v in plans.items():
        base[k]=v
        a=k[-1]
        base[a+'_noCal']=replace(v,lambda s:s[:2]+'0')
        base[a+'_noBase']=v
        base[a+'_noBaseCal']=base[a+'_noCal']
        base[a+'_staged']=v
        base[a+'_intra']=[c.split('/')[0] for c in v]
        base[a+'_inter']=[c.split('/')[-1] for c in v]
        base[a+'_half']=replace(v,lambda s:s[0]+str((int(s[1])+1)//2)+s[2])
        base[a+'_noState']=v
        for g in range(20):
            vec=v[:];vec[g]='H00';base[a+f'_restore{g}']=vec
    emit(r/'ablate.spec',base)
    # Force raw channels to their folded mean without changing the live Current probability.
    s=(t/'price.cpp').read_text()
    old='''         for(unsigned k=0;k<alg.size();++k){
             auto &v=state[k];const auto& m=alg[k];
             unsigned q=(m.split && w.p.a.inter ? m.alt[w.g]:m.rules[w.g]).apply(w,st,z,v.cells[w.g]);'''
    new='''         const int saved=w.d;const unsigned prior=w.e4;
         w.d=0;w.e4=w.r;Features noBase;noBase.init(w,st,false);
         w.d=saved;w.e4=prior;
         States neutral=st;neutral.used[0]=neutral.used[1]=neutral.slow[0]=neutral.slow[1]=uint16_t(64*w.r+32);
         Features noState;noState.init(w,neutral,false);
         for(unsigned k=0;k<alg.size();++k){
             auto &v=state[k];const auto& m=alg[k];
             if(m.ab==1){w.d=0;w.e4=w.r;}
             unsigned q=(m.split && w.p.a.inter ? m.alt[w.g]:m.rules[w.g]).apply(w,st,m.ab==1?noBase:(m.ab==2?noState:z),v.cells[w.g],m.ab==3);
             w.d=saved;w.e4=prior;'''
    assert old in s
    s=s.replace(old,new).replace('Atg83::Cell *cells)const','Atg83::Cell *cells,bool staged)const').replace('v=fused?row','v=fused&&!staged?row')
    s=s.replace('struct Model{','struct Model{int ab=0;').replace('    alg.push_back(a);','''    a.ab=a.name.find("_noBase")!=string::npos ? 1:a.name.find("_noState")!=string::npos?2:a.name.find("_staged")!=string::npos?3:0;
    alg.push_back(a);''')
    (r/'ablate.cpp').write_text(s)
if __name__=='__main__':prepare(Path(sys.argv[1]))
