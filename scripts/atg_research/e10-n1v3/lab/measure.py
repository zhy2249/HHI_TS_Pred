from params import *
import random
tm=root/'tests/timing'
past={q['case']:q for q in rows(s1/'tables/decoded.csv')if q['method']=='Current'}
lanes=[0,2,4,6,8,10]
def prog(i):return root/'spv/DecoderApp' if i==-4 else root/'slim/DecoderApp' if i==-3 else root/'off/DecoderApp' if i==-2 else ab/'bin/Current/DecoderApp'if not i else root/'bin/DecoderApp'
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
  for i in range(1,65):assert sha(outpath(i,k))==points[k,str(i)]['stream']
 log('reference, source, streams OK')
binary={}
def measure(k,i,cpu,j,rnd,record=False):
 mode=43 if i==-4 else 63 if i==-3 else i;exe=prog(i);f=outpath(mode,k);h=cat[k]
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
 if mode>0:assert f'N1-V3 mask={mode} SPS=0x{uid(mode):04x}' in msg,(i,k)
 else:assert 'EXPERIMENT N1-V3'not in msg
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
  for i in [31,63,1,33,2,34,4,36,8,40,16,48,7,39,32,64,0,-1,-2]:jobs.append((k,i))
 def lane(p):
  rr=[]
  for k,i in jobs[p::3]:
   rr.append(measure(k,i,4+p*2,900,'SHA',True))
  return rr
 with cf.ThreadPoolExecutor(3)as pool:out=sum(pool.map(lane,range(3)),[])
 write(tables/'recon.csv',out)
 resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 deny=[]
 for exe,f in [(prog(31),n/'bvi/replay'/k/'31.bin'),(n/'bvi/DecoderApp',outpath(31,k)),(prog(-2),outpath(63,k)),(prog(-2),outpath(31,k)),(prog(31),er/'streams/R2_N1'/(k+'.bin'))]:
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
  queue=[(0,'W'),(31,'W'),(63,'W')]
  for z,selected in enumerate([range(1,65),[i for i in range(1,65)if mask(i)in important()]]):
   arms=list(selected)+[-1,-2,-3,-4]
   random.Random(48527+103*num+z).shuffle(arms)
   deck=[0]
   for u in range(0,len(arms),12):deck.extend(arms[u:u+12]+[0])
   for rev in (0,1):queue.extend((i,str(z*2+1+rev))for i in (deck[::-1]if rev else deck))
  plan.extend(dict(case=k,core=assign[k],method=prof(i),mode=i,ord=j,round=rd0)for j,(i,rd0) in enumerate(queue))
 write(tables/'schedule.csv',plan);log('CPU loads per cycle',loads,len(plan));return plan
def timing():
 for _ in range(150):
  if (meta/'compact.json').exists():break
  if (root/'log/compact').exists() and 'Traceback'in(root/'log/compact').read_text():break
  time.sleep(3)
 assert sha(prog(-3))==rd(meta/'compact.json')['DecoderApp']
 resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 k='RA_Johnny_s64_n33_q32'
 z=subprocess.run([prog(-3),'-b',outpath(31,k)],capture_output=True)
 assert z.returncode and b'identity'in z.stdout+z.stderr
 for cfg in cfgs:
  src=root/'tests'/cfg/'g63';f=root/'tests'/cfg/'slim';cmd=rd(src/'enc.cmd')
  cmd[3]=str(root/'slim/EncoderApp')
  assert cmd[2].isdigit() and cmd[3].endswith('EncoderApp')
  if cfg=='LB':
   run(cmd,f,'enc');assert sha(f/'v.bin')==sha(src/'v.bin') and sha(f/'enc.yuv')==sha(src/'enc.yuv')
  run([prog(-3),'-b',src/'v.bin','-o','dec.yuv','--OutputBitDepth=10','--UpscaledOutput=2','--SEIDecodedPictureHash=1'],f,'dec',0)
  assert sha(f/'dec.yuv')==sha(src/'enc.yuv') and 'N1-V3 mask=63' in (f/'dec.log').read_text()
 write(tables/'compact.csv',[dict(cfg=c,recon=sha(root/'tests'/c/'slim/dec.yuv'),stream=sha(root/'tests'/c/'g63/v.bin'),native_encode=int(c=='LB'),wrong_H_rejected=z.returncode)for c in cfgs])
 for j,key in enumerate(['LB_BQMall_s64_f32_q32','RA_Johnny_s64_n33_q32']):measure(key,-3,0,901,'SHA',True)
 for _ in range(200):
  if (meta/'spv.json').exists():break
  if 'Traceback' in (root/'log/spv').read_text():break
  time.sleep(3)
 assert sha(prog(-4))==rd(meta/'spv.json')['DecoderApp']
 reject=subprocess.run([prog(-4),'-b',outpath(63,'LB_BQMall_s64_f32_q37')],capture_output=True)
 assert reject.returncode and b'identity'in reject.stdout+reject.stderr
 checks=[]
 from streams import nal,typ
 for c in cfgs:
  f=root/'tests'/c/'spv';a=root/'tests'/c/'g63';stream=outpath(43,'crop'+c)
  if c=='LB':
   cmd=rd(a/'enc.cmd');cmd[3]=str(root/'spv/EncoderApp')
   run(cmd,f,'enc');assert sha(f/'v.bin')==sha(stream) and sha(f/'enc.yuv')==sha(a/'enc.yuv')
  run([prog(-4),'-b',stream,'-o','dec.yuv','--OutputBitDepth=10','--UpscaledOutput=2','--SEIDecodedPictureHash=1'],f,'dec',0)
  assert sha(f/'dec.yuv')==sha(a/'enc.yuv')and 'N1-V3 mask=43' in (f/'dec.log').read_text()
  if c=='RA':
   ls=list(nal(stream.read_bytes()));ix0=[j for j,(_,u)in enumerate(ls)if typ(u)==17]
   assert len(ix0)==2
   (f/'cra.bin').write_bytes(b''.join(i+j for i,j in ls[ix0[1]:]))
   run([prog(-4),'-b','cra.bin','-o','cra.yuv','--OutputBitDepth=10','--UpscaledOutput=2','--SEIDecodedPictureHash=1'],f,'cra',0)
   assert sha(f/'cra.yuv')==sha(a/'cra.yuv')
  checks.append(dict(cfg=c,recon=sha(f/'dec.yuv'),stream=sha(stream),native_encode=int(c=='LB'),reject63=reject.returncode))
 write(tables/'spv.csv',checks)
 for key in ('LB_BQMall_s64_f32_q32','RA_Johnny_s64_n33_q32'):measure(key,-4,0,902,'SHA',True)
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
