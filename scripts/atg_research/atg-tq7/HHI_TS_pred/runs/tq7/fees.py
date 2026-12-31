from oracle7 import *
def fees(k,tag,partial=False):
 d=O/tag/k;names=load(d/'names.json');N=len(names)
 if not partial:assert (d/'ok.json').is_file()
 txt=(d/'oracle.csv').read_text().splitlines()[1:]
 if partial:txt=txt[:(len(txt)-1)//N*N]
 if len(txt)==0:return []
 raw=np.array([r.split(',')for r in txt],dtype=float).reshape(-1,N,8)
 assert np.all(raw[:,:,5]==np.arange(N))and np.all(raw[:,:,:5]==raw[:,0:1,:5])
 keys,rev,n=np.unique(raw[:,0,0].astype(int),return_inverse=True,return_counts=True)
 def ag(v):return np.stack([np.bincount(rev,w)/n for w in v.T],axis=1)
 g=(raw[:,0:1,6]-raw[:,:,6])/raw[:,0:1,4];gain=ag(g)
 I=ag(raw[:,:,2])[:,0];T=ag(raw[:,:,1])[:,0];apply=ag(raw[:,:,3])[:,0]
 den=load(wdir(k,0)/'meta.json')['bits']
 rows=[]
 for j,name in enumerate(names):
    v=gain[:,j]
    row=dict(k=k,mode=name,events=len(rev),mapped=len(keys),repeated=sum(n>1),active=np.count_nonzero(v),win=sum(v>0),lost=sum(v<0),bits=den,G=v.sum(),eq=v.sum()*100/den,first=v[T==0].sum()*100/den,inter=v[I==0].sum()*100/den,bif=v[apply==1].sum()*100/den,positive=100*np.maximum(v,0).sum()/den,negative=100*np.minimum(v,0).sum()/den)
    rows.append(row)
 if not partial:
    write(d/'bills.csv',rows)
    write(d/'units.csv',[dict(id=j,n=n[h],intra=int(I[h]),poc=int(T[h]),bif=int(apply[h]),lam=agval,**{name:gain[h,k]for k,name in enumerate(names)})for h,(j,agval)in enumerate(zip(keys,ag(raw[:,:,4])[:,0]))])
 return rows
if __name__=='__main__':
 for k in test:
    a=fees(k,'train','partial'in sys.argv)
    if not a:continue
    print(k,a[0]['events'],a[0]['mapped'])
    for p in a:
        if p['mode'].startswith(('all_split','raw_split','all_three')):print(p['mode'],*(round(p[g],4)for g in ['eq','first','inter','bif']))
