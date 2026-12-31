from base import *
def getfile(g,x):
 k=x['case'];q=E/f'packed/{g}'/k
 t=rd(q/'done.json');assert t['stream']==x['stream']and t['samples']==x['samples']
 f=q/'0.dat'
 return f
def parseB(r,n):
 a=np.frombuffer(r,'u1');j=0;pos=0;z0=np.full((n,34),255,np.uint8)
 # Each path has one shared prefix and optional extension.
 a=memoryview(r)
 for off in range(n):
  l=2+(a[j+1]>>2);assert l in (18,34)
  z0[off,:l]=np.frombuffer(a[j:j+l],np.uint8)
  j+=l
 assert j==len(r);return z0
def kl(x,raw,y):
 p=1/(1+np.exp(-x)*(1023-2*raw)/(1+2*raw))
 return p-y,p*(1-p)
def bvi():
 a={g:idx(rows(E/f'tables/collect_bvi{g}.csv'),'case') for g in (1,2,3)}
 z={g:idx([r for r in rows(E/f'tables/addresses_bvi{g}.csv') if r['first']=='0'],'case') for g in (1,2,3)}
 info=[];keys=np.arange(82)
 assert len(a[1])==137
 hv=cc.defaultdict(lambda:np.zeros((83,83)));nr=cc.Counter()
 ticks=np.r_[np.full(20,4),np.full(32,1/math.log(2.)),np.ones(30)]*math.log(2.)/64
 out=(root/'work/bvi.bin').open('wb')
 for j,(k,)in enumerate(a[3]):
  q=a[3][k,];fps=int(k[-2:]);cfg=q['cfg'];source=int(k[:2]);vfy=source in (2,8,12,17,25,28)
  assert len({a[g][k,]['stream']for g in (1,2,3)})==1
  n=int(z[3][k,]['kept']);use=int(z[3][k,]['events'])==n
  fs=[getfile(g,a[g][k,])for g in (1,2,3)]
  c=np.fromfile(fs[2],np.uint8).reshape(n,32)
  b=parseB(fs[1].read_bytes(),n)
  assert ((c[:,0]==b[:,0])& ((c[:,1]&3)==(b[:,1]&3))).all()
  assert (c[:,1]>>2==30).all() and (c[:,2:]<64).all()
  codes=np.full((n,86),255,np.uint8);codes[:,0:2]=c[:,:2];codes[:,1]&=3
  codes[:,2]=j;codes[:,3]=(b[:,1]>>2==32)*2;codes[:,24:56]=b[:,2:];codes[:,56:]=c[:,2:]
  if use:
   at=np.fromfile(fs[0],np.uint8).reshape(-1,22);assert len(at)and len(at)<n
   assert np.all((at[:,1]>>2)==20)and (at[:,2:]<64).all()
   lead=n-len(at)
   assert ((c[lead:,0]==at[:,0])&((c[lead:,1]&3)==(at[:,1]&3))).all(),k
   codes[lead:,4:24]=at[:,2:];codes[lead:,3]|=1
  c0=9000 if use else 0;codes[:,3]|=(4*int(use)+8*int(vfy)+16*int(cfg=='RA'))
  codes.tofile(out)
  info.append(dict(ordinal=j,case=k,seq=source,cfg=cfg,qp=fps,phase='check'if vfy else'pick',raw=z[3][k,]['events'],used=n,abc=int(use),a_active=(len(at)if use else ''),samples_short=int(sum((b[:,1]>>2)==16)),sha_A=sha(fs[0]),sha_B=sha(fs[1]),sha_C=sha(fs[2]),stream=q['stream']))
  if vfy:continue
  for u in range(0,n,8192):
   d0=codes[u:u+8192];y=(d0[:,1]>>1).astype(float);raw=d0[:,0]+256*(d0[:,1].astype(float)%2)
   adrs=d0[:,4:]
   x=((v[keys,adrs&63]-center)*ticks)
   x[adrs==255]=0
   g,h=kl(np.sum(x[:,52:],axis=1),raw,y)
   b0=x.T@g;hz=(x.T*h)@x
   for domain in (['abc','bc']if use else['bc']):
    key=domain+'_'+cfg;h0=hv[key];h0[:-1,:-1]+=hz/n;h0[-1,:-1]+=b0/n
  for domain in (['abc','bc']if use else['bc']):nr[domain+'_'+cfg]+=1
 out.close()
 write(tables/'bvi.csv',info)
 for key in hv:hv[key]/=nr[key]
 np.savez(root/'work/fisher.npz',**hv)
 print('counts',nr,[(c,sum(int(x['used'])for x in info if x['cfg']==c))for c in ['LB','RA']],flush=True)
if __name__=='__main__':bvi()
