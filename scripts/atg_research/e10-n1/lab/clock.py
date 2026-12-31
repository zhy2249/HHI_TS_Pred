from price import *
import random,math
s1=root.parent/'e10-st1';ma=root.parent/'e10-ma1';tm=root/'tests'/'clock'
past={q['case']:q for q in rows(s1/'tables/decoded.csv')if q['method']=='Current'}
p0={(r['case'],int(r['mask'])):r for r in rows(tables/'bvi_points.csv')}
lanes=[0,2,4,6,8,10]
def prog(i):
 if i==-2:return root/'off/DecoderApp'
 if i==0:return ma/'bin/Current/DecoderApp'
 return root/'bvi/DecoderApp'
def tag(i):return 'macro0'if i==-2 else'fallback'if i==-1 else name(i)
def path(k,i):return root/'bvi/replay'/k/f'{i}.bin' if i>0 else Path(inputs[k]['file'])
def verify():
 for v in catalog:
  k=v['case'];info=inputs[k];assert sha(info['file'])==past[k]['stream']==v['source']
  assert past[k]['binary']==sha(prog(0))=='181aee413cb11bca5a8d504186ae207b000bf9c129b670fb97cdd67adb109603'
  assert sha(info['log'])==v['log']
  assert re.findall(r'\[MD5:([\w,]+)\]',Path(info['log']).read_text())==info['md5']
  cfg=proj/'cfg'/('encoder_lowdelay_nx2High.cfg'if v['config']=='LB'else'encoder_randomaccess_nx2High.cfg')
  seq=proj/'cfg/per-sequence'/(v['sequence']+'.cfg')
  assert sha(cfg)==v['config_sha']and sha(seq)==v['seq_sha']
  vid=Path.home()/'videos'/('classC'if v['sequence']=='BQMall'else'classE')/re.search(r'^InputFile\s*:\s*(\S+)',seq.read_text(),re.M)[1]
  unit=int(v['w'])*int(v['h'])*3//2
  with vid.open('rb')as f:
   f.seek(int(v['start'])*unit)
   assert hashlib.sha256(f.read(int(v['frames'])*unit)).hexdigest()==v['raw']
  for i in range(33):assert sha(path(k,i))==p0[k,i]['stream']
 assert (root/'bvi/DecoderApp').stat().st_size>1e6
 log('input, source, binary, stream checks passed')
def measure(k,i,cpu,j,round0,record=False):
 exe=prog(i);f=path(k,i);h=lookup[k]
 if exe not in binary:binary[exe]=sha(exe)
 stream=p0[k,max(0,i)]['stream']
 location=tm/k;label=f'{j:03}_{tag(i)}';stamp=location/(label+'.ok')
 desc=dict(case=k,cfg=h['config'],seq=h['sequence'],qp=h['qp'],mask=i,method=tag(i),round=round0,ord=j,core=cpu,binary=binary[exe],stream=stream)
 if stamp.is_file():
  v=rd(stamp);assert all(v[t]==q for t,q in desc.items())and sha(location/(label+'.log'))==v['log']
  return v
 assert sha(f)==stream
 cmd=[exe,'-b',f,'--SEIDecodedPictureHash=1']
 t=location/(label+'.yuv')
 if record:cmd+=['--OutputBitDepth=10','-o',t]
 perf=run(cmd,location,label,cpu)
 msg=(location/(label+'.log')).read_text()
 if i>0:assert f'N1-R2 mask={i} SPS=0x{0x6f00+i:04x}' in msg,(i,k)
 else:assert 'EXPERIMENT N1-R'not in msg
 hashes=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',msg)
 assert hashes==inputs[k]['md5'] and len(hashes)==int(h['frames']),(i,k,len(hashes))
 digest=''
 if record:
  digest=sha(t);assert digest==past[k]['recon'];t.unlink()
 row=dict(**desc,**perf,verified=len(hashes),log=sha(location/(label+'.log')),recon=digest)
 put(stamp,row);return row
binary={}
def probe():
 verify()
 out=[]
 for j,k in enumerate(['LB_BQMall_s64_f32_q32','RA_Johnny_s64_n33_q32']):
  for i in [0,-1,-2,1,2,4,8,16,3,12,15,31,32]:
   out.append(measure(k,i,6,990+j,'SHA',True))
   log('recon',k,tag(i))
 write(tables/'recon.csv',out)
 resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 deny=[]
 for dest,f in [(prog(31),root/'prior/replay'/k/'31.bin'),(root/'prior/DecoderApp',path(k,31)),(prog(-2),path(k,31))]:
  z=subprocess.run([dest,'-b',f],capture_output=True);t=(z.stdout+z.stderr).decode(errors='replace')
  assert z.returncode and ('identity' in t or 'disabled'in t),t[:400]
  deny.append(dict(decoder=sha(dest),stream=sha(f),status=z.returncode))
 write(tables/'reject.csv',deny)
def schedule():
 # One hardware thread per physical core, no SMT siblings; 6x 320 MiB is the worst observed simultaneous test set.
 loads={p:0. for p in lanes};assign={}
 for k in sorted(lookup,key=lambda k:-float(past[k]['cpu'])):
  p=min(loads,key=loads.get);assign[k]=p;loads[p]+=float(past[k]['cpu'])
 plan=[]
 for num,k in enumerate(lookup):
  order=[(0,'W'),(31,'W')]
  for pair in range(2):
   deck=list(range(1,33))+[-1,-2]
   random.Random(121920+17*num+pair).shuffle(deck)
   # Bookend each half deck with Current. Reverse on the next run.
   deck=[0]+deck[:17]+[0]+deck[17:]+[0]
   for rev in range(2):
    for i in (deck[::-1]if rev else deck):
     order.append((i,str(1+2*pair+rev)))
  plan.extend(dict(case=k,core=assign[k],method=tag(i),mask=i,ord=j,round=rd0)for j,(i,rd0) in enumerate(order))
 write(tables/'schedule.csv',plan);log('estimated CPU loads by core',loads,len(plan));return plan
def timing():
 verify();plans=schedule()
 def do(p):
  a=[]
  for item in plans:
   if item['core']!=p:continue
   r=measure(item['case'],item['mask'],p,item['ord'],item['round'])
   a.append(r)
   if len(a)%50==0:log('checks',p,len(a),r['kib'])
  return a
 with cf.ThreadPoolExecutor(len(lanes))as pool:
  total=sum(pool.map(do,lanes),[])
 assert len(total)==len(plans)
 write(tables/'timings.csv',total);log('all passed',len(total),max(v['kib']for v in total),sum(v['verified']for v in total))
if __name__=='__main__':
 if 'probe'in sys.argv:probe()
 if 'time'in sys.argv:timing()
