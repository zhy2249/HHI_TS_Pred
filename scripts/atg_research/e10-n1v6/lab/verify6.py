from eval6 import *
from build6 import chosen,prog,basea
def app(i,exe='DecoderApp'):
 return root/'products'/str(i)/exe if i in chosen else prog(i,exe)
def stream(i,k):
 if i==-1:return v5/'replay'/k/'38.bin'
 if i==-3:return er/'streams/R0_G3_N1'/(k+'.bin')
 return root/'replay'/k/(str(i)+'.bin')if i>0 else Path(cases[k]['file'])
def ready(i):
 if i in chosen:return (root/'products'/str(i)/'pass.json').is_file()
 return (prog(i).parent/'DecoderApp.json').is_file()
def msgok(m,i):
 return f'V6-{i:02}-{name(i)}'in m and f'identity=0x{version(i):04X}'in m
def held(v,pin):
 i=int(v['mode']);k=v['case']
 base=root/'supplement'/k;f=base/f'{i}.json'
 code=app(i);path=stream(i,k)
 if f.exists():
  r=rd(f);assert r['binary']==sha(code)and r['stream']==v['stream']and r['log']==sha(base/f'{i}.log');return r
 assert v['stream']==sha(path)
 u=run([code,'-b',path,'--SEIDecodedPictureHash=1'],base,str(i),pin)
 msg=(base/f'{i}.log').read_text()
 hashes=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',msg)
 assert hashes==cases[k]['md5']and len(hashes)==int(v['frames'])
 if i:assert msgok(msg,i)
 r=dict(case=k,mode=i,method=name(i),cfg=v['cfg'],seq=v['seq'],qp=v['qp'],frames=len(hashes),stream=v['stream'],binary=sha(code),status='pass',log=sha(base/f'{i}.log'),peak=u['kib'])
 put(f,r);return r
def native(i):
 base=root/'testprod'/str(i)
 end=base/'done.json'
 prior=app(i,'EncoderApp')
 if end.is_file():
  z=rd(end);assert z['encoder']==sha(prior)and z['decoder']==sha(app(i));return z
 f=root/'tests/LB'/f'g{i}'
 cmd=rd(f/'enc.cmd');cmd[3]=str(prior);cmd[2]='9'
 run(cmd,base,'enc')
 assert sha(f/'enc.yuv')==sha(base/'enc.yuv') and sha(base/'v.bin')==sha(f/'v.bin')
 for cfg in cfgs:
  t=root/'tests'/cfg/f'g{i}'
  for exe,desc in ([('DecoderApp','LB'),(basea,'analysis')]if cfg=='LB'else[('DecoderApp','RA'),('DecoderApp','cra')]):
   file=t/('cra.bin'if desc=='cra'else'v.bin')
   run([app(i,exe),'-b',file,'-o',desc+'.yuv','--OutputBitDepth=10','--UpscaledOutput=2','--SEIDecodedPictureHash=1'],base,desc,9)
   label=(base/(desc+'.log')).read_text()
   assert msgok(label,i)and label.count('(OK)')==(5 if cfg=='LB'else 9 if desc=='cra'else 41)
   assert sha(base/(desc+'.yuv'))==sha(t/('cra.yuv'if desc=='cra'else'enc.yuv'))
 z=dict(mode=i,version=name(i),encoder=sha(prior),decoder=sha(app(i)),analyser=sha(app(i,basea)),LB_stream=sha(base/'v.bin'),RA_stream=sha(root/'tests/RA'/f'g{i}'/'v.bin'),lb=sha(base/'LB.yuv'),ra=sha(base/'RA.yuv'),cra=sha(base/'cra.yuv'),sha='match')
 put(end,z);log('package LB/RA',i);return z
if __name__=='__main__':
 resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 seq=[0,31,4,8,33,36,38,23,34,37,35,19,27]
 record=[]
 for i in seq:
  if i:
   while not ready(i):time.sleep(5)
  for v in read('hold_points'):
   if int(v['mode'])==i:record.append(held(v,9))
  log('hold',i,len(record))
  subprocess.run(['sync','-f',root])
 write(tables/'held_decode.csv',record)
 a=[]
 for i in chosen:
  while not all((root/'tests'/c/f'g{i}'/'pass.json').exists()for c in cfgs):time.sleep(3)
  a.append(native(i))
 write(tables/'native_release.csv',a);log('verified all')

