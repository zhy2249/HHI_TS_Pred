from pointlog import *
def analyse(k):
 x,e,w,m,s=pxy(k)
 B=int(cat[k]['bits'])
 start=x[:,10]==x[:,11];dc=x[:,11]==0
 new=(np.r_[0,x[:-1,0]]!=x[:,0])|(np.r_[-1,x[:-1,11]]//16!=x[:,11]//16)
 near=x[:,12];K=x[:,9]
 rho=1/w
 for name,tag in [('any',np.ones(len(x),bool)),('small',rho<.26),('large',rho>.36)]:
    if not tag.any():continue
    print(name,end=' ')
    for z in [start&dc,start&~dc&(m==1),start&~dc&(m>1),~start&new,~new]:
        a=z&tag
        u=w[a]@e[a];v=w[a].sum()
        print((len(e[a]),round(float(u/max(1,v)),2),round(float(100*u*u/max(1,v)/B),3)),end=' ')
    print()
if __name__=='__main__':
 for k in keys:print(k);analyse(k)
