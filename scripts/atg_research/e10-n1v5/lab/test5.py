from registry import *
import random
tm=root/'tests/timing'
past={q['case']:q for q in rows(s1/'tables/decoded.csv')if q['method']=='Current'}
lanes=[0,2,4,6,8,10]
def prepare():
 global points
 points=ix(read('points'),'case','mode')
 assert sha(app(0))=='181aee413cb11bca5a8d504186ae207b000bf9c129b670fb97cdd67adb109603'
 for key,t in cat.items():
  inp=cases[key]
  assert sha(inp['file'])==past[key]['stream']==t['source']
  assert sha(inp['log'])==t['log']
  assert re.findall(r'\[MD5:([\w,]+)\]',Path(inp['log']).read_text())==inp['md5']
  cfg=proj/'cfg'/('encoder_lowdelay_nx2High.cfg'if t['config']=='LB'else'encoder_randomaccess_nx2High.cfg')
  seq=proj/'cfg/per-sequence'/(t['sequence']+'.cfg')
  assert sha(cfg)==t['config_sha']and sha(seq)==t['seq_sha']
  vid=Path.home()/'videos'/('classC'if t['sequence']=='BQMall'else'classE')/re.search(r'^InputFile\s*:\s*(\S+)',seq.read_text(),re.M)[1]
  unit=int(t['w'])*int(t['h'])*3//2
  with vid.open('rb')as f:
   f.seek(int(t['start'])*unit)
   assert hashlib.sha256(f.read(int(t['frames'])*unit)).hexdigest()==t['raw']
  for i in arms:
   if i>0:assert sha(stream(i,key))==points[key,str(i)]['stream']
  assert sha(stream(-2,key))==erpoints[key,'R0_G3_N1']['digest']
 log('inputs verified')
cache={}
def call(k,i,j,r,cpu,save=False):
 path=tm/k;s=f'{j:03}_{name(i)}';stamp=path/(s+'.ok')
 if i not in cache:cache[i]=sha(app(i))
 src=stream(i,k);t=cat[k];h=erpoints[k,'R0_G3_N1']['digest'] if i in (-2,-3)else points[k,str(max(0,actual(i)))]['stream']
 u=dict(case=k,mode=i,method=name(i),cfg=t['config'],seq=t['sequence'],qp=t['qp'],core=cpu,ord=j,round=r,binary=cache[i],stream=h)
 if stamp.is_file():
  v=rd(stamp);assert all(v[key]==x for key,x in u.items()) and v['log']==sha(path/(s+'.log'));return v
 assert sha(src)==h
 dest=path/(s+'.yuv')
 cmd=[app(i),'-b',src,'--SEIDecodedPictureHash=1']
 if save:cmd+=['--OutputBitDepth=10','-o',dest]
 perf=run(cmd,path,s,cpu)
 msg=(path/(s+'.log')).read_text()
 if actual(i)>0:assert f'V5-{actual(i):02}-{name(actual(i))}'in msg and f'identity=0x{code(actual(i)):04X}'in msg,(k,i)
 if i==-2:assert 'group=3 variant=1 identity=0xDC01'in msg
 if i==-3:assert 'DC01'in msg
 md=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',msg)
 assert md==cases[k]['md5']and len(md)==int(t['frames']),(i,k,len(md))
 recon=''
 if save:
  recon=sha(dest);assert recon==past[k]['recon'];dest.unlink()
 row=dict(**u,**perf,verified=len(md),log=sha(path/(s+'.log')),recon=recon)
 put(stamp,row);return row
def plan():
 loads={i:0 for i in lanes};cores={}
 for k in sorted(ev,key=lambda k:-float(past[k]['cpu'])):
  i=min(loads,key=loads.get);loads[i]+=float(past[k]['cpu']);cores[k]=i
 queue=[]
 for no,k in enumerate(ev):
  seq=[(i,'W') for i in (0,-2,1)]
  for r,arr in enumerate([arms,main,focus]):
   a=list(arr)
   random.Random(127065+47*no+r).shuffle(a)
   deck=[0,-2]
   for j in range(0,len(a),10):deck+=a[j:j+10]+[0,-2]
   for sign in [1,-1]:seq.extend((i,str(1+2*r+int(sign<0)))for i in deck[::sign])
  queue.extend(dict(case=k,mode=i,method=name(i),ord=j,round=r,core=cores[k])for j,(i,r)in enumerate(seq))
 write(tables/'schedule.csv',queue)
 log('schedule',len(queue),loads)
 return queue
def jobs():
 prepare();queue=plan()
 def one(p):
  values=[]
  for a in queue:
   if a['core']!=p:continue
   v=call(a['case'],a['mode'],a['ord'],a['round'],p);values.append(v)
   if len(values)%80==0:log('done',p,len(values))
  return values
 with cf.ThreadPoolExecutor(len(lanes))as pool:r=sum(pool.map(one,lanes),[])
 write(tables/'timings.csv',r);log('time OK',len(r),sum(a['verified']for a in r),max(a['kib']for a in r))
def probe(keys):
 prepare();seq=[(k,i) for k in ['LB_BQMall_s64_f32_q32','RA_Johnny_s64_n33_q32'] for i in [0,-2,-3,-1]+keys]
 def lane(p):
  return [call(k,i,950,'P',p*2+2,True)for k,i in seq[p::4]]
 with cf.ThreadPoolExecutor(4)as pool:r=sum(pool.map(lane,range(4)),[])
 write(tables/'recon.csv',r)
 k=ev[-1];deny=[]
 for i,j in [(0,1),(-1,1),(1,-2),(-2,1),(1,3),(keys[-1],1),(1,keys[-1])]:
  z=subprocess.run([app(i),'-b',stream(j,k)],capture_output=True)
  if i==0:
   assert z.returncode and b'FIFO exceeded' in (z.stderr+z.stdout)
   deny.append(dict(decoder=name(i),stream=name(j),status=z.returncode,outcome='legacy_FIFO_error'))
   continue
  assert z.returncode and any(x in (z.stdout+z.stderr).lower()for x in [b'mismatch',b'requires',b'identity',b'unsupported']),(z.stderr[-280:],i,j)
  deny.append(dict(decoder=name(i),stream=name(j),status=z.returncode,outcome='rejected_at_SPS'))
 write(tables/'reject.csv',deny);log('probes',len(r),len(deny))
erpoints=ix(rows(er/'tables/points.csv'),'case','method')
modes=[int(x['mode'])for x in read('models')]
arms=[-3,-1]+list(deliveries)+modes
from targets import main,focus
if __name__=='__main__':
 resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 if 'probe'in sys.argv:probe(list(deliveries)+[i for i in main if i>0])
 if 'time'in sys.argv:jobs()
