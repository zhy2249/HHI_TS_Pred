from observer import *
bvi=root/'bvi';bvi.mkdir(exist_ok=True)
def pool():
 sources=pointer(z/'metadata/bvi.json');rows=at(p/'sir-d3','bvi');rc=idx(rows,'case')
 assert len(rc)==len(sources)==137
 assigned={};sums=set();plan=[]
 for i,(k,d) in enumerate(sorted(sources.items())):
  r=rc[k,];f=Path(d['file'])
  assert str(f).startswith('/mnt/e/HHI_Training/BVI-DVC/Bitstreams/') and f.suffix=='.bin'
  assert r['source']==d['sha256'] and d['sha256'] not in sums and d['case']==k and d['seq']==r['seq'] and d['role']=='bvi' and len(d['md5'])==d['frames']==int(r['frames'])
  assert d['config']==r['cfg'] and d['qp']==int(r['qp']) and r['role'] in ('screen','bvi_check')
  sums.add(d['sha256']);fold='fit' if r['role']=='screen' else 'dev'
  assert assigned.setdefault(r['seq'],fold)==fold
  plan.append(dict(i=i,fold=fold,case=k,seq=r['seq'],cfg=d['config'],qp=d['qp'],frames=d['frames'],bits=8*f.stat().st_size,source=r['source']))
 assert co.Counter(assigned.values())=={'fit':23,'dev':6}
 return plan,sources
def flush(*paths):
 for name in paths:
  with name.open('rb') as fd:os.fsync(fd.fileno());os.posix_fadvise(fd.fileno(),0,0,os.POSIX_FADV_DONTNEED)
 directory=os.open(paths[-1].parent,os.O_RDONLY|os.O_DIRECTORY)
 os.fsync(directory);os.close(directory)
def capture(i,r,d):
 body=bvi/f'{i:03d}';body.mkdir(exist_ok=True)
 done=body/'verified.json';f=Path(d['file']);lg=body/'read.log'
 if not done.exists():
  assert sha(f)==r['source']
  with lg.open('w')as out:subprocess.run([obs,'-b',f,'--SEIDecodedPictureHash=1'],cwd=body,stdout=out,stderr=subprocess.STDOUT,check=True)
  matches=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',lg.read_text())
  assert matches==d['md5'],(r['case'],len(matches),r['frames'])
  assert sha(f)==r['source']
  v=dict(**r,binary=sha(obs),frames_ok=len(matches),list_md5_sha256=hashlib.sha256('\n'.join(matches).encode()).hexdigest(),events=sha(body/'events.dat'),pred=sha(body/'pred.dat'))
  flush(lg,body/'events.dat',body/'pred.dat')
  write(done,json.dumps(v));flush(done)
 v=pointer(done);assert v['binary']==sha(obs) and v['case']==r['case'] and v['source']==r['source']
 return v
def run():
 plan,sources=pool();save('bvi_plan',plan)
 done=[];end=int(sys.argv[1]);start=int(sys.argv[2]) if len(sys.argv)>2 else 0
 for i,r in enumerate(plan[start:end],start):
  body=bvi/f'{i:03d}'
  print(i,r['fold'],r['case'],flush=True)
  v=capture(i,r,sources[r['case']])
  if 'probe' in sys.argv:continue
  stamp=body/'kept.json'
  if not stamp.exists():
   assert all(sha(body/(n+'.dat'))==v[n] for n in ('events','pred'))
   log=subprocess.check_output([comp/'convert',str(meta/'teacher.txt'),str(r['frames'])],cwd=body,text=True)
   vals=list(map(int,log.split()));assert len(vals)==6,log
   row=dict(**v,**dict(zip(['regular','ep','aligned','reads','frames_parsed','changed'],vals)),rich=sha(body/'sample.rich'),extra=sha(body/'sample.extra'),converter=sha(comp/'convert'))
   flush(body/'sample.rich',body/'sample.extra')
   write(stamp,json.dumps(row));flush(stamp)
   for n in ('events','pred'):(body/(n+'.dat')).unlink()
  x=pointer(stamp);assert x['converter']==sha(comp/'convert') and x['source']==v['source'] and x['binary']==v['binary'];done.append(x)
  if (i+1)%8==0 or i+1==end:
   save('bvi' if end==137 and start==0 and len(done)==137 else 'bvi_progress',done)
   print('OK',len(done),sum(u['frames_ok']for u in done),sum(u['regular']for u in done),flush=True)
if __name__=='__main__':run()
