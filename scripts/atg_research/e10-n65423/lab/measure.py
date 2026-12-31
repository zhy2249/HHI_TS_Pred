from price import *
import random
tm=root/'tests/timing'
past={q['case']:q for q in rows(s1/'tables/decoded.csv')if q['method']=='Current'}
points={(int(r['group']),r['case'],int(r['mask'])):r for r in rows(tables/'points.csv')}
lanes=[0,2,4,6,8,10]
def prog(i):
 return root/'off/DecoderApp' if i==-2 else ab/'bin/Current/DecoderApp' if not i else root/'bin/DecoderApp'
def desc(g,i):return 'macro0'if i==-2 else'fallback'if i==-1 else name(g,i)
def path(g,k,i):return root/f'N{g}'/'replay'/k/f'{i}.bin'if i>0 else Path(inputs[k]['file'])
def verify():
 assert sha(cm/'NXForest.inl')==rd(meta/'freeze.json')['bank']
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
  for g in order:
   for i in masks(g):assert sha(path(g,k,i))==points[g,k,i]['stream']
 log('reference, source, streams OK')
binary={}
def measure(g,k,i,cpu,j,rnd,record=False):
 exe=prog(i);f=path(g,k,i);h=cat[k]
 if exe not in binary:binary[exe]=sha(exe)
 stream=points[g,k,max(0,i)]['stream']
 location=tm/str(g)/k;label=f'{j:03}_{desc(g,i)}';stamp=location/(label+'.ok')
 entry=dict(group=g,case=k,cfg=h['config'],seq=h['sequence'],qp=h['qp'],mask=i,method=desc(g,i),round=rnd,ord=j,core=cpu,binary=binary[exe],stream=stream)
 if stamp.is_file():
  v=rd(stamp);assert all(v[t]==q for t,q in entry.items()) and sha(location/(label+'.log'))==v['log']
  return v
 assert sha(f)==stream
 cmd=[exe,'-b',f,'--SEIDecodedPictureHash=1']
 t=location/(label+'.yuv')
 if record:cmd+=['--OutputBitDepth=10','-o',t]
 perf=run(cmd,location,label,cpu)
 msg=(location/(label+'.log')).read_text()
 if i>0:assert f'NX-R1 mask={tag(g,i)} SPS=0x{identity(g,i):04x}' in msg,(g,i,k)
 else:assert 'EXPERIMENT NX-R'not in msg
 hashes=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',msg)
 assert hashes==inputs[k]['md5'] and len(hashes)==int(h['frames']),(g,i,k,len(hashes))
 digest=''
 if record:
  digest=sha(t);assert digest==past[k]['recon'];t.unlink()
 row=dict(**entry,**perf,verified=len(hashes),log=sha(location/(label+'.log')),recon=digest)
 put(stamp,row);return row
def probe():
 verify()
 jobs=[]
 for g in order:
  for k in ('LB_BQMall_s64_f32_q32','RA_Johnny_s64_n33_q32'):
   for i in [1<<z for z in range(len(letters[g]))]+[mx(g),32]+([33,34]if g==3 else[])+([0,-1,-2]if g==6 else[]):
    jobs.append((g,k,i))
 def lane(p):
  rr=[]
  for g,k,i in jobs[p::2]:
   rr.append(measure(g,k,i,2*p+6,900,'SHA',True))
   log('recon',g,k,i)
  return rr
 with cf.ThreadPoolExecutor(2)as pool:out=sum(pool.map(lane,[0,1]),[])
 write(tables/'recon.csv',out)
 resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 deny=[]
 for exe,f in [(prog(31),n1/'bvi/replay'/k/'31.bin'),(n1/'bvi/DecoderApp',path(6,k,31)),(prog(-2),path(6,k,31))]:
  z=subprocess.run([exe,'-b',f],capture_output=True);t=(z.stdout+z.stderr).decode(errors='replace')
  assert z.returncode and ('identity'in t or'disabled'in t),t[:400]
  deny.append(dict(decoder=sha(exe),stream=sha(f),status=z.returncode))
 write(tables/'reject.csv',deny)
def important(g):
 full=mx(g)
 if g==6:ad=[7,24]
 elif g==4:ad=[3,7]
 elif g==2:ad=[3,12]
 elif g==5:ad=[3,7,22]
 else:ad=[3,33,34]
 return sorted(set([full,32,*ad]+[1<<i for i in range(len(letters[g]))]+[full^(1<<i)for i in range(len(letters[g]))]))
def schedule():
 loads={p:0. for p in lanes};assign={}
 for k in sorted(cat,key=lambda k:-float(past[k]['cpu'])):
  p=min(loads,key=loads.get);assign[k]=p;loads[p]+=float(past[k]['cpu'])
 plan=[]
 for g in order:
  for num,k in enumerate(cat):
   queue=[(0,'W'),(mx(g),'W')]
   for z,selected in enumerate([masks(g),important(g)]):
    deck=selected+[-1,-2]
    random.Random(654230+103*g+17*num+z).shuffle(deck)
    deck=[0]+deck[:len(deck)//2]+[0]+deck[len(deck)//2:]+[0]
    for rev in (0,1):queue.extend((i,str(z*2+1+rev))for i in (deck[::-1]if rev else deck))
   plan.extend(dict(group=g,case=k,core=assign[k],method=desc(g,i),mask=i,ord=j,round=rd0)for j,(i,rd0) in enumerate(queue))
 write(tables/'schedule.csv',plan);log('ETA loads',loads,len(plan));return plan
def timing():
 verify();plans=schedule()
 for g in order:
  def do(p):
   a=[]
   for item in plans:
    if item['group']!=g or item['core']!=p:continue
    r=measure(g,item['case'],item['mask'],p,item['ord'],item['round'])
    a.append(r)
    if len(a)%60==0:log('checks',g,p,len(a),r['kib'])
   return a
  with cf.ThreadPoolExecutor(len(lanes))as pool:total=sum(pool.map(do,lanes),[])
  write(tables/f'timings{g}.csv',total)
  log('group finished',g,len(total),max(v['kib']for v in total))
 total=sum([rows(tables/f'timings{g}.csv')for g in order],[])
 assert len(total)==len(plans)
 write(tables/'timings.csv',total);log('passed',len(total),max(int(v['kib'])for v in total),sum(int(t['verified'])for t in total))
if __name__=='__main__':
 if 'probe'in sys.argv:probe()
 if 'plan'in sys.argv:schedule()
 if 'time'in sys.argv:timing()
