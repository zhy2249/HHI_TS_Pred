from params import *
from measure import prog
pub=root/'release';slim=root/'slim';spv=root/'spv'
def sources():
 names0=[];binaries=[];changes=[];sizes=[]
 def track(z,f,obj):
  record=dict(version=z,role=obj,name=f.name,bytes=f.stat().st_size,sha256=sha(f))
  binaries.append(record)
  if obj in ('EncoderApp','DecoderApp'):
   line=subprocess.check_output(['size',f]).decode().splitlines()[1].split()
   sizes.append(dict(**record,text=line[0],data=line[1],bss=line[2]))
 for ref,z in [(proj,'N1-V3'),(slim,'N1-L63'),(spv,'N1-L43')]:
  a=pub/(z+'-source.zip')
  names=sorted(f.relative_to(ref).as_posix()for f in (ref/'source').rglob('*')if f.is_file())
  assert not names0 or names0==names
  names0=names
  with zipfile.ZipFile(a,'w',zipfile.ZIP_DEFLATED,compresslevel=4)as zip0:
   for i in names:
    zip0.write(ref/i,i)
  with zipfile.ZipFile(a)as zi:
   assert zi.testzip()==None and all(i.startswith('source/')for i in zi.namelist())
   for i in names:
    sig=sha(ref/i);assert hashlib.sha256(zi.read(i)).hexdigest()==sig
    if i in changed:changes.append(dict(release=z,path=i,bytes=(ref/i).stat().st_size,digest=sig))
  log('sources',z,len(names),sha(a));track(z,a,'source')
 for v,path in [('Current',ab/'bin/Current'),('N1-V3',root/'bin'),('N1-L63',slim),('N1-L43',spv),('off',root/'off')]:
  for name0 in ['DecoderApp','EncoderApp','DecoderAnalyserApp']:
   if (path/name0).exists():track(v,path/name0,name0)
 track('N1-V3-H31',root/'bin/high/EncoderApp','EncoderApp')
 for v in ['train_dense','trainlut','Observer','replay']:track('N1-V3',root/'bin'/v,v)
 track('ledger',root/'ledger/ts_results_ledger.py','BD')
 write(tables/'programs.csv',binaries);write(tables/'changes.csv',changes);write(tables/'size.csv',sizes)
def valid():
 x=rd(meta/'frozen.json');assert len(x['model'])==384 and sha(cm/'N1Models.inl')==x['bank']
 for k,d0 in x['model'].items():assert sha(models/k)==d0
 for k,d0 in x['learner'].items():assert sha(lab/k)==d0
 assert sha(tables/'samples.csv')==x['samples']
 hist={r['case']:r for r in rows(er/'tables/bvi_sources.csv')}
 for k,v in bvi.items():assert v['sha256']==hist[k]['stream'] and v['config']==hist[k]['cfg']
 write(tables/'bvi_sources.csv',list(hist.values()))
 assert len(read('native'))==6 and all(sha(root/'tests'/t['cfg']/('g'+t['mode'])/'enc.yuv')==t['recon']for t in read('native'))
 for q in read('native'):
  f=root/'tests'/q['cfg']/('g'+q['mode'])
  assert sha(f/'dec.yuv')==q['recon']
  if q['cfg']=='RA':assert (f/'cra.yuv').read_bytes()==(f/'enc.yuv').read_bytes()[32*128*128*3:]
 assert len(read('recon'))==38 and len(read('reject'))==5
 if (tables/'compact.csv').is_file()and (tables/'spv.csv').is_file():
  zz=[rd(root/'tests/timing'/k/'901_Slim63.ok')for k in ['LB_BQMall_s64_f32_q32','RA_Johnny_s64_n33_q32']]
  zz+=[rd(root/'tests/timing'/k/'902_Slim43.ok')for k in ['LB_BQMall_s64_f32_q32','RA_Johnny_s64_n33_q32']]
  write(tables/'full_recon.csv',read('recon')+zz)
 if (tables/'timings.csv').is_file():
  ar=read('timings')
  assert all(int(t['verified'])==int(cat[t['case']]['frames'])for t in ar)
  assert len(ar)==3824
  print('calls',len(ar),'frames',sum(int(q['verified'])for q in ar),'max rss',max(int(q['kib'])for q in ar))
if __name__=='__main__':
 if 'src' in sys.argv:
  changed=set(subprocess.check_output(['git','diff','--name-only','HEAD','--','source'],cwd=proj).decode().splitlines()+subprocess.check_output(['git','ls-files','-o','--exclude-standard','--','source'],cwd=proj).decode().splitlines())
  sources()
 valid()
