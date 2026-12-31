from pool6 import *
from synth import pixels
def basis(k):
 x=f6(k);h=x['head'];n=h[:,3]*h[:,4];ix=x['idx'];b=x['start'];j=x['j'];v=x['L'];q=x['q'];O=x['O'];m=x['M'];r=x['sraw'];g=x['graw'];nz=q!=0;occ=O>=1;pos=np.arange(len(ix))-b[ix]
 col=pos%h[ix,3];row=pos//h[ix,3];diag=row+col;low=(diag<2)
 assert ((j<16)==((row<4)&(col<4))).all()
 def peak(hits):
    vals=np.zeros(len(h),np.int32);np.maximum.at(vals,ix[hits],j[hits]+1);return vals[ix]
 reg=(r>=0)
 pre=(r>=128)&(~nz)
 sure=(r>=0)&((m>0)|low)
 def alpha(term):return np.where(nz,2,np.where(term,1,-1)).astype('i2')
 def top(m):return j<peak(m)
 A=peak(pre)
 sigpos=(j<v)&(j<16)
 mcc=(r>=0)&(m>=1)
 bits=(j<v)&(diag<5)
 # same directional counts used by sigCtx; 4x4 word shared by regular zero and significance queries.
 labels={'F5':alpha(False),'F3':alpha(pre),'full-context':alpha(sure),'full-O':alpha(mcc),'L':alpha(j<v),'local':alpha(bits)}
 for tag,u in [('P',pre),('C',sure),('O',mcc),('B',bits)]:
    for size in (4,8,16,32):
        labels[tag+str(size)]=alpha(u&(j<size))
 labels.update({'C8r':alpha((j<8)&top(sure&~nz)),'Cmax':alpha(top(sure&~nz)),'Pmax':alpha(j<A),'P16r':alpha((j<A)&(j<16)),'run':alpha((v-j>0)&(v-j<=5)), 'up16':alpha(sigpos),'up8':alpha(sigpos&(j<8))})
 return labels
def metric(k,label,arr):
 x=f6(k);o=measure(k,arr,list(label.keys()))
 a,b,lam,ids,*rest=pixels(k);w=x['head'];K=w[:,7];L=w[:,6];n=w[:,3]*w[:,4]
 cost=n*(np.log2(n)+1)
 seq=[]
 for s,z in zip(label,arr):
    shift=np.sign(z)*((np.abs(z.astype(np.int32))+4)//8);u=np.clip(shift+b,0,1023)-b
    g=np.bincount(ids,u*(2*(a-b)-u)/lam)*100/bits(k)
    sg=np.bincount(ids,u*(2*(a-b)-u))
    seq.append(g)
 return np.stack(seq)
def probe(k):
 x=f6(k);labels=basis(k)
 ns=list(labels.keys());dd=[]
 for i in range(0,len(ns),9):
    pack=ns[i:i+9];z=np.stack([labels[n]for n in pack])
    result=synthesis(k,(z*x['d']).clip(-32767,32767))
    dd.extend(metric(k,{u:labels[u]for u in pack},result))
 vals=dict(zip(ns,dd));np.savez(F/f'mask_{k}.npz',**vals)
 assert abs(vals['F5'].sum()-gain(k,t(k)['F5']))<1e-9
 return vals
def screen(keys):
 cache=[dict(np.load(F/f'mask_{k}.npz'))for k in keys]
 rows=[]
 for name in cache[0]:
    for cut in [0,2,4]:
        z=[d[name][t(k)['L']>=cut].sum()for k,d in zip(keys,cache)]
        rows.append(dict(method=name,limit=cut,avg=st.mean(z),lowest=min(z),**dict(zip(keys,z))))
 write(F/'index.csv',rows)
 for r in rows:
    if r['limit']==2:print(r['method'],'%.5f'%r['avg'],*['%.4f'%r[k]for k in keys])
if __name__=='__main__':
 with cf.ThreadPoolExecutor(2)as ex:list(ex.map(probe,dev))
 screen(dev)
