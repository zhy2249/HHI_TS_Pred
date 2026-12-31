from core import *
z=p/'atg-training-zero/HHI_TS_pred/runs/atg_training_zero'
base=p/'atg-training/HHI_TS_pred/runs/atg_training/seed'
st=p/'e10-st2'
data=rd(meta/'inputs.json')
arch={(int(t['group']),t['input']):t for t in rows(meta/'archived.csv')}
jobs=[(g,k)for role in ('test','fit','dev')for g in (2,1,3)for k,t in data.items()if t['role']==role]
def trace(g,k):return root/'traces'/str(g)/(k+'.cmt')
def one(g,k,ix,zip0):
 r=data[k];d0=trace(g,k);stamp=d0.with_suffix('.json')
 app=base/str(g)/'CabacModelCollect';item=arch.get((g,r['sha256']))
 if stamp.exists():
  a=rd(stamp);assert sha(d0)==a['hash']and a['raw']==r['sha256'];return a
 d0.parent.mkdir(exist_ok=True)
 if item:
  assert item['app']==bins[g]
  src='traces/'+str(g)+'/'+item['key']+'.cmt'
  with zip0.open(src)as f,d0.with_suffix('.tmp').open('wb')as t:shutil.copyfileobj(f,t,1<<20)
  assert sha(d0.with_suffix('.tmp'))==item['hash']
  d0.with_suffix('.tmp').replace(d0)
 else:
  q=run([app,'-b',Path(r['file']),'-o',d0],d0.parent,k,[2,6][ix])
  log0=(d0.parent/(k+'.log')).read_text()
  assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',log0)==r['md5'],(g,k,log0[-270:])
 with d0.open('rb')as f:h=f.read(33)
 assert h[:8]==b'CMTRACE1'and h[16]==g
 o=dict(group=g,case=k,role=r['role'],cfg=r['config'],origin='archived'if item else'collected',raw=r['sha256'],hash=sha(d0),bytes=d0.stat().st_size,app=bins[g],schema=hex(int.from_bytes(h[8:16],'little')),seed=hex(int.from_bytes(h[17:25],'little')))
 put(stamp,o)
 with d0.open('rb')as f:os.posix_fadvise(f.fileno(),0,0,os.POSIX_FADV_DONTNEED)
 return o
if __name__=='__main__':
 bins={g:sha(base/str(g)/'CabacModelCollect')for g in (1,2,3)}
 for k,t in data.items():
  assert sha(t['file'])==t['sha256']
  assert sha(st/'traces'/k/'events.dat')==rd(st/'traces'/k/'ok.json')['digest']
 for role in ('test','fit','dev'):
  jr=[q for q in jobs if data[q[1]]['role']==role]
  def lane(i):
   with zipfile.ZipFile(z/'training-traces.zip')as src:
    for g,k in jr[i::2]:
     t=one(g,k,i,src);log('ready',g,k,t['origin'],t['bytes'])
  with cf.ThreadPoolExecutor(2)as pool:list(pool.map(lane,[0,1]))
  write(tables/('trace_'+role+'.csv'),[rd(trace(g,k).with_suffix('.json'))for g,k in jr])
 log('verified',len(jobs))
