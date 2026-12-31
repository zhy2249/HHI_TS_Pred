from edge7 import *
def prepare(k):
 z=np.load(cd(k)/'signs.npz');a=z['a'];x=z['x'];N=len(a)
 assert np.max(a[:,5])<=4
 idx=np.repeat(np.arange(N),a[:,6]);base=np.cumsum(a[:,6])-a[:,6]
 shift=x[:,7]+x[:,11]-x[:,8]-x[:,12]
 last=x[:,7]+x[:,11]-x[:,6]-x[:,10]
 grad=x[:,9]+x[:,13]-x[:,8]-x[:,12]
 k1=x[:,7]-x[:,8];k2=x[:,11]-x[:,12]
 # real-valued boundary quantities in half-sample sums
 p=(x[:,8]-x[:,12]);w=x[:,7]-x[:,11]
 s=x[:,2:6];a1=x[:,1];r=np.zeros((len(x),16),'i2');M=a[idx,5]
 for k0 in range(16):
    h=a1.copy()
    for j in range(4):
        h-=s[:,j]*2*((k0>>np.maximum(M-j-1,0))&1)
    r[:,k0]=h
 return a,x,idx,base,shift,last,grad,p,w,r
def scores(z,t,metric='abs'):
 a,x,idx,base,*_,r=z
 c=np.zeros((len(a),16),'i4')
 for j in range(16):
    g=np.abs(r[:,j].astype('i4')-t)
    if metric=='sse':g=g*g
    if metric=='sat':g=np.minimum(g,24)
    if metric=='hub':g=g+np.maximum(g-8,0)
    c[:,j]=np.add.reduceat(g,base)
 return c
def residual(a,c):
 m=a[:,5];pos=a[:,11];v=np.zeros(len(m),int)
 for j in range(1,5):
    p=np.flatnonzero(m==j)
    bits=c[p,:1<<j]
    for i in range(j):
        step=j-i-1;q=pos[p]>>(step+1)
        block=bits.reshape(len(p),1<<i,2<<step)[np.arange(len(p)),q]
        v[p]=2*v[p]+(((block.argmin(axis=1)^pos[p])>>step)&1)
 return v
def cost(a,v):
 S=np.zeros(4);N=np.zeros(4)
 for i in range(4):
    m=a[:,5];active=m>i;k=(1-a[:,8])*2+(i<a[:,10])
    bit=(v>>np.maximum(m-i-1,0))&1
    N+=np.bincount(k[active],minlength=4)
    S+=np.bincount(k[active],bit[active],minlength=4)
 p=S/N;h=-(S*np.log2(p)+(N-S)*np.log2(1-p))
 return h,np.column_stack([N,S,p])
def run(k):
 z=prepare(k);a,x,idx,base,g,d,j,p,w,r=z
 h,r0=cost(a,residual(a,scores(z,x[:,0])))
 res=[];den=rawinfo(k)['bits']
 if k==learn[1]:print('Initial',r0,flush=True)
 for name,u in [('base',None),('flat',0),('1/4',.25),('1/2',.5),('3/4',.75),('fit',.5),('tan',.5),('tilt',.5),('both',.5),('half',.5),('max',.5),('weak',.5),('floor',.5)]:
    if name=='base':t=x[:,0]
    else:
        t=g+d*u
        if name=='fit':t=g*.75+d*.25
        if name=='tan':t=g+d*.25+j*.25
        if name=='tilt':t=g+d*.5+j*.5
        if name=='both':t=g*.75+d*.25+j*.25
        if name=='half':t=g*.5+d*.125
        if name=='max':t=g+np.clip(d,-8,8)
        if name=='weak':t=g+np.clip(d*.5,-12,12)
        if name=='floor':t=g+np.clip(d*.5,-12,12)+np.clip(j*.25,-12,12)
        t=(np.sign(t)*np.floor((abs(t)+1)/2)).astype('i4')
    for metric in (['abs','hub','sse']if name in ['base','1/2','both']else ['abs']):
        c=scores(z,t,metric);v=residual(a,c);alt,u0=cost(a,v)
        res.append(dict(k=k,mode=name+metric,bits=den,eq=100*(h-alt).sum()/den,**{'g'+str(i):float(q)for i,q in enumerate((h-alt)*100/den)}))
 print(k,'best',[(t['mode'],round(t['eq'],3))for t in sorted(res,key=lambda v:-v['eq'])[:3]],flush=True)
 return res
if __name__=='__main__':
 with cf.ProcessPoolExecutor(5)as pool:ds=list(pool.map(run,dev7+learn))
 write('directions.csv',sum(ds,[]))
 for z in zip(*ds):
    print(z[0]['mode'],np.round([np.mean([q['eq']for q in z[5:]]),np.mean([q['eq']for q in z[:5]])]+[q['eq']for q in z[:5]],4))
