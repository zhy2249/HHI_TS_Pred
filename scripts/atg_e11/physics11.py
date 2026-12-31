"""Physical diagnostics. No fitted data outside the 21 declared training windows."""
from common11 import *
import math,numpy as np
from collections import Counter
folder=R/'physics'
def profile():
    save=[]
    for g in [0,10,12,13,16]:
        z=R/('teach'if g==0 else 'cues/model')/f'{g}.lgb'
        used=[j for j in range(512)if j not in {100,101,104,106,107,108,109,110,111,204,207,228,239,*range(112,128),*range(321,328)}]
        c=Counter()
        for line in z.read_text().split('Tree=')[1:]:
            b=dict(x.split('=',1)for x in line.split('\n\n')[0].splitlines()if '='in x)
            for u,v in zip(b['split_feature'].split(),b['split_gain'].split()):c[used[int(u)]]+=float(v)
        for f,v in c.most_common(15):save.append(dict(group=g,feature=f,gain=v,fraction=v/sum(c.values())))
    dump(folder/'indications.csv',save)
def angular(a):
    x,y,u,v=[a[:,k].astype('i')-1 for k in (139,140,141,142)]
    # Axial quadrupole and the special zero-frequency axes. Both change sign on a swap.
    def ratio(z,d):return (np.sign(z)*((32*np.abs(z)+d//2)//d)).astype('i')
    def axis(x,y):return (x==0).astype('i')-(y==0).astype('i')
    r=ratio(x-y,1+x+y);s=ratio(u-v,1+u+v)
    return np.c_[r*s/1024.,axis(x,y)*axis(u,v)]
def layout(g):
    a=np.memmap(R/f'fit/{g}.u16','<u2',mode='r').reshape(-1,241)
    p=(a[:,1]+.5)/512
    y=a[:,240].astype(float)
    teacher=np.fromfile(R/f'cues/model/{g}.f32','<f4').astype(float)
    m=a[:,143].astype('i');o=a[:,144].astype('i')
    k=a[:,130].astype('i');e=m-o
    ok=(a[:,135]==0)&(a[:,13]>0)&(a[:,137]>0)&(a[:,138]>0)
    assert np.min(e)>=0 and np.max(o)<=5 and np.all(a[ok,139:143]>0)
    return a,p,y,teacher,m,o,e,k,ok
def controlled(g,a,p,q,r,feature,h,keys):
    # FWL residualization. Separate stratum constants and true prediction loss.
    key=np.zeros(len(r),np.int64)
    for col in keys:
        key=key*(1+int(col.max()))+col
        if int(key.max())>10000000000:key=np.unique(key,return_inverse=True)[1].astype('int64')
    k=np.unique(key[h],return_inverse=True)[1].reshape(-1)
    x=feature[h];w=p[h]*(1-p[h])
    c=np.bincount(k,w)
    xx=x-np.bincount(k,x*w)[k]/c[k];v=w@(xx**2)
    return dict(group=g,n=len(x),strata=len(c),information=v,teacher=xx@(q[h]-p[h])/v,slope=xx@(r[h]-p[h])/v)
def fit():
    from scipy.optimize import least_squares
    folder.mkdir(exist_ok=True)
    profile();state=[];con=[];joint=[];summary={}
    a,p,y,q,m,o,e,k,ok=layout(13)
    mask=ok&(e<=6)&(k>=1)&(k<=7)
    idx=((e*7+k-1)*6+o)[mask];shape=(7,7,6)
    def total(x):return np.bincount(idx,x[mask],minlength=294).reshape(shape)
    cnt=total(np.ones(len(m)));h=total(p*(1-p));t=total(y-p)
    t1=total(q-p);base=total(p)
    E,K,O=np.indices(shape)
    def center(x):return x-np.sum(x*h,2,keepdims=True)/np.maximum(np.sum(h,2,keepdims=True),1e-8)
    def surface(par):
        A,B,l,scale=np.exp(par)
        return scale*center(np.log(A+E+l*O+K)-np.log(B+O))
    def error(params,r):return ((surface(params)-center(r/(h+1e-9)))*np.sqrt(h**2/(h+16))).ravel()
    target=least_squares(error,np.log([1,3,1,.33]),args=(t,),bounds=(-5,5),max_nfev=600)
    pars=np.exp(target.x);pred=surface(target.x)
    assert target.success
    rho=pars[1]*pars[2]-pars[0]
    # A competing prediction assumes occupancy always increases the tail, ignoring its stopping evidence.
    d0=least_squares(lambda b:(np.sqrt(h)*(center(O)*b[0]-center(t/(h+1e-9)))).ravel(),[0])
    summary['occupancy']=[float(v)for v in pars];summary['change']=rho;summary['linear']=float(d0.x[0])
    v=cnt>0
    score=np.rint(np.clip(pred*64,-96,96)).astype('i')
    for i,j,r in zip(*np.where(v)):
        n=cnt[i,j,r]
        state.append(dict(excess=i,gate=j+1,occupied=r,n=int(n),raw=base[i,j,r]/n,actual=(base+t)[i,j,r]/n,teacher=(base+t1)[i,j,r]/n,tilt=pred[i,j,r],score=score[i,j,r]))
    extra=np.zeros((7,7,6),'i')
    extra[:]=np.rint(64*summary['linear']*center(O)).astype('i').clip(-96,96)
    for z,cond in [(0,e==0),(1,e==1),(2,(e>=2)&(e<=3)),(4,(e>=4)&(e<=6))]:
        sub=controlled(13,a,p,q,y,o,mask&cond&(k==1),[a[:,0],a[:,1]//16,a[:,2],a[:,5],a[:,131],e,a[:,13]//4,a[:,169]])
        con.append(dict(family='tail',band=z,**sub))
    angular_weight=[]
    for g in [12,13]:
        a,p,y,q,m,o,e,k,ok=layout(g)
        d=angular(a);keep=ok
        w=p*(1-p);x=d[keep]
        C=x.T@(x*w[keep,None]);rhs=x.T@(y-p)[keep]
        reg=np.linalg.solve(C+np.eye(2)*24,rhs)
        print('directions',g,reg)
        angular_weight+=list(np.rint(reg*64).astype(int))
        for axis,x in enumerate(d.T):
            controls=[a[:,0],a[:,2],a[:,5],a[:,131],a[:,1]//32,a[:,169],a[:,130]]
            con.append(dict(family='angular',band=axis,**controlled(g,a,p,q,y,x,keep,controls)))
    summary['orientation']=[int(u)for u in angular_weight]
    def line(v):return ','.join(map(str,v.reshape(-1)))
    src='''#pragma once
#include <cstdint>
#include <algorithm>
#include <cstdlib>
namespace density11 {
static constexpr int8_t law[294]={'''+line(score)+'''};
static constexpr int linear[294]={'''+line(extra)+'''};
static constexpr int angular[4]={'''+line(np.asarray(angular_weight))+'''};
inline int direction(int x,int y){
  int d=x+y+1;
  return ((x>y)-(x<y))*((std::abs(x-y)*32+d/2)/d);
}
inline int term(int g,int x,int y,int u,int v,int e,int o,int k,int policy){
  int d=0;
  if((policy&1)&&g==13&&e<=6&&e>=0&&k>0&&k<=7){
    int index=((e*7+k-1)*6+o);d+=(policy&4?linear[index]:int(law[index]));
  }
  if(policy&2){
     int j=2*(g==13);
     int z=angular[j]*direction(x,y)*direction(u,v);
     d+=((z+512)>>10)+angular[j+1]*(int(x==0)-int(y==0))*(int(u==0)-int(v==0));
  }
  return d;
}
}
'''
    dump(folder/'strata.csv',state);dump(folder/'controlled.csv',con)
    write(folder/'Density.h',src);write(folder/'fit.json',json.dumps(summary,indent=2));sync()
    print(summary)
if __name__=='__main__':fit()
