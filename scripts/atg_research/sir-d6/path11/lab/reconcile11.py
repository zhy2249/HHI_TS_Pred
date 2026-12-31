from eleven import *
import low11,select11,numpy as np
def proposal():
 rows=[]
 for label,src,key,off in [('Pulse8',select11,'S00',0),('Pulse4',low11,'B10',1)]:
  data=np.load(work11/(label+'.npz'));G,H=data['g'],data['h']
  old=(work11/(key+'.dat')).read_bytes()
  mp=np.frombuffer(old,'<u2',offset=49*64).reshape(49,2)[:,0]
  w=np.frombuffer(old,'<i2',count=49*32).reshape(49,2,16)
  used=[t for t in range(49)if not mp[t]&128 and np.any(w[t,:,7])]
  actual=np.arange(7,128,16);dead=[int(k)for k in actual if k%64!=23]
  # use zero exactly as the deployed integer predictor does
  G[:,dead]=0;H[:,dead]=0;H[:,:,dead]=0
  coefs=[];bits=[]
  for t in range(49):
   z,b,score,_,_=max([src.optimize(G[t],H[t],.5,k,2) for k in [0,1]],key=lambda r:r[2])
   bits.append(b);coefs.append(z)
  pat=np.array(bits);vals=src.unpack(np.array(coefs),pat)
  u=np.clip(np.rint(vals*20*8192./np.log(2.)),-32767,32767).astype(int)
  masks=np.sum(pat*(1<<np.arange(16))[None,:],axis=1).astype('<u2')
  ar=u.reshape(98,16);e=np.arange(9);scale=(1<<e)[None,:,None]
  v=np.clip(np.rint(ar[:,None,:]/scale),-127,127).astype(int)
  err=np.square(scale*v-ar[:,None,:]).sum(2);q=np.argmin(err,1)
  coeff=v[np.arange(98),q]
  out=coeff.astype('i1').tobytes()+(q[::2]+16*q[1::2]).astype('u1').tobytes()+masks.tobytes()
  assert len(out)==1715
  f=work11/(key+'_7.dat')
  if f.exists():assert f.read_bytes()==out
  else:
   with f.open('wb')as handle:handle.write(out);handle.flush();os.fsync(handle.fileno())
  rows.append(dict(label=label,affected=len(used),changed=int(sum(a!=b for a,b in zip(masks,mp))),digest=sha(f)))
 save11('diagnosis',rows)
def code():
 s=(lab11/'quick11.cpp').read_text()
 start=s.index('  P11(0');end=s.index('  lines[j]',start)
 s=s[:start]+'''  P11(0,1,7,2)P11(1,0,-7,2)
'''+s[end:]
 put(lab11/'redo11.cpp',s.replace('tables/quick.csv','tables/diagnostic.csv'))
def measure():
 old={(r['i'],r['code']):r for r in tab11('quick')if r['shift']=='2'}
 rows=[]
 for x in tab11('diagnostic'):
  i=x['i'];a=co[i];assert a['part']=='select'
  l='Pulse8'if x['tiny']=='0'else 'Pulse4';r=old[i,x['code'][:-1]+'8']
  assert x['inner']==r['inner']
  rows.append(dict(i=i,label=l,cfg=a['cfg'],seq=a['seq'],qp=a['qp'],old=float(r['total']),revised=float(x['total']),diff=float(x['total'])-float(r['total'])))
 save11('diagnosis_points',rows)
 agg=report(rows,['old','revised','diff'],['label'])
 save11('diagnosis_score',agg);print(agg)
if __name__=='__main__':
 if len(sys.argv)==1:proposal();code()
 else:measure()

