from menu import *
def stats(k,x):
 v,z=collapse(x);n=charge(k)-24;scale=100/int(cat[k]['bits'])
 c=z[:,2]//128+(z[:,3]//128)*((int(source_width[k])+127)//128)
 groups=np.array([np.bincount(c.astype(int),r,minlength=n)for r in v.T]).T
 print(k,len(z),'ctu partial',np.round(groups.clip(0).sum(0),1),'best',round(groups.max(1).sum(),1),'sum',np.round(groups.sum(0),1))
 for prof in [[0,1],[0,2],[0,3],[0,1,2,3],[0,1,3,6],[0,1,2,3,4,5,6]]:
    mat=groups[:,prof];g=mat.max(1)
    print(acts[prof],np.round([scale*(g.sum()-np.log2(len(prof))*n-24),scale*(v[:,prof].max(1).sum()-24),scale*(np.sum(np.maximum(g-np.log2(len(prof)-1),0))-n-24)],3))
if __name__=='__main__':
 for k in keys:stats(k,capture(k,'final'in sys.argv))
