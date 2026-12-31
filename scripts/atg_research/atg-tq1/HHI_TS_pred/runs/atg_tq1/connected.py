from itertools import combinations
from collections import Counter
import cell,sys
def partition(words,d):
    parent=list(range(len(words)))
    def root(x):
        while x!=parent[x]:
            parent[x]=parent[parent[x]]
            x=parent[x]
        return x
    def join(i,j):
        x=root(i);y=root(j)
        if x!=y:parent[x]=y
    for fix in combinations(range(5),5-d):
        seen={}
        for i,w in enumerate(words):
            k=tuple(w[a] for a in fix)
            if k in seen:join(seen[k],i)
            else: seen[k]=i
    return [root(i) for i in range(len(words))]
def calc():
    n=Counter();detail=[]
    for k,w in sorted(cell.FULL.items()):
        z=[len(set(partition(w,d))) for d in (2,3,4)]
        n[tuple(z)]+=1
        detail.append(dict(S=k[0],K=k[1],even=k[2],size=len(w),c2=z[0],c3=z[1],c4=z[2]))
    return n,detail
if __name__=='__main__':
    import csv
    n,stuff=calc();print(n);print('disconnected',*[sum(int(w[col]>1) for w in stuff) for col in ('c2','c3','c4')])
    print([w for w in stuff if w['c3']>1][:9])
    with open('classes.csv','w',newline='') as f:
        wr=csv.DictWriter(f,list(stuff[0]),lineterminator='\n');wr.writeheader();wr.writerows(stuff)
