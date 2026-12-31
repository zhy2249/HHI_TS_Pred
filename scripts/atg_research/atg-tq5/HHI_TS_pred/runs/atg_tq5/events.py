from base import *
def events(k,final=False):
 fn=V/'tables'/(k+('_d'if final else'')+'.npz')
 if fn.exists():return dict(np.load(fn))
 a,b=(np.fromfile(wdir(k,g)/'rows.bin','<i4').reshape(-1,20)for g in (2,3))
 sel=[i for i in range(20)if i not in (11,16,18,19)];assert np.array_equal(a[:,sel],b[:,sel])
 if not (a[:,18:]==b[:,18:]).all():print('spectrum',a[:,18:].min(),b[:,18:].min())
 grid=list(word(k));idx={h[:3]:i for i,(h,q)in enumerate(grid)}
 assert len(grid)==len(idx)
 lamb=multipliers(k);cm=[]
 for h,q in grid:
    p,x,y,w,height,qp,last,nz=h[:8]
    m=w.bit_length()+height.bit_length()-2;norm=m%2;sh=5-m//2
    step=np.ldexp([[40,45,51,57,64,72],[57,64,72,80,90,102]][norm][(qp+1)%6],(qp+1)//6+sh-norm-7)
    d=lamb[p,x//128,y//128];weight=step**2*(2.**(norm-2*sh))/d
    cm.append([step,d,weight])
 m=np.array(cm)
 h=np.array([z[0]for z in grid]);ray=np.concatenate([t for z,t in grid]);start=np.cumsum(h[:,3]*h[:,4])-h[:,3]*h[:,4]
 first=np.where(a[:,13]==1)[0];end=np.r_[first[1:]-1,len(a)-1]
 v=np.array([idx.get(tuple(t),-1)for t in a[first,:3]])
 ok=v>=0;v=v[ok];first=first[ok];end=end[ok];pos=a[first];j=pos[:,6];r=pos[:,7]
 assert (h[v,3:5]==pos[:,3:5]).all()and(h[v,6]==pos[:,5]).all()and (ray[start[v]+j,6]==r).all()
 q,iy,src=ray[start[v]+r,3:6].T
 assert (np.abs(q)>=1).all()and np.all(np.minimum(np.abs(q),7)==a[end,13])and np.all(a[end,17]==(np.abs(q)>7))
 level=np.abs(q);state=pos[:,8];step,lam,weight=m[v].T
 err=np.sign(q)*(src-iy)/step
 if final:
    ee=np.fromfile(wdir(k,3)/'errors.bin','<i4')
    assert len(ee)==len(ray)
    err=np.sign(q)*ee[start[v]+r]/step
 result=dict(bid=v,j=j,r=r,q=q,st=state,lev=level,y=iy,src=src,delta=err,step=step,price=lam,weight=weight,ctx=pos[:,12],M=b[first,18],O=b[first,19],sigctx=pos[:,9],ix=pos[:,14])
 for t,n in enumerate('poc x y0 w h qp L nz intra curve pc sbt ibc merge aff type'.split()):result[n]=h[v,t]
 for i,t in enumerate(['raw','w1','j3']):
    d,c=(a,15)if not i else(a if i==1 else b,16)
    result['s'+t]=d[first,c-5];result['g'+t]=d[first,c];result['t'+t]=d[end,c]
    result['p'+t]=d[np.maximum(end-1,first),c]
 fn.parent.mkdir(exist_ok=True)
 np.savez(fn,**result)
 print(k,len(h),len(q),int(h[:,7].sum()),'max err',round(np.abs(err).max(),2),'weight',weight.mean().round(3),flush=True)
 return result
def risk(x,I):
 err=x['delta'];p=x['weight'];w=np.bincount(I,p);g=np.bincount(I,err*p)
 return np.sum(g*g/(w+1.e-7))
def point(k):
 x=events(k);Z=load(wdir(k,3)/'meta.json')['bits'];w=x['weight'];err=x['delta'];l=x['lev'];s=x['st']&1;last=x['j']==x['L'];u=np.minimum(l,4)-1+4*s+last*8
 print(k,'proxy',*[round(100*risk(x,y)/Z,3)for y in [s*0,l.clip(max=4),u,u+16*x['ctx'],u+16*x['M']+16*64*x['O']]])
 for key in ('sraw','sw1','sj3','graw','gw1','gj3','traw','tw1','tj3'):
    feat=(x[key]//64)+1;yy=u+16*feat
    print(key,round(100*risk(x,yy)/Z,3), 'level1.e0',*[round(np.sum(err[a]*w[a])/max(np.sum(w[a]),1),3) if a.sum()>25 else None for d in range(9)for a in [(u==0)&(feat==d)]])
if __name__=='__main__':
 for k in dev:point(k)
