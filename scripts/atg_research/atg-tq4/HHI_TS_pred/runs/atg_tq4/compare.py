from group import *
def summarize(k,f):
 x,z=data(k,f);ref,opt,o=matrix(x)
 b,idx,rho,agg=aid(x,z)
 gains=100/int(cat[k]['bits'])
 choices=np.stack([agg(b-c)for c in o.T]).T
 print(k,'base',round((ref-b).sum()*gains,3),'uniform',np.round(choices.sum(0)*gains,3))
 mat=[]
 for suffix in [np.array([0,1]),np.array([0,5]),np.array([0,5,7,9]),np.arange(o.shape[1])]:
    d=choices[:,suffix];tag=suffix[0]
    group=d.max(1)
    print(suffix,'ctu',round(group.sum()*gains,3),'paid',round((group.sum()-len(group)*np.log2(len(suffix)))*gains,3))
 for u in np.unique(rho.round(2)):
    g=choices[rho.round(2)==u].sum(0)
    print(u,np.round(g*gains,3))
if __name__=='__main__':
 for k in keys:
    if (R/'pitch'/k/'receipt.json').exists():summarize(k,'pitch')
