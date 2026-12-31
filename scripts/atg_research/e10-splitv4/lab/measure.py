from scope import *
import random
tm=root/'tests/timing'
past={q['case']:q for q in rows(s1/'tables/decoded.csv')if q['method']=='Current'}
lanes=[0,2,4,6,8,10]
def prog(i):return root/'slim4/DecoderApp' if i==-4 else root/'slim8/DecoderApp' if i==-3 else root/'off/DecoderApp' if i==-2 else ab/'bin/Current/DecoderApp'if not i else root/'bin/DecoderApp'
def verify():
 assert sha(cm/'N1Models.inl')==rd(meta/'frozen.json')['bank']
 for key,signature in rd(meta/'release.json').items():assert sha(root/'bin'/key)==signature
 for k,v in cat.items():
  info=cases[k];assert sha(info['file'])==past[k]['stream']==v['source']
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
  for i in modes:assert sha(outpath(i,k))==points[k,str(i)]['stream']
 log('reference, source, streams OK')
binary={}
def measure(k,i,cpu,j,rnd,record=False):
 mode=227 if i==-4 else 127 if i==-3 else i;exe=prog(i);f=outpath(mode,k);h=cat[k]
 if exe not in binary:binary[exe]=sha(exe)
 stream=points[k,str(max(0,mode))]['stream']
 location=tm/k;label=f'{j:03}_{prof(i)}';stamp=location/(label+'.ok')
 entry=dict(case=k,cfg=h['config'],seq=h['sequence'],qp=h['qp'],mode=i,method=prof(i),round=rnd,ord=j,core=cpu,binary=binary[exe],stream=stream)
 if stamp.is_file():
  v=rd(stamp);assert all(v[t]==q for t,q in entry.items()) and sha(location/(label+'.log'))==v['log']
  return v
 assert sha(f)==stream
 cmd=[exe,'-b',f,'--SEIDecodedPictureHash=1'];t=location/(label+'.yuv')
 if record:cmd+=['--OutputBitDepth=10','-o',t]
 perf=run(cmd,location,label,cpu)
 msg=(location/(label+'.log')).read_text()
 if mode>0:assert f'N1-V4 mask={mode} SPS=0x{uid(mode):04x}' in msg,(i,k)
 else:assert 'EXPERIMENT N1-V4'not in msg
 hashes=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',msg)
 assert hashes==cases[k]['md5']and len(hashes)==int(h['frames']),(i,k,len(hashes))
 digest=''
 if record:
  digest=sha(t);assert digest==past[k]['recon'];t.unlink()
 row=dict(**entry,**perf,verified=len(hashes),log=sha(location/(label+'.log')),recon=digest)
 put(stamp,row);return row
def probe():
 jobs=[]
 for k in ('LB_BQMall_s64_f32_q32','RA_Johnny_s64_n33_q32'):
  for i in [0,-1,-2,-3,-4,101,102,104,107,117,120,127,137,147,201,202,204,207,217,220,227,237,247,327,427,527,610,620]:jobs.append((k,i))
 def lane(p):
  rr=[]
  for k,i in jobs[p::3]:
   rr.append(measure(k,i,4+p*2,900,'SHA',True))
  return rr
 with cf.ThreadPoolExecutor(3)as pool:out=sum(pool.map(lane,range(3)),[])
 write(tables/'recon.csv',out)
 resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 deny=[]
 for exe,f in [(prog(127),v3/'replay'/k/'63.bin'),(v3/'bin/DecoderApp',outpath(227,k)),(prog(-2),outpath(127,k)),(prog(-2),outpath(227,k)),(prog(127),root/'pilot_before/replay'/k/'217.bin'),(prog(-3),outpath(227,k)),(prog(-4),outpath(127,k))]:
  assert f.exists()
  z=subprocess.run([exe,'-b',f],capture_output=True);t=(z.stdout+z.stderr).decode(errors='replace')
  assert z.returncode and ('identity'in t or'disabled'in t),t[-310:]
  deny.append(dict(decoder=sha(exe),stream=sha(f),status=z.returncode))
 write(tables/'reject.csv',deny)
 log('SHA',len(out),'reject',len(deny))
def schedule():
 loads={p:0. for p in lanes};assign={}
 for k in sorted(cat,key=lambda k:-float(past[k]['cpu'])):
  p=min(loads,key=loads.get);assign[k]=p;loads[p]+=float(past[k]['cpu'])
 plan=[]
 for num,k in enumerate(cat):
  queue=[(0,'W'),(127,'W'),(227,'W')]
  for z,selected in enumerate([modes,[i for i in modes if important(i)]]):
   arms=list(selected)+[-1,-2,-3,-4]
   random.Random(95827+103*num+z).shuffle(arms)
   deck=[0]
   for u in range(0,len(arms),12):deck.extend(arms[u:u+12]+[0])
   for rev in (0,1):queue.extend((i,str(z*2+1+rev))for i in (deck[::-1]if rev else deck))
  plan.extend(dict(case=k,core=assign[k],method=prof(i),mode=i,ord=j,round=rd0)for j,(i,rd0) in enumerate(queue))
 write(tables/'schedule.csv',plan);log('CPU loads per cycle',loads,len(plan));return plan
def slimcheck():
 checks=[]
 from streams import nal,typ
 for g,i,code in [(8,-3,127),(4,-4,227)]:
  assert sha(prog(i))==rd(meta/f'compact{g}.json')['DecoderApp']
  for c in cfgs:
   f=root/'tests'/c/f'slim{g}';src=root/'tests'/c/f'g{code}';stream=outpath(code,'crop'+c)
   if c=='LB':
    cmd=rd(src/'enc.cmd');cmd[3]=str(root/f'slim{g}/EncoderApp')
    run(cmd,f,'enc');assert sha(f/'v.bin')==sha(stream) and sha(f/'enc.yuv')==sha(src/'enc.yuv')
   run([prog(i),'-b',stream,'-o','dec.yuv','--OutputBitDepth=10','--UpscaledOutput=2','--SEIDecodedPictureHash=1'],f,'dec',0)
   assert sha(f/'dec.yuv')==sha(src/'enc.yuv') and f'N1-V4 mask={code} ' in (f/'dec.log').read_text()
   if c=='RA':
    run([prog(i),'-b',src/'cra.bin','-o','cra.yuv','--OutputBitDepth=10','--UpscaledOutput=2','--SEIDecodedPictureHash=1'],f,'cra',0)
    assert sha(f/'cra.yuv')==sha(src/'cra.yuv')
   checks.append(dict(cfg=c,mode=code,recon=sha(f/'dec.yuv'),stream=sha(stream),native_encode=int(c=='LB'),CRA=int(c=='RA')))
 write(tables/'compact.csv',checks)
def timing():
 slimcheck()
 plans=schedule()
 def do(p):
  a=[]
  for q in plans:
   if q['core']!=p:continue
   a.append(measure(q['case'],q['mode'],p,q['ord'],q['round']))
   if not len(a)%80:log('done',p,len(a),a[-1]['kib'])
  return a
 with cf.ThreadPoolExecutor(len(lanes))as pool:total=sum(pool.map(do,lanes),[])
 assert len(total)==len(plans)
 write(tables/'timings.csv',total);log('passed',len(total),max(int(v['kib'])for v in total),sum(int(v['verified'])for v in total))
if __name__=='__main__':
 if 'plan'in sys.argv:schedule()
 if 'probe'in sys.argv or 'time'in sys.argv:
  points=ix(read('points'),'case','mode');verify()
  if 'probe'in sys.argv:probe()
  if 'time'in sys.argv:timing()
