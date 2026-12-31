from surface import *
def run():
 rows=[];counts=[]
 for k in dev+test:
    x=full(k);D=x['d'].astype(float);e=x['e'];w=x['w']*100/load(wdir(k,3)/'meta.json')['bits']
    g=w*D*e;h=w*D*D
    b=(x['sraw']>=128)&(x['q']==0)
    cols={'support':(x['q']!=0)*1,'zero':(x['q']!=0)*1+(x['sraw']>=0)*2,
    'O':(x['q']!=0)*10+x['O']+1,'MO':(x['q']!=0)*1000+(x['M']+1)*10+x['O']+1}
    counts.append(dict(key=k,role='dev'if k in dev else'transfer',count=int(b.sum()),proxy_gain=float(g[b].sum()/2),Hmark=h[b].sum(),Gmark=g[b].sum()))
    for name,c in cols.items():
        z=c*2+b;A=np.bincount(z,g,minlength=5000).reshape(-1,2);H=np.bincount(z,h,minlength=5000).reshape(-1,2)
        assert len(A)==2500
        for j in np.where(H.sum(1)>0)[0]:
            rows.append(dict(key=k,split=name,cell=j,g0=A[j,0],g1=A[j,1],h0=H[j,0],h1=H[j,1]))
 write(V/'density.csv',rows)
 effects=[]
 for name in cols:
    def aggregate(keys):
        v=np.zeros((2500,4))
        for a in rows:
            if a['split']==name and a['key']in keys:v[a['cell']]+=np.array([a[k]for k in ['g0','g1','h0','h1']])/len(keys)
        return v[:,:2],v[:,2:]
    a,h=aggregate(dev);valid,r=aggregate(test)
    u=a/(h+1e-12);v=a.sum(1)/(h.sum(1)+1e-12)
    def objective(g,b,w):return float((2*w*g-b*w*w).sum())
    raw=objective(a,h,v[:,None]);full0=objective(a,h,u)
    # Unobserved training splits back off to the base group's prediction.
    z=np.where(h>1.e-10,u,v[:,None]);alt=objective(valid,r,z);orig=objective(valid,r,v[:,None])
    row=dict(group=name,base_dev=raw,split_dev=full0,diff_dev=full0-raw,base_transfer=orig,split_transfer=alt,diff_transfer=alt-orig)
    print(name,*['%+.6f'%s for s in list(row.values())[1:]])
    effects.append(row)
 write(V/'conditional.csv',effects);write(V/'mark.csv',counts)
 for v in counts:print(v['key'],round(v['proxy_gain'],5))
if __name__=='__main__':run()
