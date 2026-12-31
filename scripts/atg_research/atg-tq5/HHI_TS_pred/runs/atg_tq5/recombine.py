from surface import *
def synthesis(k,vec):
 blocks=list(word(k));starts=np.r_[0,np.cumsum([h[3]*h[4]for h,y in blocks])]
 lens=np.diff(starts);nmodel=len(vec);a=wdir(k,3)
 flat=np.concatenate([vec[:,i:j].ravel()for i,j in zip(starts,starts[1:])]).astype('<i4')
 with tempfile.TemporaryDirectory(dir=V)as w:
    w=P(w)
    with (w/'coeff.bin').open('wb')as fp:
        for i,(h,y)in enumerate(blocks):
            fp.write(struct.pack('<7i',*h[:5],h[6],nmodel));fp.write(flat[starts[i]*nmodel:starts[i+1]*nmodel].tobytes())
    codec.decoded(V/'bank/Bank',a/'stream.bin',w,case(k)['hashes'],'bank',w/'rec.yuv')
    assert sha(w/'rec.yuv')==load(a/'meta.json')['rec']
    p=np.fromfile(w/'pulse.bin','<i2')
 assert len(p)==len(flat)
 delta=np.empty((nmodel,starts[-1]),np.int16)
 for i,(h,y)in enumerate(blocks):delta[:,starts[i]:starts[i+1]]=p[starts[i]*nmodel:starts[i+1]*nmodel].reshape(nmodel,-1)
 return delta
def versions(x):
 q=x['q'];non=q!=0;v=x['j']<=x['L'];n=non.astype(int)
 common=3*n-1
 val=dict(uniform=np.full(len(q),0),support=common,onlyNZ=2*n,tail=np.where(non,2,np.where(v,0,-1)),level=common+(abs(q)>=3),occ=np.where(non,2,np.where(x['O']>=2,1,-1)))
 for z in ('raw','w1','j3'):
    gt=x['g'+z];sg=x['s'+z];zero=np.where(sg>=384,2,np.where(sg>=128,1,-1))
    nz=np.where((gt<0)|(gt>=320),3,2)
    val['sig'+z]=np.where(non,2,zero)
    val['pair'+z]=np.where(non,nz,zero)
    val['discrete'+z]=np.where(non,2,np.where(sg>=128,1,-1))
    val['half'+z]=np.where(non,2,np.where(sg>=128,1,0))
 return val
def calc(k):
 x=full(k);v=versions(x);direction=np.stack(list(v.values()))*x['d'][None,:]
 print(k,'max',np.max(np.abs(direction)),flush=True)
 delta=synthesis(k,direction.clip(-32767,32767));np.save(V/f'pixel_{k}.npy',delta)
 m=measure(k,delta,list(v.keys()))
 return m
def run():
 with cf.ThreadPoolExecutor(2)as pool:a=[r for q in pool.map(calc,dev)for r in q]
 write(V/'pixel.csv',a)
 for n in dict.fromkeys(t['method'] for t in a):
    y=[z for z in a if z['method']==n]
    print(n,*['%+.4f'%z['eq']for z in y],'float,actual',*[round(st.mean(v[k]for v in y),5)for k in ('float_eq','eq','psnr')],flush=True)
if __name__=='__main__':run()
