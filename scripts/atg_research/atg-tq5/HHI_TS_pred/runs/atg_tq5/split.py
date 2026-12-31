from perline import *
def survey(k):
 a=events(k);meta=list(word(k));ix=np.r_[0,np.cumsum([p[3]*p[4]for p,v in meta])];p=wdir(k,3)
 r=np.fromfile(p/'removed.bin','<i4');y=np.fromfile(p/'errors.bin','<i4')
 ids=np.repeat(np.arange(len(meta)),np.diff(ix));q=np.concatenate([v[:,3]for h,v in meta]);score=a['weight']/a['step']**2;w0=np.full(len(meta),np.nan);w0[a['bid']]=score
 assert np.isfinite(w0).all(),np.sum(~np.isfinite(w0))
 w=w0[ids]*100/load(p/'meta.json')['bits']
 d=r.astype(float)
 flags=np.zeros_like(q);flags[ix[a['bid']]+a['r']]=1
 marks=np.zeros(len(y));marks[ix[a['bid']]+a['r']]=a['gj3']/512
 out=[]
 for m,t in [(q*0==0,'all'),(q==0,'zero'),(q!=0,'nonzero'),(flags==1,'gt'),((flags==0)&(q!=0),'other'),(abs(q)==1,'one'),(abs(q)>=2,'many'),((marks>0)&(marks<.25),'rare'),(marks>=.25,'common')]:
    g=(w[m]*y[m]*d[m]).sum();h=(w[m]*d[m]**2).sum()
    out.append(dict(key=k,signal=t,people=int(m.sum()),h=h,g=g,alpha=g/max(h,1e-10),ideal=g*g/max(h,1e-10)))
 return out
if __name__=='__main__':
 rows=[]
 for k in dev:
    z=survey(k);rows+=z
    print(k,*['%s=%+.3f(%.3f)'%(a['signal'],a['alpha'],a['ideal'])for a in z])
 write(V/'support.csv',rows)
