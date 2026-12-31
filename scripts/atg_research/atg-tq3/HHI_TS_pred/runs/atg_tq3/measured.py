from price_run import *
from blocks import blocks
import numpy as np
def tariff(k,final=True):
    path=R/'price'/k
    if final:
        y=jsonfile(path/'receipt.json');p,data=area(k)
        assert y['ok']and y['baseline']==sha(path/'stream.bin')==cat[k]['sha256']
        assert sha(path/'prices.csv')==y['lambda_data']and sha(path/'ctus.csv')==y['winner']
    a=read(path/'prices.csv');ct=read(path/'ctus.csv')
    out={};ctu={}
    for z in a:
        sid=tuple(int(z[j])for j in ('poc','ctu','qp'))
        r,p,d,y=[float(z[j])for j in ('rd','plain','dq','wY')]
        if sid in out:assert out[sid]==d
        assert d==p==r and y==1.,(sid,r,p,d,y)
        out[sid]=d
    for z in ct:
        if z['side']=='0':
            sid=(int(z['poc']),int(z['ctu']))
            assert sid not in ctu;ctu[sid]=z
        assert abs((float(z['frac'])+32768*float(z['dist'])/float(z['plain']))-float(z['basecost']))<1.e-4
        assert abs((float(z['frac'])+32768*float(z['dist'])/float(z['rd']))-float(z['adjcost']))<1.e-4
    return out,ctu
def match(k,final=True):
    price,ctu=tariff(k,final)
    nx=(int(source(k)['TQ_W'])+127)//128
    for idx,(h,b) in enumerate(blocks(k)):
        poc,x,y,w,h0,qp=map(int,h[:6])
        c=x//128+y//128*nx
        if not final and (poc,c)not in ctu:continue
        v=ctu[poc,c]
        assert x//128==(x+w-1)//128 and y//128==(y+h0-1)//128
        assert (x//128*128,y//128*128)==(int(v['x']),int(v['y']))
        if (poc,c,qp)not in price:
            raise ValueError((k,poc,c,qp,[(key,val)for key,val in price.items()if key[:2]==(poc,c)]))
        lam=price[poc,c,qp]
        assert lam==float(v['plain'])
        yield idx,h,b,lam,c
def stat1():
    rows=[];selected=[]
    for k in keys:
        t=R/'price'/k;prices=read(t/'prices.csv');ct=read(t/'ctus.csv')
        a=list(match(k))
        for i,h,b,lam,c in a:
            ref=.57*2**((h[5]-12.)/3.)
            selected.append(dict(case=k,id=i,frame=h[0],ctu=c,x=h[1],y=h[2],w=h[3],h=h[4],qp=h[5],actual=lam,estimate=ref,ratio=lam/ref))
        z=[x for x in selected if x['case']==k]
        counts=int(source(k)['TQ_W']);height=int(source(k)['TQ_H'])
        assert sum(x['side']=='0'for x in ct)==3*((counts+127)//128)*((height+127)//128)
        rows.append(dict(case=k,tu=len(z),ctu=sum(x['side']=='0'for x in ct),measurements=len(prices),total_calls=sum(int(x['visits'])for x in prices),
           minratio=min(r['ratio']for r in z),maxratio=max(r['ratio']for r in z),median=stat.median(r['ratio']for r in z),rd_diff=max(abs(float(v['stored'])-float(v['basecost']))/32768 for v in ct),
           match=cat[k]['sha256']))
        print(rows[-1])
    save(R/'lambda.csv',selected);save(R/'price_audit.csv',rows)
if __name__=='__main__':stat1()
