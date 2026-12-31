from pointlog import *
def tangent(k):
 x,e,w,m,s=pxy(k)
 val=np.abs(x[:,16])/x[:,17]
 idx=x[:,0].astype(int)-1
 u=(x[:,10]==x[:,11]).astype(float)
 expand=lambda a:np.bincount(idx,a)[idx]
 E=expand(val**2)
 q=expand(u*val)
 y=val
 bits=int(cat[k]['bits'])
 for j,d in enumerate([u,u-1/x[:,9],u-y*q/E,u-y/expand(y)]):
    print('mode',j,'opt',round(float(-(w*e)@d/(w*d)@d),3)if False else round(float(-(w*e)@d/((w*d)@d)),3),'gain',np.round([100*(-2*alpha*(w*e)@d-alpha**2*((w*d)@d))/bits for alpha in [.0625,.125,.25]],4))
 if True:
    for alpha in [1/8,1/4]:
       z=(y-alpha*u)*np.sqrt(E/expand((y-alpha*u)**2))
       delta=z-y
       f=100*(w*(2*delta*e-delta*delta))/bits
       print(alpha,f.sum().round(4),[(n,f[g].sum().round(4))for n,g in [('low',1/w<.26),('high',1/w>.36)]])
if __name__=='__main__':
 for k in keys:print(k);tangent(k)
