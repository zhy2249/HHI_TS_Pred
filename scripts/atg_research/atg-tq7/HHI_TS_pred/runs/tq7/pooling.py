from fees import *
def show(k,tag,partial=False):
 d=O/tag/k;names=load(d/'names.json');N=len(names)
 txt=(d/'oracle.csv').read_text().splitlines()[1:]
 if partial:txt=txt[:(len(txt)-1)//N*N]
 if len(txt)==0:return
 u=np.array([r.split(',')for r in txt],float).reshape(-1,N,8);keys,rev,n=np.unique(u[:,0,0].astype(int),return_inverse=True,return_counts=True)
 def ag(v):return np.stack([np.bincount(rev,w)/n for w in v.T],axis=1)
 g=ag((u[:,0:1,6]-u[:,:,6])/u[:,0:1,4])
 B=load(wdir(k,0)/'meta.json')['bits'];a=np.array([h for h,q in block7(k)])[keys];area=a[:,3]*a[:,4]
 for t in [16,64,128,256,512,1024]:
    r=g[area>=t]
    print(k[:3],t,len(r),'free',round(100*r.max(1).sum()/B,4),'ep',round(max(100*(np.maximum(0,r).sum(0)-len(r))/B),4),'tri',round(max(100*(np.maximum(r-1,0).sum(0)-len(r))/B),4),'best',names[np.argmax(np.maximum(0,r).sum(0))])
if __name__=='__main__':
 for k in test:show(k,'train',True)
