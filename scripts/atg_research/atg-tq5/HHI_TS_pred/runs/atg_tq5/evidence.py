from stream import *
from surface import full
from recombine import synthesis
def example(k):
 item=full(k);m=list(word(k));sz=raw(k)
 ix=np.r_[0,np.cumsum([b[3]*b[4]for b,_ in m])]
 ref=plane(k,wdir(k,0)/'rec.yuv')
 before=np.fromfile(wdir(k,3)/'db.i16','<i2').reshape(ref.shape)
 display=np.fromfile(wdir(k,3)/'check/F1.i16','<i2').reshape(ref.shape)
 support=np.fromfile(wdir(k,3)/'check/F2.i16','<i2').reshape(ref.shape)
 mask=((item['sraw']>=128)&(item['q']==0));w=np.where(item['q']!=0,2,np.where(mask,1,-1))
 z=synthesis(k,(item['d']*w)[None,:].clip(-32767,32767))[0]
 for i,(h,b)in enumerate(m):
    p,x,y,width,height,hq,L,nz=h[:8];s=slice(ix[i],ix[i+1]);sl=(p,slice(y,y+height),slice(x,x+width))
    if not (width==4 and height==4 and mask[s].any() and (display[sl]!=support[sl]).any()):continue
    delta=display[sl]-ref[sl]
    record=dict(key=k,poc=p,x=x,y=y,w=4,h=4,mts=h[15],last=L,
       q=b[:,3].tolist(),raw=item['sraw'][s].tolist(),weights=w[s].tolist(),filter_difference=(before[sl]-ref[sl]).ravel().tolist(),
       transformed=item['d'][s].tolist(),weighted=(item['d'][s]*w[s]).tolist(),inverse=z[s].tolist(),adjustment=delta.ravel().tolist(),
       baseError=(sz[sl]-ref[sl]).ravel().tolist(),deltaSSE=int(np.sum((sz[sl]-display[sl])**2-(sz[sl]-ref[sl])**2)))
    save(V/'example.json',record);print(record);return
def summarize():
 records=[];results=[];sources=[]
 for k in dev+test:
    x=full(k);a=case(k)
    c=wdir(k,0);N=a['width']*a['height']*3
    v=load(c/'meta.json')
    bm=np.array([v[0][0]for v in word(k)]);non=x['q']!=0
    for name,g in [('Current',0),('W1',2),('J3-Add',3)]:
        d=wdir(k,g);i=load(d/'meta.json')
        sources.append(dict(key=k,scope='dev'if k in dev else'transfer',model=name,qp=a['qp'],frames=3,stream=i['stream'],input=sha(a['stream']),start=a['offset'],bits=i['bits'],recon=i['rec'],raw_y=v['source']))
    for variant in ['21','31','32']:
        record=load(V/f'local/{k}/{variant}/complete.json')
        records.append(record)
    for p in range(3):
        rows=bm[x['idx']]==p;is0=rows&(~non);sig=(x['sraw']>=0)&is0
        r=x['sraw'];mask=sig&(r>=128)
        results.append(dict(key=k,poc=p,picture_pixels=N//3,tu=int((bm==p).sum()),pixels=int(rows.sum()),nonzero=int((non&rows).sum()),explicit0=int(sig.sum()),marked=int(mask.sum()),W1_change=int(np.count_nonzero(mask!=(sig&(x['sw1']>=128)))),J3_change=int(np.count_nonzero(mask!=(sig&(x['sj3']>=128))))))
 write(V/'inputs.csv',sources);write(V/'short_checks.csv',records);write(V/'budget.csv',results)
 for name in ['support','sraw']:
    t=csvread('bins.csv');groups=sorted(set(int(z['bucket']) for z in t if z['label']==name))
    for label in groups:
        r=[i for i in t if i['label']==name and int(i['bucket'])==label]
        assert len(r)==4
        print(name,label,'total',sum(int(i['n'])for i in r),'slope',round(sum(float(i['g'])for i in r)/sum(float(i['h'])for i in r),4))
 print('marks',[(p,sum(r[p]for r in results))for p in ('pixels','explicit0','marked','W1_change','J3_change')])
if __name__=='__main__':summarize();example(dev[0])
