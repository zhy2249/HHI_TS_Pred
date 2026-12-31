from learn17 import *
def quant(beta,prec):
 if prec==16:return np.clip(np.floor(beta+.5),0,32767).astype('<i2')
 choices=[]
 for shift in (range(8)if prec==8 else range(12)):
  x=np.clip(np.rint(beta/(1<<shift)),0,(1<<prec)-1)*(1<<shift)
  v=np.sum((beta-x)**2,axis=2)
  choices.append((v,x))
 table=np.stack([a[1]for a in choices])
 i=np.argmin(np.stack([a[0]for a in choices]),axis=0)
 val=table[i,np.arange(49)[:,None],np.arange(2)]
 assert val.max()<32768
 return val.astype('<i2')
def pack(code,num,tag,modes,epochs=None):
 x=np.fromfile(work17/('trial_'+code+'.int'),dtype='<i2').reshape(-1,49,3,16)[num].copy()
 tables=[];spec=[]
 for mode in modes:
  z=np.fromfile(work17/f'model_{code}_{num}_{mode}.fp',dtype='<f4').reshape(-1,49,2,2,16)
  train=tab17(f'fit_{code}_{num}_{mode}')
  assert len(train)==len(z)*49 and len(z)>=2
  for epoch,t in enumerate(z):
   if epochs and epoch not in epochs:continue
   v=t[:,0].astype(float)/rate;f=t[:,1].astype(float)
   assert np.min(v)>=0 and np.max(f)<=.25
   for prec,adaptive in [(16,True)]+([(8,True),(4,True),(8,False),(4,False)]if epoch==len(z)-1 else []):
    y=x.copy();y[:,1:]=quant(v,prec)
    if adaptive:q=np.rint(32768*f).astype('<i2')
    else:q=(1<<np.rint(np.log2(32768*f)).astype(int)).astype('<i2')
    assert q.min()>=1 and q.max()<=8192
    raw=y.tobytes()+q.tobytes()
    assert len(raw)==7840
    spec.append(dict(arm=len(spec),code=code,num=num,mode=mode,epoch=epoch,precision=prec,freerate=int(adaptive),training=sum(float(v['nats'])for v in train if int(v['epoch'])==epoch),maxw=y[:,1:].max(),sha=hashlib.sha256(raw).hexdigest()))
    tables.append(raw)
 with (work17/f'{tag}.params').open('wb')as h:h.write(b''.join(tables));h.flush();os.fsync(h.fileno())
 save17('spec_'+tag,spec)
def score(tag,emit=True):
 z=tab17('active_'+tag);catalog=tab17('spec_'+tag)
 base={r['i']:r for r in tab16('trial')if r['model']=='Z4_71'and r['engine']=='384'}
 orig={r['i']:r for r in tab17('ablation')if r['id']=='0'}
 feedback={(r['i'],int(r['num'])):r for r in tab17('feedback')if r['feedback']=='2'and r['speed']=='10'and r['gain']=='80'}
 assert len(z)==len(catalog)*25
 data=[]
 for v in z:
  i=v['i'];x=co[i];d=catalog[int(v['arm'])]
  assert x['part']=='select'
  a=lambda t:100.*(float(v[t])-float(base[i][t]if t=='payload'else orig[i][t]))/int(x['bits'])
  data.append(dict(i=i,cfg=x['cfg'],seq=x['seq'],qp=x['qp'],**d,loss=a('cost'),byte=a('payload'),first=a('first'),later=a('cost')-a('first'),ep=a('ep'),saturated=int(v['limit'])))
  if d['epoch']=='0'and d['mode']!='2'and d['code']=='17a'and int(d['num'])in [13,16]:assert feedback[i,int(d['num'])]['hash']==v['hash']
 fields=['loss','byte','first','later','ep','saturated'];names=list(catalog[0])
 res=report(data,fields,names);clips=report(data,fields,names+['seq'])
 for v in res:
  s=[r['byte']for r in clips if v['arm']==r['arm']and v['cfg']==r['cfg']]
  v.update(low=min(s),high=max(s),wins=sum(x<0 for x in s))
 if emit:
  save17(tag+'_score',res);save17(tag+'_clips',clips);save17(tag+'_points',data)
  for k,rows in by(res,lambda v:v['arm']).items():
   r=rows[0]
   print(tag,k,*[r[v]for v in ('mode','epoch','precision','freerate')],*[round(t[q],6)for q in ['byte','loss','high']for t in rows])
 return res
if __name__=='__main__':
 code=sys.argv[1];n=int(sys.argv[2]);tag=code+str(n)
 pack(code,n,tag,list(map(int,sys.argv[3:])))
 subprocess.run([work17/'active17',tag],check=True);score(tag)
