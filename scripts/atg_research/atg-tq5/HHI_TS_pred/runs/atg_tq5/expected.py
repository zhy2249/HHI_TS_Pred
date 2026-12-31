from recombine import *
def expected(k):
 meta=list(word(k));x=full(k);a=wdir(k,3);out=a/'check';out.mkdir(exist_ok=True)
 base=load(wdir(k,0)/'meta.json')
 orig=raw(k);rec=plane(k,wdir(k,0)/'rec.yuv')
 q=x['q'];rawrow=x['sraw'];non=q!=0
 patterns={'F1':np.where(non,2,np.where(rawrow>=128,1,-1)),'F2':np.where(non,2,-1),'W1row':np.where(non,2,np.where(x['sw1']>=128,1,-1)),'last':np.where(non,2,np.where(x['j']<=x['L'],0,-1))}
 assert ((x['sj3']>=128)==(rawrow>=128)).all()
 roots=np.stack(list(patterns.values()))*x['d'][None,:]
 delta=synthesis(k,roots.clip(-32767,32767))
 diag=measure(k,delta,list(patterns.keys()))
 z=[]
 for row,i in zip(diag,range(len(patterns))):
    c=rec.copy();calc=np.zeros_like(c);cursor=0;bitsEq=0.;binCount=0
    ls=multipliers(k)
    parts=np.zeros(3);touched=set()
    for h,y in meta:
        p,b,j,w,r=h[:5];key=(p,slice(j,j+r),slice(b,b+w));n=w*r
        assert not calc[key].any()
        calc[key]=1
        adj=delta[i,cursor:cursor+n].astype(np.int32).reshape(r,w);shift=np.sign(adj)*((np.abs(adj)+4)>>3)
        c[key]=np.clip(c[key]+shift,0,1023)
        d=orig[key];a0=rec[key];a1=c[key];gain=int(((d-a0)**2-(d-a1)**2).sum())
        parts[p]+=gain/ls[p,b//128,j//128]
        bitsEq+=gain/ls[p,b//128,j//128]
        cursor+=n
    assert cursor==len(q)
    sse=[int(np.sum(e*e,dtype='i8'))for e in orig-c];baseSSE=base['sse']
    assert sum(sse)-sum(baseSSE)==row['deltaSSE']
    assert abs(100*bitsEq/load(wdir(k,3)/'meta.json')['bits']-row['eq'])<1e-7
    if i<=1:synced(out/(row['method']+'.i16'),c.astype('<i2').tobytes())
    z.append(dict(key=k,role='dev'if k in dev else'transfer',method=row['method'],blocks=len(meta),pixels=len(q),nz=int(non.sum()),explicit0=int((~non&(rawrow>=0)).sum()),marked=int((~non&(rawrow>=128)).sum()),changed=int((c!=rec).sum()),maxcoef=int(np.max(abs(roots[i]))),base_sse=sum(baseSSE),out_sse=sum(sse),dSSE=row['deltaSSE'],dPSNR_Y=float(np.mean(10*np.log10(np.array(baseSSE)/sse))),eqBits=bitsEq,intra=parts[0],inter=parts[1]+parts[2],vs_current_eq_pct=100*bitsEq/base['bits'],**{f'vs_g{g}_eq_pct':100*bitsEq/load(wdir(k,g)/'meta.json')['bits']for g in [2,3]},sha_y=hashlib.sha256(c.astype('<i2').tobytes()).hexdigest()))
 return z
if __name__=='__main__':
 with cf.ThreadPoolExecutor(2)as pool:rows=[q for v in pool.map(expected,dev+test)for q in v]
 write(V/'local.csv',rows)
 for q in rows:
    if q['method'] in ['F1','F2']:print(q['key'],q['method'],*[round(q[key],6)for key in ('dPSNR_Y','eqBits','vs_g3_eq_pct','intra','inter')])
