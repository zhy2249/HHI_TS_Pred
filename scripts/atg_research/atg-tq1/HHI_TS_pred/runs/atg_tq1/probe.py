"""Check exact class exits, connectivity, and local entry-state-sensitive distances."""
import numpy as np
from itertools import product
from collections import Counter
import csv
import cell,connected
def signature(t):return sum(t[3:]),sum(v!=0 for v in t[3:])
def test():
    widths=[];marks={};costs={};peak=0; witness={}
    for k,W in sorted(cell.FULL.items()):
        w=np.array(W)
        h=np.array(connected.partition(W,2))
        pt=np.array(connected.partition(W,3))
        assert np.array_equal(h[:,None]==h,pt[:,None]==pt)
        assert len(set(connected.partition(W,4)))==1
        z=len(set(map(signature,W)))
        widths.append(dict(S=k[0],K=k[1],even=k[2],width=z))
        marks[k]=dict(zip(W,map(int,h)))
        peak=max(peak,z)
        for st in range(4):
            exits=set()
            for t in W:
                v=st
                for u in t:v=(587280912>>((v<<3)+((u&1)<<2)))&15
                assert v==cell.idx(st,t)[1]
                exits.add(v)
            assert len(exits)==1
            jk=(st,sum(1+a for a in W[0]),k[1],exits.pop())
            assert jk not in witness
            witness[jk]=k
            if len(set(h))>1:
                x=np.array([cell.idx(st,t)[0] for t in W])
                d=((x[:,None]-x[None,:])**2).sum(-1)
                d[h[:,None]==h]=10000
                dist4=np.where((w[:,None]!=w[None,:]).sum(axis=2)<=4,d,10000)
                for t,m,m4 in zip(W,d.min(axis=1),dist4.min(axis=1)):
                    costs[st,t]=(int(m),int(m4))
    return widths,marks,costs
def publish():
    widths,marks,costs=test()
    with open('width.csv','w',newline='') as f:
        wr=csv.DictWriter(f,list(widths[0]),lineterminator='\n');wr.writeheader();wr.writerows(widths)
    print('max width',max(x['width'] for x in widths),'sum of widths',sum(x['width'] for x in widths))
    print('closest cross-component',Counter(m for m,m4 in costs.values()))
if __name__=='__main__':publish()
