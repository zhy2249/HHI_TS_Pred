"""Nonparametric word-order test: every codeword at and above the escape is left unchanged."""
from scale3 import *
from tags6 import screen
from collections import Counter,defaultdict
import struct
fit=['fit','transfer']
dest=r/'map15'
def score():
    index={}
    for x in rows(dest/'audit.csv'):index[x['case']]=x['scope']
    assert set(index.values())==set(fit+screen)
    assert len(index)==57,len(index)
    group=defaultdict(Counter)
    for k,sc in index.items():
        buf=(dest/(k+'.u16')).read_bytes()
        for site,plane,rice,last,rem,length,prefix,inter in struct.iter_unpack('<8H',buf):
            if prefix>=5:continue
            assert rem>>rice==prefix and length==1+rice+prefix and plane in range(4)
            assoc=k,site,rice,plane,inter,last
            group[assoc][rem]+=1
    diag=[]
    for levels in (0,1,2):
        bins=defaultdict(Counter);per=defaultdict(Counter)
        for (k,site,rice,plane,inter,last),freq in group.items():
            key=(site,rice,int(plane>1)if levels else 0,inter if levels else 0,last if levels==2 else 0)
            per[k,key].update(freq)
            if index[k]in fit:bins[key].update(freq)
        def gain(f,order,k):
            return sum((v>>k)*w for v,w in f.items())-sum((i>>k)*f[v]for i,v in enumerate(order))
        for (title,key),f in per.items():
            site,k,q,a,z=key
            if k>5:continue
            alphabet=range(5<<k)
            oracle=sorted(alphabet,key=lambda v:-f[v])
            train=bins[key]
            # 64 pseudocounts from the uniform-bit code conditional on one of the short words.
            order=sorted(alphabet,key=lambda v:-(train[v]+64*(2**(-(1+k+(v>>k))))*32/31))
            diag.append(dict(scope=index[title],case=title,layer=levels,site=site,rice=k,chroma=q,inter=a,past=z,
                           short=sum(f.values()),before=sum((1+k+(v>>k))*w for v,w in f.items()),train=sum(train.values()),
                           fitted=gain(f,order,k),oracle=gain(f,oracle,k)))
    save(dest/'score.csv',diag)
    paths={k:count((p/'input.bin').read_bytes())for tag,k,n,p in inventory() if k in index}
    for level in (0,1,2):
        for group0,tags in [('fit',fit),('ce',['main']),('b',['classB']),('hist',['history','dev32'])]:
            for site in (4394,4406):
                denom=sum(paths[k]for k in paths if index[k]in tags)
                sub=[x for x in diag if x['scope']in tags and x['site']==site and x['layer']==level]
                print(level,group0,site,sum(x['short']for x in sub),*[round(100*sum(x[z]for x in sub)/denom,5) for z in ('before','fitted','oracle')],flush=True)
if __name__=='__main__':
    load()
    compile_it('read15')
    subprocess.run([r/'read15',r,','.join(fit+screen)],check=True)
    score()
    subprocess.run(['sync','-f',r],check=True)
