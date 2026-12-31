from twentynine import *
import numpy as np
def meta(part,refresh=False):
 key=part+'_meta'
 if not refresh:return tab29(key)
 from charge21 import source
 frames=[];rx=re.compile(r'POC\s+(\d+).*?TId:\s*(\d+)\s*\(\s*([^,]+),\s*([IPBipb])-SLICE,\s*QP\s+(-?\d+)\s*\).*?\[MD5:([a-f0-9,]+)')
 for i,rows in by(tab29(part+'_frame'),lambda z:z['i']).items():
  a=co[i];q=source[a['source']]
  assert a['part']==part and int(a['frames'])==len(rows)
  original=Path(q['log']);check=d5/'bvi'/i.zfill(3)/'read.log'
  first=rx.findall(original.read_text(errors='replace'))
  second=rx.findall(check.read_text(errors='replace'))
  assert len(first)==len(rows)==len(second),(i,len(first),len(second),len(rows))
  for j,(x,y,r)in enumerate(zip(first,second,rows)):
   assert int(r['frame'])==j and x[:5]==y[:5] and x[5].strip(',')==y[5].strip(',')==q['md5'][j],(i,j,x,y,q['md5'][j])
   frames.append(dict(i=i,frame=j,seq=a['seq'],cfg=a['cfg'],poc=x[0],tid=x[1],picture=x[3].upper(),qp=x[4],base=r['base'],digest=r['digest']))
 save29(key,frames)
 return tab29(key)
def grid(part):
 x=meta(part);d=np.fromfile(work29/(part+'.grid'),'<f4').astype(float).reshape(len(x),2,160,17)
 assert np.max(abs(d[:,:,:,8]))==0
 if part=='select':
  ref={v['i']:v for v in tab28('packed')if v['label']=='Lite28'}
  for k,v in by(x,lambda r:r['i']).items():
   assert ref[k]['digest']==v[-1]['digest']and int(ref[k]['payload'])==sum(int(t['base'])for t in v)
 p=np.array([q['picture']!='I' for q in x],int);l=np.array([int(q['tid'])for q in x]);qp=np.array([int(q['qp'])for q in x])
 parts={'all':p*0,'type':p,'layer':p*(1+(l>0).astype(int)),'cost':p*3+np.digitize(qp,[27,34]),'detail':(p*(1+(l>0).astype(int)))*3+np.digitize(qp,[27,34])}
 return d,parts
def readenv():
 raw=np.fromfile(work28/'Lite28.bin','u1')[1362:].view('i1').reshape(160,48)
 return raw[:,8:10].astype(int).T
def opt(a,w,cost):
 b=readenv();off=np.arange(-8,9)
 ok=(b[:, :,None]+4*off>=-128)&(b[:,:,None]+4*off<=127)
 ok=ok if a.ndim==3 else ok[w]
 reward=np.where(ok,a-cost*off**2,-1.e20)
 order=np.array(sorted(range(17),key=lambda x:abs(x-8)))
 return order[reward[:,order].argmax(1)]-8
def value(d,a):
 return np.take_along_axis(d,np.broadcast_to(a+8,d.shape[:-1])[...,None],-1)[...,0].sum(-1)
def main(save=True):
 tr,g=grid('train');dev,h=grid('select')
 rows=[];tables=[]
 for ax in (0,1):
  t=tr[:,ax];v=dev[:,ax]
  for j,name in enumerate(g):
   x=g[name];k=x.max()+1;assert h[name].max()<k
   for pen in (0.,1.,8.):
    pool=np.array([opt(t[x==l].sum(0),ax,pen)for l in range(k)])
    res=value(t,pool[x]);test=value(v,pool[h[name]])
    rows.append(dict(id=len(rows),axis=ax,method=name,policy='implicit',K=k,penalty=pen,fit=res.sum(),test=test.sum(),terms=np.count_nonzero(pool)))
    tables.append(pool)
  for k in (2,4,8):
   pen=1.
   pool=np.array([opt(t.sum(0),ax,pen)])
   for j in range(1,k):
    best=np.max(np.stack([value(t,q)for q in pool]),0)
    fresh=np.stack([opt(r,ax,.3) for r in t])
    top=(value(t,fresh)-best).argmax();pool=np.vstack([pool,fresh[top]])
    for it in range(6):
     score=np.stack([value(t,q)for q in pool])
     cls=score.argmax(0)
     for c in range(len(pool)):
      if (cls==c).any():pool[c]=opt(t[cls==c].sum(0),ax,pen)
   res=np.stack([value(t,q)for q in pool]);test=np.stack([value(v,q)for q in pool])
   rows.append(dict(id=len(rows),axis=ax,method=f'book{k}',policy='explicit',K=k,penalty=pen,fit=res.max(0).sum(),test=test.max(0).sum(),terms=np.count_nonzero(pool)))
   tables.append(pool)
 if save:
  save29('modes',rows)
  f=work29/'mode.i8'
  with f.open('wb')as stream:
   for q,v in zip(rows,tables):
    n=int(q['K']);stream.write(bytes([q['axis'],int(q['policy']=='explicit'),n]));stream.write(v.astype('i1').tobytes())
    if q['policy']=='implicit':stream.write(h[q['method']].astype('u1').tobytes())
   stream.flush();os.fsync(stream.fileno())
 return rows,tables
if __name__=='__main__':
 for k in ['train','select']:
  f=meta(k,True);print(k,len(f))
 r,b=main()
 for q in r:print(q['id'],q['axis'],q['method'],q['penalty'],int(q['fit']),int(q['test']),q['terms'])

