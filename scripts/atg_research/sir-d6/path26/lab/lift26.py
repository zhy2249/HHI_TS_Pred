from pack26 import *
def rowdata(u):
 b=(work26/u['model']).read_bytes()
 n=int(u['rows']);m=int(u['input'])
 addr=np.frombuffer(b[:1536],'<u1').astype(int)
 ix=addr+np.repeat([0,n-256,0,n-256],384)
 if int(u['direct']):v=np.frombuffer(b[1536:m],'i1').astype(int).reshape(n,16)
 else:
  table=np.frombuffer(b[1536:1552],'i1').astype(int)
  w=np.frombuffer(b[1552:m],'u1')
  q=np.column_stack([w&15,w>>4]).ravel().reshape(-1,16)
  v=table[q];assert len(v)==n
 a=v[ix]
 old,p,_=matrix(u['ref'],int(u['slot']))
 assert np.array_equal(a,p[old])and b[m:]==(work24/'Joint24.bin').read_bytes()[6400:]
 return addr,ix,a
def check(save=True):
 out=[]
 for u in tab26('cards'):
  addr,ix,a=rowdata(u);low=[];high=[]
  for k in range(3):
   i=np.r_[:6,6+6*k:12+6*k]
   x=a.reshape(24,64,16)[i]
   lo=x.min(axis=1).sum(0);hi=x.max(axis=1).sum(0)
   low.append(lo.min());high.append(hi.max());assert lo.min()>=-128 and hi.max()<=127
   for j in range(16):
    data=x[:,:,j];real={0}
    for field in data:real={y+z for z in real for y in set(map(int,field))}
    assert min(real)==lo[j] and max(real)==hi[j]
    assert all(((v%256)^128)-128==v for v in real)
    out.append(dict(label=u['name'],kind=k,channel=j,low=lo[j],high=hi[j],span=hi[j]-lo[j]+1,actual=len(real)))
  assert int(u['minimum'])==min(low)and int(u['maximum'])==max(high)
 if save:save26('ranges',out)
 else:assert tab26('ranges')==[{k:str(v)for k,v in q.items()}for q in out]
 return out
def example():
 key='select'
 w=np.memmap(work26/'select.words',dtype='<u2',mode='r').reshape(-1,28)
 from dataset26 import dataset
 a,c=dataset('select')
 assert len(w)==len(a)
 q,=[q for q in tab26('cards')if q['name']=='Wide26'];addr,ix,rows=rowdata(q)
 k=next(j for j,v in enumerate(w)if v[6]//64==6 and (ix[v[6:12]]>=256).any() and (rows[v[:12]].sum(0)<-9).any())
 z=w[k,:12];assert np.all(z//64==np.arange(12))
 terms=rows[z];focus=np.argmin(terms.sum(0))
 samples=[]
 for n,i in enumerate(z):
  r=terms[n]
  samples.append(dict(i=a[k]['src'],event=a[k]['ix'],kind=0,field=n,address=i,key=i%64,byte=addr[i],row=ix[i],channel=focus,value=r[focus],total=terms[:n+1,focus].sum(),components=' '.join(map(str,r))))
 save26('example',samples);print(k,samples[-1])
if __name__=='__main__': check();example()
