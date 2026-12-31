from physics11 import *
from scipy.optimize import least_squares
def derived():
    param=json.loads((folder/'fit.json').read_text())
    arr=rows(folder/'strata.csv')
    a,p,y,q,m,o,e,k,ok=layout(13)
    mask=ok&(e<=6)&(k>=1)&(k<=7)
    idx=((e*7+k-1)*6+o)[mask];shape=(7,7,6)
    def total(x):return np.bincount(idx,x[mask],minlength=294).reshape(shape)
    h=total(p*(1-p));t=total(y-p)
    E,K,O=np.indices(shape)
    def center(x):return x-np.sum(x*h,2,keepdims=True)/np.maximum(np.sum(h,2,keepdims=True),1e-8)
    def slope(r):
        alpha,u,v=np.exp(r)
        return u/(alpha+E+K)-v
    def obj(r):return ((center(O)*slope(r)-center(t/(h+1e-9)))*np.sqrt(h**2/(h+16))).ravel()
    z=least_squares(obj,np.log([4,1,.1]),bounds=(-5,5))
    alpha,u,v=np.exp(z.x);x=slope(z.x)
    yi=np.rint((u/(alpha+np.arange(13))-v)*1024).astype('i')
    yo=np.rint((center(O)-O)[:,:,0]*x[:,:,0]*1024).astype('i')
    simple=np.rint((center(O)-O)[:,:,0]*param['linear']*1024).astype('i')
    details={'alpha':alpha,'u':u,'v':v,'zero':u/v-alpha,'scale':1024}
    cell=[];evid=[]
    for g in [0,10]:
        a=np.memmap(R/f'fit/{g}.u16','<u2',mode='r').reshape(-1,241)
        p=(a[:,1]+.5)/512;y=a[:,240].astype(float)
        q=np.fromfile(R/('teach'if g==0 else 'cues/model')/f'{g}.f32','<f4')
        use=(a[:,48]>0)&(a[:,50]>0)&(a[:,13]>0)
        if g:use&=(a[:,146]<=2)&(a[:,146]>0)&(a[:,151]==0)
        s=a[:,191].astype('i')-32;b=(a[:,80]+a[:,81]).astype('i')
        band=a[:,40]+a[:,41];assert np.max(band[use])<18
        code=a[:,0] if g==0 else (9+a[:,146]+2*(a[:,5]>1))
        addr=((code*2+a[:,2])*18+band)[use].astype('i')
        assert addr.max()<504 and addr.min()>=0
        w=(p*(1-p))[use];x=np.column_stack((s[use],b[use])).astype('f8')
        mu=np.zeros((504,2));mass=np.bincount(addr,w,minlength=504)
        for j in range(2):
            mu[:,j]=np.bincount(addr,w*x[:,j],minlength=504)/np.maximum(1e-9,mass)
            x[:,j]-=mu[addr,j]
        M=x.T@(x*w[:,None]);ry=x.T@(y-p)[use];rq=x.T@(q-p)[use]
        dy=np.linalg.solve(M,ry);dq=np.linalg.solve(M,rq)
        evid.append(dict(group=g,n=len(x),mean_scale=round(float(s[use].mean()),4),mean_band=round(float(b[use].mean()),4),label_scale=dy[0],label_band=dy[1],teacher_scale=dq[0],teacher_band=dq[1]))
        cell.append((M,ry,mu))
    F=np.zeros((3,3));r=np.zeros(3)
    for j,(M,c,mu) in enumerate(cell):
        F[np.ix_([j,2],[j,2])]+=M;r[[j,2]]+=c
    coeff=np.rint(256*np.linalg.solve(F,r)).astype('i')
    us=cell[0][2]+cell[1][2]
    off=np.rint(us*np.c_[np.where(np.arange(504)<360,coeff[0],coeff[1]),np.full(504,coeff[2])]).astype('i')
    details['geometry']=coeff.tolist()
    details['angular']=param['orientation'];details['entries']=int(np.sum(np.any(off!=0,1)))
    def line(v):return ','.join(map(str,np.asarray(v).reshape(-1)))
    val=lambda d:'{'+line(d)+'}'
    src=r'''#pragma once
#include <cstdint>
#include <algorithm>
#include <cstdlib>
namespace aperture {
'''
    for Name,q in [('growth',yi),('balance',yo),('slope',coeff),('offset',np.sum(off,1)),('orientation',param['orientation'])]:
        assert np.max(np.abs(q))<32768
        src+='inline constexpr int16_t '+Name+'[]='+val(q)+';\n'
    src+='#if defined(E11_MEASURE)\nstatic constexpr int16_t surface[]='+val(off[:,0])+';\nstatic constexpr int16_t flat[]='+val(simple)+';\n#endif\n'
    src+=r'''
inline int slope32(int x,int y){
   const int d=x+y+1;
   return ((x>y)-(x<y))*((std::abs(x-y)*32+d/2)/d);
}
template<unsigned P>
inline int node(int group,int ctx,int inter,int plane,int axis,int reverse,int area,int left,int above,int bandwidth){
   if(!left||!above)return 0;
   if(group==10&&(axis<1||axis>2||reverse))return 0;
   const int c=group==0?ctx:9+axis+2*(plane>1);
   const int code=(2*c+inter)*18+area;
   if(unsigned(code)>=504u)return 0;
   const int x=(2*area-left-above)*slope[group==10];
   const int y=bandwidth*slope[2];
#if defined(E11_MEASURE)
   if((P&3)==1)return (x-surface[code]+2)>>2;
   if((P&3)==2)return (y+surface[code]-offset[code]+2)>>2;
#endif
   return P&3 ? (x+y-offset[code]+2)>>2 : 0;
}
template<unsigned P>
inline int spectral(int group,int x,int y,int u,int v,int occupied,int mass,int k,int edge){
   if(edge||x<=0||y<=0||u<=0||v<=0)return 0;
   int d=0;
   if(P&4){
      int e=mass-occupied;
      if(group==13&&unsigned(e)<=6&&unsigned(k-1)<=6&&unsigned(occupied)<6){
         int pos=7*e+k-1;
#if defined(E11_MEASURE)
         if(P&16)d=(LINEAR*occupied+flat[pos]+8)>>4;
         else
#endif
         d=(growth[e+k-1]*occupied+balance[pos]+8)>>4;
      }
   }
   if(P&8){
      --x;--y;--u;--v;
      int i=2*(group==13);
      d+=(orientation[i]*slope32(x,y)*slope32(u,v)+512)>>10;
      d+=orientation[i+1]*((x==0)-(y==0))*((u==0)-(v==0));
   }
   return d;
}
}
'''.replace('LINEAR',str(round(param['linear']*1024)))
    print(evid,details,flush=True)
    write(folder/'Aperture.h',src);write(folder/'limit.json',json.dumps(details,indent=2))
    dump(folder/'exposure.csv',evid);sync()
if __name__=='__main__':derived()
