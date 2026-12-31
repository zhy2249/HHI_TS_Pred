from phase8 import *
def groups_of(z):
 k=z['case'];d=D/'data'/k;meta=js(d/'start.json');assert sha(d/'tu.bin')==meta['hash']
 a=np.fromfile(d/'tu.bin','<i4');g=collections.defaultdict(list);p=0;count=0
 while p<len(a):
    r=a[p:p+26];p+=26;w,h=map(int,r[3:5]);n=w*h;q=a[p:p+6*n].reshape(n,6);p+=6*n
    if r[12]:continue
    count+=1
    if r[11]or r[15]or r[16]:continue
    g[w,h].append((r,q))
 assert p==len(a)
 v=[];rss=[]
 for (w,h),t in g.items():
    step=max(1,250000//(w*h));s=scan[w,h]
    for j in range(0,len(t),step):
        h0=np.stack([r[0]for r in t[j:j+step]]);q=np.stack([r[1]for r in t[j:j+step]])
        X=project(q[:,:,0]-q[:,:,1],w,h,s);Y=project(q[:,:,2],w,h,s)
        O=q[:,:,3][:,s];L=h0[:,6];size=w*h
        assert np.array_equal(L,size-1-(O[:,::-1]!=0).argmax(1))
        ss=state(O);sc,sh=unitcost(h0)
        Z0=cent(abs(O),ss,sc[:,None],sh[:,None])*np.sign(O)
        mask=np.arange(size)[None,:]<=L[:,None]
        v.append((X[mask],O[mask],L,np.full(len(t[j:j+step]),size)/1024/(.57*2**((h0[:,7]+.25)/3)),sc,sh,h0[:,0],h0[:,8],h0[:,15],np.full(len(L),size)))
        rss.append((np.sum((Y-Z0)**2),np.sum(Y*Y)))
 dat=tuple(np.concatenate(x)for x in zip(*v));e,s=np.sum(rss,axis=0)
 return dat,count,float(np.sqrt(e/s))
def go(z):
 k=z['case'];B=int(z['bits']);data,count,err=groups_of(z);rows=[];id0=data[2]
 desc=dict(k=k,role=z['role'],total=count,subset=len(id0),resid_mismatch=err,frames=z['n'],bits=B,meanL=float(id0.mean()))
 for kk in [2,4]:
    labels=(['base','pair','g0_6','g0_8','g8_8','g0_-8']if kk==2 else ['base','quad','g0_8'])
    V,n=evaluate(data,kk,labels)
    rows+=summarize(k,data,kk,labels,V,n,B)[:-1]
    desc['groups'+str(kk)]=n
 print(k,len(id0),round(err,4),np.round([r['eff']for r in rows if r['label']in ['pair','g0_8','quad']],4),flush=True)
 return rows,desc
if __name__=='__main__':
 scan=regions()
 with ProcessPoolExecutor(4)as pool:a=list(pool.map(go,long_rows()))
 write('long_envelope',sum([r[0]for r in a],[]));write('long_coverage',[r[1]for r in a])
