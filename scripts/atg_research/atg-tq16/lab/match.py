from core import *
def match(i):
 p=P(os.environ['D'])/'data'/rows[i]['case'];m=json.loads((p/'rate.json').read_text())
 assert m['sha']==sha(p/'terms.bin')and rows[i]['stream_sha']==m['base']and rows[i]['recon_sha']==m['rec']
 t=np.fromfile(p/'terms.bin','i4').reshape(-1,24);a=np.fromfile(p/'tu.bin','i4');r=np.fromfile(p/'tariff.bin','u4')
 off=(t[:,2]+t[:,3]).cumsum();assert len(r)==off[-1];off-=t[:,2]+t[:,3]
 uu=t[(t[:,4]==0)&(t[:,8]==0)];mp={(z[1],z[22],z[23]):j for j,z in enumerate(t) if z[4]==0 and z[8]==0}
 assert len(mp)==len(uu)
 h=[];j=0
 while j<len(a):
  hd=a[j:j+26];fr,x,y,w,g=hd[:5];n=w*g;j+=26+n*6
  if hd[12]:continue
  h.append(mp[fr,x,y])
 ot=np.array(h);d={}
 for z,*v in chunks(i):
  jj=ot[z[:,13]];x=t[jj]
  assert np.array_equal(x[:,[1,2,3,10,7,14]],z[:,[0,1,2,4,5,6]])and not np.any(x[:,13])
  w,g=x[0,2:4];l=scan(w,g)[z[:,3]]
  assert np.array_equal(x[:,5]+w*x[:,6],l)
  d['b%d_%d'%(g,w)]=np.c_[x[:,18:22],r[off[jj,None]+np.arange(w+g)]].astype('i4')
 np.savez_compressed(data/f't{i}.npz',**d)
 return dict(i=i,case=rows[i]['case'],n=sum(map(len,d.values())),terms=m['sha'],tariff=sha(p/'tariff.bin'),archive=sha(data/f't{i}.npz'))
if __name__=='__main__':
 with ProcessPoolExecutor(4)as ex:
  r=[]
  for z in ex.map(match,ids('learn')+ids('select')):r.append(z);print(z['i'],z['n'],flush=True)
 write('pairs',r,data)
