from index6 import *
def rawbank(k):
 dst=F/f'data_{k}.npz'
 if dst.exists():return dict(np.load(dst))
 x=f6(k);b=basis(k);q=x['q'];n=q!=0;vec=np.stack([b['F5'],b['F3'],b['B16'],b['O16'],2*n,b['full-O'],b['P16']]);devs=synthesis(k,np.clip(vec*x['d'],-32767,32767))
 p=rankdata(k)
 t=dict(zip(['s','p','b','o','nn','t','r16'],devs))
 t.update({v:a for v,a in zip(['i','r','d','norm','dot','w','target','v','f5','f3','h'],p)})
 np.savez(dst,**t);return t
def rd(v,d):return np.sign(v)*((np.abs(v)+(d//2))//d)
def make(z):
 i=z['i'];r=z['r'];d=z['d'];n=z['norm'];g=z['dot'];K=z['h'][:,7];L=z['h'][:,6]
 for a in ['s','b','p','o']:
    y=z[a].astype(np.int64);yield a,rd(y,8)
 val=rd(g*64,n.clip(min=1)).clip(-128,128)[i]*r
 yield 'lin',rd(val,256)
 yield 'linFull',rd(3*val-64*d,512)
 yield 'lin8',rd(rd(g*8,n.clip(min=1)).clip(-16,16)[i]*r,32)
 yield 'linPow',rd(rd(g*64,1<<np.rint(np.log2(n.clip(min=1))).astype(np.int64)).clip(-128,128)[i]*r,256)
 # A direct split: assume active signals react differently along and orthogonal to the residual.
 for a in ['s','b']:
    t=z[a].astype(np.int64)
    yield a+'plus',rd(t*64+val,512)
    yield a+'minus',rd(t*64-val,512)
    yield a+'orth',rd(t*64-2*val,512)
    yield a+'contract',rd(t*32+16*d,256)
    yield a+'dilate',rd(t*32-16*d,256)
    yield a+'reduced',rd(t*32+16*d-val//2,256)
 yield 'nz',rd(z['nn'].astype(np.int64),8)
def strata(t):
 L=t['h'][:,6];K=t['h'][:,7];M=t['h'][:,3]*t['h'][:,4]
 return dict(all=L>=0,L0=L==0,L1=L==1,L23=(L>=2)&(L<=3),L47=(L>=4)&(L<=7),L8=L>=8,L216=(L>=2)&(L<=15),L16=L>=16,K1=K==1,K2=K==2,K34=(K>=3)&(K<=4),K5=K>=5,Klow=K*32<M)
def evalrank(k):
 t=rawbank(k)
 ids=t['i'];b=t['v'];e=t['target']-b;w=t['w']
 cols=[];vecs={}
 for name,c in make(t):
    adj=np.clip(b+c,0,1023)-b
    if name in ('s','p'):assert (adj==t['f5'if name=='s'else'f3']).all()
    gain=np.bincount(ids,adj*(2*e-adj)*w)
    vecs[name]=gain
    for n,J in strata(t).items():cols.append(dict(clip=k,action=name,part=n,gain=gain[J].sum()))
 np.savez(F/f'utility_{k}.npz',**vecs)
 return cols
if __name__=='__main__':
 with cf.ThreadPoolExecutor(2)as ex:out=[r for a in ex.map(evalrank,dev)for r in a]
 write(F/'rank1.csv',out)
 for name in dict.fromkeys(x['action']for x in out):
    print(name,*['%s:%+.4f'%(p,st.mean(x['gain']for x in out if x['action']==name and x['part']==p))for p in ('all','L0','L1','L23','L47','L8','K1','K2','K5')])
