from base import *
from concurrent.futures import ProcessPoolExecutor
def collect(i):
 k=rows[i]['case'];p=P(os.environ['D'])/'data'/k
 h=json.loads((p/'start.json').read_text());md=json.loads((p/'slope.json').read_text())
 a=read(B/'sources.csv')[i]
 assert a['case']==k and h['hash']==sha(p/'tu.bin')==a['data_sha']
 assert h['reference']==a['recon_sha']and h['stream']==a['stream_sha']and h['bits']==int(rows[i]['whole_bits'])
 assert sha(p/'slope.bin')==md['sha']
 t=np.fromfile(p/'tu.bin','<i4');v=np.fromfile(p/'slope.bin','<i4')
 jj=ii=0;tus=[];nz=[]
 while jj<len(t):
  r=t[jj:jj+26];n=r[3]*r[4];data=t[jj+26:jj+26+6*n].reshape(n,6);jj+=26+6*n
  if r[12]:continue
  q=v[ii:ii+9];ii+=9;l=q[-1];m=v[ii:ii+l*10].reshape(l,10);ii+=l*10
  assert np.array_equal(q[:5],r[:5]) and l>0 and m[0,1]==r[6]
  assert np.all(abs(data[m[:,0],3])*2-m[:,3]%2==m[:,2])
  tus.append([*r[[0,3,4,6,7,8,11,15,16]],q[5],q[6],l])
  nz.append(m[:,[1,2,3,4,5,6,7,8]])
 assert ii==len(v)and jj==len(t)
 w=np.stack(tus);z=np.vstack(nz);ix=np.repeat(np.arange(len(w)),w[:,-1])
 d=np.ldexp(w[ix,9].astype(float),-w[ix,10]);n=z[:,1];d0=np.floor(d*n+.5);d1=np.floor(d*(n+1)+.5)
 assert np.array_equal(np.floor(d0+(63//n)*(d1-d0)/1024),z[:,3])
 # sufficient statistics of the all occupied cells; no source pixels
 m=n>0
 val=np.column_stack([ix[m],z[m][:,[0,1,2,3,4,5,6,7]]])
 assert np.max(abs(val[:,1:]))<=32767
 np.savez_compressed(B/f'a{i}.npz',tu=w.astype('i4'),idx=val[:,0].astype('i4'),signals=val[:,1:].astype('i2'))
 return dict(i=i,k=k,tu=len(w),active=len(z),unit=int((n<=2).sum()),slope_sha=md['sha'],observer=md['prog'],reference=h['reference'])
if __name__=='__main__':
 with ProcessPoolExecutor(3) as f:ls=list(f.map(collect,range(6,32)))
 write('slope_inputs',ls)
 print(sum(q['tu']for q in ls),sum(q['unit']for q in ls))
