"""Read frozen numerical records only. Uses no codec library, no executables."""
import csv,json,hashlib,math,os,itertools
from pathlib import Path as P
import numpy as np
out=P(os.environ.get('T8',P(__file__).resolve().parent.parent))
rt=out.parent
Q=P(os.environ.get('Q',rt/'atg-dq-retention/HHI_TS_pred/runs/atg_dq_retention'))
T=P(os.environ.get('J',rt/'atg-tq4/HHI_TS_pred/runs/atg_tq4'))
D=P(os.environ.get('D',rt/'atg-tq7/HHI_TS_pred/runs/tq7'))
Z=out/'tables';Z.mkdir(exist_ok=True,parents=True)
C=out/'temporary';C.mkdir(exist_ok=True,parents=True)
def read(p):
 with P(p).open(encoding='utf-8-sig')as fp:return list(csv.DictReader(fp))
def sha(p):
 h=hashlib.sha256()
 with P(p).open('rb')as fp:
    for x in iter(lambda:fp.read(2**20),b''):h.update(x)
 return h.hexdigest()
def js(p):return json.loads(P(p).read_text())
def write(name,rows):
 p=Z/(name+'.csv')
 assert rows and all(set(q)==set(rows[0])for q in rows)
 with p.open('w',newline='')as fp:
    z=csv.DictWriter(fp,fieldnames=list(rows[0]),lineterminator='\n');z.writeheader();z.writerows(rows)
def checked(base,rel):
 m={x.split('  ',1)[1]:x.split('  ',1)[0]for x in (base/'SHA256SUMS').read_text().splitlines()}
 assert sha(base/rel)==m[rel],rel
 return base/rel
def prefix(k):return 'core' if k.startswith('lowdelay')else'extra'
def orig():
 return {x['case']:x for x in read(checked(Q/'materials','results/inputs.csv'))}
def main():
 return list(orig())
def bits(k):return int(orig()[k]['totalBits'])
def paths(k):
 d=Q/'materials';D0=d/'detail'/k
 f=lambda path:checked(d,'detail/'+k+'/'+path)
 t=read(f('audit.csv'));z=np.load(f('prices.npz'),allow_pickle=False)['price'].T
 v=lambda key,dt=int:np.array([dt(r[key])for r in t])
 ix=v('offset');count=v('cand');a=v('id');lam=v('lam',float);w=v('weight',float)
 assert np.array_equal(ix,np.cumsum(count)-count)and z.shape==(count.sum(),12)
 assert np.allclose(np.bincount(a,w),1)and min(lam)>0 and np.all(z[ix,0]==0)
 price=z[:,10]/np.repeat(lam,count)+z[:,11]/32768.
 v0=v('poc');kv=v('K');e=np.repeat(np.arange(len(t)),count)
 assert np.array_equal(kv,z[ix,6])
 return z,ix,count,price,w,e,a,v0,kv
def iq(v):return np.asarray(v).astype(int)
def mn(v,ix):return np.minimum.reduceat(v,ix)
def first(v,ix,e):
 keys=np.flatnonzero(v==mn(v,ix)[e])
 return keys[np.r_[True,np.diff(e[keys])>0]]
def actual():
 summary=[];results=[];gate=[];budget=[];meta=[]
 records=orig()
 for k,h in records.items():
    B=int(h['totalBits']);b0=Q/('m1' if prefix(k)=='core'else 'validation')/k
    sig=js(b0/'receipt.json')
    assert sha(b0/'paths.csv')==sig['table'] and sha(b0/'visits.csv')==sig['visits']and sig['hash']==h['stream']and sig['recon']==h['reconstruction']
    z,ix,cost,j,w,e,a,poc,kn=paths(k)
    x,y,stage,delta,g,L,K,dnz,ham=z[:,:9].T;m=x<=3
    ref=mn(np.where(m,j,np.inf),ix)
    win=first(np.where(m,j,np.inf),ix,e);best=np.minimum.reduceat(np.where(x<=2,j,np.inf),ix)
    # Reindex modes. Assign mode zero its matching original terminal.
    keep=(x==1)&(ham==0)
    assert np.all(np.add.reduceat(keep*1,ix)==1)
    y=y.copy();y[ix]=y[keep]
    baseid=y[win];assert np.all(y[m]>=0)
    def pct(t):return 100*float(w@t)/B
    row=next(r for r in read(Q/'materials/results/attribution.csv')if r['case']==k)
    assert abs(pct(j[ix]-ref)-float(row['G3_pct']))<1e-5
    meta.append(dict(**h,kind=prefix(k),tu=len(set(a)),unique=len(a),rows=len(j),active=int(sum(m)),sha_prices=sha(Q/'materials/detail'/k/'prices.npz'),sha_audit=sha(Q/'materials/detail'/k/'audit.csv'),sha_region=sha(Q/'anchors'/k/'region.bin')))
    assert meta[-1]['sha_region']==js(Q/'anchors'/k/'receipt.json')['sha']
    summary.append(dict(case=k,tu=len(set(a)),bits=B,AB=pct(j[ix]-mn(np.where(x<=1,j,np.inf),ix)),AD=pct(j[ix]-ref),CD=pct(best-ref),raw_overlap=float(row['rawReal_pct']),first=pct((best-ref)*(poc==0)),other=pct((best-ref)*(poc!=0))))
    R=j-ref[e];R[m]=np.maximum(0,R[m])
    # A label is a property of the final quantization word, not a hidden encoder state.
    for name,vals in {'end0':y%2,'end1':(y//2)%2,'k':K%2,'last':L%2,'k_xor_last':(K^L)%2,'k2':(K//2)%2}.items():
      for fixed in [0,1]:
        sel=m&(vals!=vals[win][e])
        if fixed:sel&=y==baseid[e]
        loss=mn(np.where(sel,R,np.inf),ix);ok=np.isfinite(loss);W=w.sum()
        r=dict(case=k,label=name,lock=fixed,tu=round(W),availability=w@ok/W,mean_if_possible=(w[ok]@loss[ok])/(w@ok) if any(ok)else'',p0=w@(loss<1e-7)/W)
        for p in [0.1,.25,.5,1,2,4]:
            r['upto'+str(p)]=w@(loss<=p+1e-9)/W
            r['valuable'+str(p)]=pct(np.maximum(0,p-loss))*.5
        rel=(loss<=1+1e-9)
        r['admissible_mean_1']=w[rel]@loss[rel]/(w@rel) if any(rel)else''
        results.append(r)
    # Delta choices versus best of surviving paths. Only one alternative may be rechecked.
    b=mn(np.where(x<=1,j,np.inf),ix)
    order=np.where((x==2)|(x==3),g,np.inf)
    seq=np.lexsort((np.arange(len(x)),order,e));rank=np.arange(len(x))-ix[e[seq]]
    for top in [1,2,4,8]:
        accepted=(rank<top)&np.isfinite(order[seq]);rows=seq[accepted]
        v=np.full(len(ix),np.inf);np.minimum.at(v,e[rows],j[rows])
        gain=np.maximum(b-v,0);calls=np.bincount(e[rows],minlength=len(ix))
        minp=mn(order,ix)/32768
        for kth in [0,8,16]:
            for threshold in [.03125,.0625,.125,.25,.5,1.,2.,1e9]:
                eligible=(kn>=kth)&(minp<=threshold)
                gate.append(dict(case=k,extra=top,Kmin=kth,limit=threshold,share=w@eligible/w.sum(),checks=w@(calls*eligible)/w.sum(),addition=pct(eligible*gain),combined=pct(j[ix]-b+eligible*gain),first=pct((poc==0)*eligible*gain),later=pct((poc>0)*eligible*gain)))
        if top==1:
            gap=v-b
            for kk in [0,8,16]:
              for t in [.125,.5,1e9]:
                q=(kn>=kk)&(minp<=t);p0=np.where(q,b-np.where(q,v,b),0)
                pos=pct(np.maximum(p0,0));neg=pct(np.maximum(-p0,0))
                budget.append(dict(case=k,Kmin=kk,limit=t,share=w@q/w.sum(),net_if_always=pos-neg,exact_value=pos,blind= max(0.,pos-neg),reading=min(pos,neg),win=w@(p0>1e-7)/w.sum()))
    print(k,len(ix),len(j),round(pct(j[ix]-ref),5),flush=True)
 write('inputs_q',meta);write('layers',summary);write('available',results);write('gates',gate);write('information',budget)
if __name__=='__main__':actual()
