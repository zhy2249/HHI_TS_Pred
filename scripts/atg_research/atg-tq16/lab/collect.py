from core import *
D=P(os.environ['D']);src=P(os.environ['B15'])/'data'
def pull(i):
 t=rows[i];p=D/'data'/t['case'];info=json.loads((p/'start.json').read_text())
 assert t['stream_sha']==info['stream'] and t['recon_sha']==info['reference'] and int(t['whole_bits'])==info['bits']
 assert t['tree']=='6d0082bf83a83b4e286d80cffacb7cd1a6adaa93'
 for file,key in [('tu.bin','data_sha'),('rdo.bin','rdo_sha'),('post.i16','post_sha'),('slope.bin','slope_sha')]:assert sha(p/file)==t[key]
 f=np.load(src/f'q{i}.npz');meta=f['tu'].astype('i4');signals=f['ac'].astype('i4')
 f=np.load(src/f's{i}.npz');pred=np.unpackbits(f['pred'])[:len(signals)]
 a=np.fromfile(p/'tu.bin','i4');b=np.fromfile(p/'rdo.bin','i2');g=np.memmap(p/'post.i16','i2','r').reshape(info['n'],info['h'],info['w'])
 j=k=u=v=0;d={}
 while j<len(a):
  hd=a[j:j+26];fr,x,y,w,h=hd[:5];n=w*h
  val=a[j+26:j+26+n*6].reshape(n,6);j+=26+n*6
  if hd[12]:continue
  H=meta[k];idx=k;k+=1
  assert np.array_equal(hd[[0,3,4,6,7,8,11,15,16]],H[:9])
  nz=H[11];sig=signals[u:u+nz];pr=pred[u:u+nz];u+=nz
  assert np.array_equal(b[v:v+16].view('i4')[:5],hd[:5])
  br=b[v+16:v+16+n];v+=16+n
  if H[6] or H[8] or H[7]in [1,2,3,4]:continue
  yy=scan(w,h)[sig[:,0]]
  org,pred0,res,q=val[:,:4].T;delta=org-pred0
  assert np.array_equal(q[yy],sig[:,6]*((sig[:,1]+1)//2))and np.count_nonzero(q)==nz
  z=np.zeros(n,'i4');z[yy]=sig[:,3]*sig[:,6];flag=z*0;flag[yy]=pr
  r=np.stack([delta,res,q,z,delta-br,g[fr,y:y+h,x:x+w].ravel(),flag]).reshape(7,h,w)
  d.setdefault((h,w),[]).append((np.r_[H,hd[5],idx,hd[9:11]],r))
 assert k==len(meta)and u==len(signals)and v==len(b) and k==int(t['tu'])
 tab={};total=0
 for (h,w),r in sorted(d.items()):
  name=f'{h}_{w}';tags,s=map(np.stack,zip(*r));assert (abs(s)<32768).all();total+=len(r)
  tab['m'+name]=tags.astype('i4');tab['v'+name]=np.ascontiguousarray(s.transpose(1,0,2,3),'i2')
 np.savez_compressed(data/f'b{i}.npz',**tab)
 return dict(i=i,old=k,total=total,mts=int(sum(meta[:,7]>=5)),inter=int(sum((meta[:,7]>=5)&(meta[:,5]==0))),data=sha(data/f'b{i}.npz'))
if __name__=='__main__':
 ii=[6]if 'small'in sys.argv else ids()
 with ProcessPoolExecutor(4)as ex:
  r=[]
  for z in ex.map(pull,ii):r.append(z);print(z['i'],z['total'],z['mts'],flush=True)
 if len(ii)>1:write('ingest',r,data)
