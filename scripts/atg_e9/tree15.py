"""Optimal head code with unchanged 11111 escape and bounded depth. Only counts, no payloads."""
from map15 import *
from functools import lru_cache
import math,numpy as np
@lru_cache(None)
def tree(weights,rice):
    # Capacity in slots of the finest level. A contiguous terminal interval is reserved.
    n=len(weights);depth=5+rice;room=(1<<depth)-(1<<rice)
    assert n==5<<rice
    cost=np.full(room+1,1<<52,dtype=np.int64);cost[0]=0
    take=np.zeros((n,room+1),np.uint8)
    for j,w in enumerate(weights):
        new=np.full_like(cost,1<<52)
        # Prefer the original code lengths when equal, then shorter words.
        for d in dict.fromkeys([1+rice+(j>>rice),*range(1,depth+1)]):
            width=1<<(depth-d)
            trial=cost[:-width]+d*w
            selected=trial<new[width:]
            new[width:][selected]=trial[selected]
            take[j,width:][selected]=d
        cost=new
    space=int(np.argmin(cost));best=int(cost[space]);length=[0]*n
    for j in reversed(range(n)):
        d=length[j]=int(take[j,space]);assert d>0
        space-=1<<(depth-d)
    assert space==0 and best==sum(x*y for x,y in zip(length,weights))
    # Canonical left assignment. Every old escape code keeps the original prefix and suffix.
    first=0;codes=['']*n
    for j in sorted(range(n),key=lambda j:length[j]):
        d=length[j];stride=1<<(depth-d)
        assert first%stride==0
        word=bin((1<<d)+(first//stride))[3:]
        assert len(word)==d and not word.startswith('11111')and not '11111'.startswith(word)
        codes[j]=word;first+=stride
    assert first<=room and len(set(codes))==n
    assert all(not b.startswith(a)for a in codes for b in codes if b!=a)
    return tuple(length),tuple(codes)
def evaluate():
    index={x['case']:x['scope']for x in rows(dest/'audit.csv')}
    table=[];rules=[]
    groups=Counter()
    for layer in [0,1,2]:
        data=defaultdict(Counter);train=defaultdict(Counter)
        for k,sc in index.items():
            for site,plane,rice,last,rem,length,prefix,inter in struct.iter_unpack('<8H',(dest/(k+'.u16')).read_bytes()):
                if prefix>=5:continue
                assert rice<=3 and rem<(5<<rice)and length==1+rice+(rem>>rice)
                key=site,rice,int(plane>1)if layer else 0,inter if layer else 0,last if layer==2 else 0
                data[k,key][rem]+=1
                if sc in fit:train[key][rem]+=1
        for (k,key),a in data.items():
            site,rice,ch,f,prev=key
            b=train[key];n=5<<rice
            actual=tuple(a[v]for v in range(n))
            L=tuple(1+rice+(v>>rice)for v in range(n))
            # Pseudo-count 64 times the uniform-bit probability conditional on the head. Exact integer scaling.
            w=tuple(31*(1<<rice)*b[v]+64*(1<<(4-(v>>rice)))for v in range(n))
            learned,codes=tree(w,rice);ideal,_=tree(actual,rice)
            rate=lambda d:sum(u*v for u,v in zip(d,actual))
            base=rate(L);new=rate(learned);best=rate(ideal)
            total=sum(actual);minimum=sum(c*math.log2(32*total/(31*c))for c in actual if c)
            assert minimum<=best+1e-7 and best<=base and best<=new,(k,key,minimum,best,base,new)
            table.append(dict(scope=index[k],case=k,layer=layer,site=site,rice=rice,chroma=ch,inter=f,past=prev,n=total,bits=base,fit_saved=base-new,opt_saved=base-best,fractional=base-minimum))
            if (layer,key) not in groups:
                rules.append(dict(layer=layer,site=site,rice=rice,chroma=ch,inter=f,past=prev,n=sum(b.values()),changed=int(learned!=L),codes=' '.join(codes)))
                groups[layer,key]+=1
    save(dest/'tree.csv',table);save(dest/'rules.csv',rules)
    ids=['case','layer','site','rice','chroma','inter','past']
    mapping={tuple(int(z[y])if y!='case'else z[y]for y in ids):z for z in rows(dest/'score.csv')}
    for x in table:
        a=mapping[tuple(x[y]for y in ids)]
        assert int(a['before'])==x['bits'] and x['opt_saved']>=int(a['oracle'])
        x['perm']=int(a['fitted']);x['opt_perm']=int(a['oracle'])
    arr=[];metrics=['perm','opt_perm','fit_saved','opt_saved','fractional']
    for group,tags in [('fit',fit),('CE3',['main']),('B3',['classB']),('CE32dev',['history','dev32'])]:
        den=sum(count((p/'input.bin').read_bytes())for tag,k,n,p in inventory()if tag in tags)
        for ll in range(3):
            sub=[x for x in table if x['layer']==ll and x['scope']in tags]
            values={name:sum(x[name]for x in sub) for name in metrics}
            arr.append(dict(scope=group,layer=ll,current=den,head=sum(x['bits']for x in sub),**values,**{k+'_pct':100*v/den for k,v in values.items()}))
            print(group,ll,den,*[round(v*100/den,5)for v in values.values()],flush=True)
    save(dest/'totals.csv',arr)
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':load();evaluate()
