"""Exact finite-horizon projection of bounded predicates. Input: fitted epoch family files."""
from compact import *
def small(tag,name):
    if (R/tag/'decoded.csv').exists():return
    for i in range(20):
        for line in (R/'Epoch'/name/f'{i}.code').read_text().splitlines()[1::2]:
            pairs=list(map(int,line.split()[2:]))
            for f,v in zip(pairs[::2],pairs[1::2]):
                assert not 321<=f<=327
                if 240<=f<260 or f==300:assert v<=7
                if f==332:assert v<=190
    emit(tag,'Epoch',name,True)
    st=(W/dest/'State.h').read_text()
    st=st[:st.index('  uint16_t left,')]+'''  uint8_t left, above, prediction, xclass, yclass, dep, type;
  uint8_t pieces[2], half[2], offset[2], cover[2], thin[2], flags[2], support[2], narrow[2];
  uint8_t axis, hx, hy, mx, my, rev;
  uint8_t bandL, bandA, fillL, fillA, peaks[2], mean[2], strong[2], highest[2];
};
struct View
{
  uint8_t phase,inter,qp,channel,lw,lh,depth,qt,bt,split,part,legal;
  uint16_t lw0,lh0,aw0,ah0;
  uint8_t sm,mode,skip,merge,affine,td,mask,plane,x,y,kind,state,group,edge;
  uint16_t ypos,bpos,rpos,sub,step,nz,ns,ptr;
'''+st[st.index('  void clearCoeff()'):]
    st=st[:st.index('struct Trail')]+'''// Zero code is invalid. Ages > 190 are interchangeable for every compiled test.
// Repair at most one lane per visit, never on the path producing this bin's row.
struct Trail{
  uint8_t epoch[20]{};
  uint16_t code[20]{};
  uint8_t chain=0,prior=0;
  unsigned age(unsigned i,uint32_t t) const {return code[i]?uint8_t(t-epoch[i]):0;}
  void see(unsigned c,unsigned,unsigned,uint32_t k){
    const unsigned g=families[c], j=k&31;
    if(j<20 && uint8_t(k-epoch[j])>=192)epoch[j]=uint8_t(k-192);
    epoch[g]=uint8_t(k);code[g]=uint16_t(1+c);
    chain=prior==g+1?uint8_t(std::min(255,int(chain)+1)):1;
    prior=g+1;
  }
};
'''+st[st.index('struct State\n{'):]
    st=st.replace('sizeof(State)<=512','sizeof(State)<=256')
    put(dest/'State.h',st)
    engine=common/'E102Engine.cpp'
    z=(W/engine).read_text()
    for j in ['g',*range(20)]:
        u=f'trail.stamp[{j}]';v=f'p.tick+1-{u}'
        z=z.replace(f'{u}?bits({v}):0',f'bits(trail.age({j},p.tick))')
        z=z.replace(f'{u}?clip(int(std::min(65535u,{v}))):0',f'trail.age({j},p.tick)')
    assert 'stamp[' not in z
    put(engine,z)
    with (R/('build'+tag+'.log')).open('wb')as f:subprocess.run(['make','-j'],cwd=W,stdout=f,stderr=f,check=True,env=dict(clean(),HHI_JOBS='4'))
    finish(tag)
if __name__=='__main__':
    for x in sys.argv[1:]:
        small(*x.split('/'))
