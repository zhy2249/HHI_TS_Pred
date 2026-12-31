"""Bit-exact rate-aware coarsening. No codec run and no access to evaluation samples in fit()."""
from common11 import *
import math
levels=[8,16,32,64,128]
# One routing map, group byte offsets, group constants, SPS model id and an activation mask.
fixed=1362+21*4+20*4+2+4
class Piece:
    __slots__='test','l','r','mass','sum','energy','mean','error','choose'
    def __init__(self,w,x,op=None,l=None,r=None):
        self.test=op;self.l=l;self.r=r
        if op is None:self.mass=w;self.sum=w*x;self.energy=w*x*x
        else:self.mass=l.mass+r.mass;self.sum=l.sum+r.sum;self.energy=l.energy+r.energy
        self.mean=round(self.sum/self.mass) if self.mass else 0
        assert -32768<=self.mean<=32767
        self.error=max(0.,self.energy-2*self.mean*self.sum+self.mean*self.mean*self.mass)
        self.choose=False
    def solve(self,mult,root=False):
        if self.test is None:return 0.,0
        x,u=self.l.solve(mult);y,v=self.r.solve(mult)
        # Per internal split four bytes plus two for the extra leaf. Three header/leaf bytes on opening a tree.
        b=u+v+6+3*root
        self.choose=x+y+mult*b<self.error
        return (x+y,b)if self.choose else(self.error,0)
    def emit(self,nodes,leaves):
        if self.test is None or not self.choose:
            leaves.append(self.mean);return -len(leaves)
        j=len(nodes);nodes.append(None)
        l=self.l.emit(nodes,leaves);r=self.r.emit(nodes,leaves)
        nodes[j]=(*self.test,l,r);return j
def inputs():
    fn=R/'Tree/level80'
    plan=json.loads((R/'Tree/plan.json').read_text())
    result=[]
    coverage=rows(R4/'quad/fit/coverage.csv')
    for g in range(20):
        p=fn/f'{g}.code';assert sha(p)==plan['hashes']['level80/'+p.name]
        txt=iter(p.read_text().splitlines());n=int(next(txt))
        q=R/('cues/model'if g in [10,11,12,13,16]else'teach')
        f=q/f'{g}.lgb';assert sha(f)==json.loads((q/f'{g}.seal').read_text())[f.name]
        wt=[list(map(float,s.split('=',1)[1].split()))for s in f.read_text().splitlines()if s.startswith('leaf_weight=')]
        assert len(wt)==n
        item=next(j for j in coverage if int(j['g'])==g)
        scale=int(item['seen'])/int(item['sample'])
        group=[]
        for j in range(n):
            cnt=int(next(txt));nodes=[list(map(int,next(txt).split()))for i in range(cnt-1)];vals=list(map(int,next(txt).split()))
            assert cnt==len(wt[j])==len(vals)
            def load(i):
                if i<0:return Piece(wt[j][-1-i]*scale,vals[-1-i])
                k,t,l,r=nodes[i];return Piece(0,0,(k,t),load(l),load(r))
            root=load(0);group.append(root)
        result.append(group)
    return result
def compact(nodes,leaves):
    buf=bytearray([len(nodes)])
    def walk(j,p):
        if j<0:
            assert p==-j-1;return 0
        k,t,l,r=nodes[j];m=walk(l,p)
        assert 0<=k<512 and 0<=t<65536 and m<32
        assert (l<0 or l==j+1) and (r<0 or r==j+1+m)
        n=walk(r,p+m+1);words[j]=k|(t<<9)|(m<<25)|(int(l<0)<<30)|(int(r<0)<<31)
        return m+n+1
    words=[0]*len(nodes)
    assert walk(0,0)==len(nodes)
    buf+=struct.pack('<'+'I'*len(nodes)+'h'*len(leaves),*words,*leaves)
    # Independent recovery of every test, leaf and edge.
    def recover(i,p):
        w=struct.unpack_from('<I',buf,1+4*i)[0];m=(w>>25)&31
        k,t,l,r=nodes[i];assert k==(w&511)and t==((w>>9)&65535)
        for child,at,leaf,stop in [(l,i+1,p,(w>>30)&1),(r,i+1+m,p+1+m,w>>31)]:
            if stop:assert child==-1-leaf and leaves[leaf]==struct.unpack_from('<h',buf,1+4*len(nodes)+2*leaf)[0]
            else:assert child==at;recover(at,leaf)
    recover(0,0)
    return buf
def fit(phase='Front'):
    data=inputs();home=R/phase;home.mkdir(exist_ok=True)
    def evaluate(l):
        b=fixed;cost=0
        for bank in data:
            for p in bank:
                v,n=p.solve(l,True);b+=n;cost+=v
        return b,cost/1048576.
    results=[]
    for bb in levels:
        target=bb*1024
        lo=0.;hi=1.
        while evaluate(hi)[0]>target:hi*=2
        for i in range(33):
            mid=(lo+hi)/2
            if evaluate(mid)[0]>target:lo=mid
            else:hi=mid
        size,cost=evaluate(hi)
        family=(R3/'resource/E2.family').read_bytes();assert len(family)==1362
        flat=bytearray();bias=[];idx=[0];counts=[]
        model=home/('p'+str(bb))
        for g,bank in enumerate(data):
            trees=[];offset=0;splits=0
            for node in bank:
                if not node.choose:offset+=node.mean;continue
                nodes=[];leaves=[];node.emit(nodes,leaves)
                flat+=compact(nodes,leaves)
                trees.append(str(len(leaves))+'\n'+''.join(' '.join(map(str,w))+'\n'for w in nodes)+' '.join(map(str,leaves))+'\n')
                splits+=len(nodes)
            idx.append(len(flat));bias.append(offset)
            counts.append(dict(group=g,constant=offset,trees=len(trees),splits=splits,bytes=idx[-1]-idx[-2]))
            write(model/f'{g}.code',str(len(trees))+'\n'+''.join(trees))
        dump(model/'shape.csv',counts)
        write(model/'rules',' '.join(map(str,bias))+'\n')
        image=family+struct.pack('<21I20iHI',*idx,*bias,0x8250+levels.index(bb),sum(1<<g for g in [5,10,11,12,13,17]))+flat
        assert len(image)==size<=target
        (model/'decision.rom').write_bytes(image)
        results.append(dict(kib=bb,size=size,trees=sum(x['trees']for x in counts),splits=sum(x['splits']for x in counts),mult=hi/1048576.,distortion=cost,lower_bound=cost-hi*(target-size)/1048576.,gap=hi*(target-size)/1048576.,sha=sha(model/'decision.rom')))
        print(results[-1],flush=True)
    dump(home/'resources.csv',results);sync()
if __name__=='__main__':
    os.nice(18);os.sched_setaffinity(0,{8});fit()
