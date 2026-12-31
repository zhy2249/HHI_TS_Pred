from gen import *
from itertools import product
import gen
deploy=F/'publish/HHI'
def paired():
 src=(F/'sir.inc').read_text()
 i=src.index('  static constexpr uint16_t prefixes');j=src.index('\n};',i)
 doc='''  // The terminal coefficient is nonzero. For L=4,6,8,10,12 changing
  // the bound to L+1 can only change the bit at L, which is never read.
  // One common rank-two branch plus five distinct nonzero-prefix masks.
  static constexpr uint16_t prefixes[5] = { 307, 4407, 4983, 13183, 14335 };
  const unsigned rank;
  explicit SirWindow(int last) : rank(last < 4 ? 0u : 1u + unsigned((std::min(last, 12) - 4) >> 1)) {}
  bool sparse() const { return rank == 0; }
  uint16_t mask() const { return prefixes[rank-1]; }'''
 return src[:i]+doc+src[j:]
def proof():
 scan=[0,4,1,8,5,2,12,9,6,3,13,10,7,14,11,15]
 masks=[307,4407,4983,13183,14335]
 assert masks==[sum(1<<i for i in scan[:e])for e in [5,7,9,11,13]]
 def code(v):return 0 if v<4 else 1+(min(12,v)-4)//2
 def q(L,j,y):
    if L<4:return 'rank'
    if y:return 2
    return 1 if j<min(13,L)else -1
 rows=[]
 for N in (16,32,64,128,256,512,1024):
    cases=0;terminal=0
    for L in range(N):
        c=code(L)
        for j in range(N):
            for bit in (0,1):
                if (j==L and not bit)or(j>L and bit):continue
                actual='rank'if c==0 else 2 if bit else 1 if j<16 and (masks[c-1]>>scan[j])&1 else -1
                assert actual==q(L,j,bit)
                cases+=1;terminal+=j==L
    rows.append(dict(N=N,terminal_pairs=terminal,reachable_queries=cases,mismatches=0))
 reps=[0,4,6,8,10,12];pairs=[]
 for i,l in enumerate(reps):
    for r in reps[i+1:]:
        j=l+1
        assert q(l,j,0)!=q(r,j,0)
        pairs.append(dict(first=l,second=r,index=j,level=0,first_output=q(l,j,0),second_output=q(r,j,0)))
 write(F/'exhaust.csv',rows);write(F/'clique.csv',pairs)
 print('all legal local cases verified',sum(i['reachable_queries']for i in rows),'witnesses',len(pairs))
def generate():
 import zipfile
 with zipfile.ZipFile(T5/'TQ5-HHI.zip')as orig,zipfile.ZipFile(T5/'TQ5-solo-source.zip')as source:
    for f in orig.namelist():
        p=f[4:];v=(root6(1)/p).read_bytes()
        if p.endswith('CommonLib/TrQuant.cpp'):
            a=(F/'sir.inc').read_text()
            assert v.decode().count(a)==1
            v=v.decode().replace(a,paired()).encode()
        synced(deploy/p,v)
    assert all(sha(root6(1)/n)==sha(deploy/n)for n in source.namelist()if not n.endswith('TrQuant.cpp'))
if __name__=='__main__':proof();generate()
