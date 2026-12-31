from params import *
old=ix([r for r in rows(n/'tables/pop.csv')if r['task']=='4'],'case','kind')
prev=ix(rows(n/'tables/trace.csv'),'case')
published=ix(rows(er/'tables/bvi_sources.csv'),'case')
app=root/'bin/Observer'
mark=sha(app)
def go(k,cpu):
 t=bvi.get(k,cases.get(k));inp=Path(t['file']);a=traces/k;dest=a/'n4.dat'
 assert sha(inp)==t['sha256']==prev[k,]['src']
 if k in bvi:assert published[k,]['stream']==t['sha256']
 if k in cat:assert sha(t['log'])==cat[k]['log']and cat[k]['source']==t['sha256']
 a.mkdir(parents=True,exist_ok=True)
 if k in bvi:(a/'fit').touch()
 assert (a/'fit').exists()==(k in bvi)
 sn=dict(binary=mark,src=t['sha256'],role=role(k))
 stamp=a/'ok.json'
 if stamp.exists():
  q=rd(stamp);assert q['id']==sn and q['hash']==sha(dest) and q['log']==sha(a/'grab.log')
 else:
  z=run([app,'-b',inp,'--SEIDecodedPictureHash=1'],a,'grab',cpu)
  assert re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',(a/'grab.log').read_text())==t['md5'],k
  q=dict(id=sn,hash=sha(dest),log=sha(a/'grab.log'),**z)
  put(stamp,q)
 r=rows(a/'counts.csv')
 assert len(r)==3 and sum(int(t['kept'])for t in r)*168==dest.stat().st_size
 for y in r:
  assert y['events']==old[k,y['kind']]['n'],(k,y)
 return [dict(case=k,cfg=t['config'],role=role(k),seq=t['seq'],qp=t['qp'],frames=t['frames'],**v,old=old[k,v['kind']]['kept'],hash=q['hash'],src=t['sha256'],binary=mark,log=q['log'],kib=q['kib'])for v in r]
def runall():
 resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 for label,keys in [('samples',list(bvi)),('test_trace',list(cat))]:
  def worker(j):
   v=[]
   for i,k in enumerate(keys[j::4]):
    v+=go(k,2*j)
    if not i%5:log(label,j,i,k)
   return v
  with cf.ThreadPoolExecutor(4)as pool:rr=sum(pool.map(worker,range(4)),[])
  rr.sort(key=lambda v:(v['role']=='dev',v['case'],v['kind']))
  write(tables/(label+'.csv'),rr)
  log(label,len(rr),*[sum(int(r[k])for r in rr)for k in ['events','kept','old']])
if __name__=='__main__':runall()
