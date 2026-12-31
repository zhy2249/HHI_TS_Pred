from ledger import *
from types import SimpleNamespace
import batch_test as bt
def crop():
 f=old/'pilot/Race128.yuv'
 data=(Path.home()/'videos/classC/RaceHorses_832x480_30.yuv')
 h=hashlib.sha256()
 with data.open('rb')as raw:
  for i in range(74):
   for sub in (1,2,2):
    w=832//sub;bh=480//sub;buf=raw.read(w*bh)
    for y in range(176//sub,304//sub):
     h.update(buf[y*w+352//sub:y*w+480//sub])
 assert h.hexdigest()==sha(f)
 return f
def build_alt(ms,g):
 base=root/'builds/universal';build=base/'build/vscode-r'
 f=base/'source/Lib/CommonLib/Contexts.cpp';n=label(ms,g)
 dest=root/'bin'/n/'EncoderApp'
 if dest.exists():return dest
 dest.parent.mkdir(exist_ok=True)
 w=build/'source/Lib/CommonLib/CMakeFiles/CommonLib.dir/flags.make'
 args=sum([shlex.split(t.split(' = ')[1])for t in w.read_text().splitlines()if re.match(r'CXX_(DEFINES|INCLUDES|FLAGS) = ',t)],[])
 obj=root/'builds'/(n+'.o')
 run(['g++',*args,'-DJVET_BJUT_ATG_E10_ST2='+str(ms),'-DJVET_BJUT_ATG_E10_ST2_SCOPE='+str(g),'-c',f,'-o',obj],dest.parent,'compile',10)
 w=build/'source/App/EncoderApp';args=shlex.split((w/'CMakeFiles/EncoderApp.dir/link.txt').read_text())
 args[args.index('-o')+1]=str(dest)
 args.insert(args.index('-o'),str(obj))
 subprocess.run(args,cwd=w,check=True)
 return dest
def enc(ms,g,cfg,n,off=False):
 title='off'if off else label(ms,g)
 folder=root/'tests/native'/cfg;d=folder/title;d.mkdir(parents=True,exist_ok=True)
 app=root/'bin'/('off' if off else 'Current'if not ms else'universal')/'EncoderApp'
 if ms and (ms,g)!=(15,-1):app=build_alt(ms,g)
 if (d/'done.json').is_file():
  r=rd(d/'done.json')
  assert sha(app)==r['enc']and sha(d/'v.bin')==r['stream']and r['n']==n
  return r
 ref=crop()
 conf=proj/'cfg'/('encoder_lowdelay_nx2High.cfg'if cfg=='LB'else'encoder_randomaccess_nx2High.cfg')
 cmd=bt._encode_command(SimpleNamespace(encoder=app,cfgs=[conf],sequence_cfg=proj/'cfg/per-sequence/RaceHorsesC.cfg',input_path=ref,bitstream='v.bin',recon='enc.yuv',write_recon=True,frames=n,qp=37,extra_args=['-wdt','128','-hgt','128','--SEIDecodedPictureHash=1','--OutputBitDepth=10','--PrintHexPSNR=1']))
 if not ms and not off:
  q=root.parent/'e10-st1/tests/native'/cfg/'Current'
  p=rd(q/'ok.json')
  assert sha(ref)==p['source']and sha(app)==p['binary'] and sha(q/'v.bin')==p['stream']and sha(q/'enc.yuv')==p['recon']
  assert n==p['n'] and rd(q/'enc.cmd')[3:]==[str(t).replace(str(root),str(stock.parent))for t in cmd]
  for name in ['enc.yuv','enc.log','v.bin','enc.time','enc.cmd']:shutil.copy2(q/name,d/name)
  u=rd(d/'enc.time')
 else:u=run(cmd,d,'enc',10)
 text=(d/'enc.log').read_text()
 assert len(re.findall(r'^POC\s',text,re.M))==n
 mark=f'E10-ST2-r1 mask={ms} scope={g} identity=0x{0xE800+pid(ms,g):04X}'
 if ms:assert mark in text,(mark,text[:520])
 v=d/'v.bin';recon=(d/'enc.yuv').read_bytes();assert len(recon)==128*128*n*3
 decoder=root/'bin'/('off'if off else'universal')/'DecoderApp'
 def decode(it,src,start,reader):
  run([reader,'-b',src,'-o',it+'.yuv','--SEIDecodedPictureHash=1','--OutputBitDepth=10','--UpscaledOutput=2'],d,it,10)
  out=(d/(it+'.log')).read_text();assert out.count('(OK)')==n-start
  if ms:assert mark in out
  assert (d/(it+'.yuv')).read_bytes()==recon[start*128*128*3:]
 decode('dec',v,0,decoder)
 if (ms,g,cfg)==(15,-1,'LB'):decode('analyser',v,0,decoder.parent/'DecoderAnalyserApp')
 if cfg=='RA':
  x=list(nal(v.read_bytes()));seq=[i for i,(_,b)in enumerate(x)if typ(b)==17]
  assert len(seq)==2;cra=d/'seek.bin';cra.write_bytes(b''.join(a+b for a,b in x[seq[1]:]));decode('seek',cra,32,decoder)
 assert sha(d/'enc.yuv')==sha(folder/'Current/enc.yuv')
 if off:assert sha(v)==sha(folder/'Current/v.bin')
 r=dict(cfg=cfg,method=title,qp=37,n=n,origin='new'if ms or off else 'archived ST1 Current',bits=count(v.read_bytes()),enc=sha(app),dec=sha(decoder),stream=sha(v),reconstruction=sha(d/'enc.yuv'),raw=sha(ref),**u)
 put(d/'done.json',r);log('native',title,cfg,round(u['cpu'],2),r['bits'])
 return r
def compare(cfg,n):
 folder=root/'tests/native'/cfg
 t=folder/'trace';t.mkdir(exist_ok=True)
 raw=folder/'Current/v.bin'
 run([root/'bin/TraceReader','-b',raw,'--SEIDecodedPictureHash=1'],t,'observe',10)
 assert (t/'observe.log').read_text().count('(OK)')==n
 one(cfg,dict(role='test',config=cfg,seq='RaceCrop',qp=37,file=str(raw),sha256=sha(raw),frames=n,start=0),t)
 for r in rows(t/'points.csv'):
  q=folder/r['method']/'v.bin'
  if q.is_file():assert sha(q)==r['stream']
 log('byte check',cfg)
def tests():
 d=root/'tests/native/LB'
 commands=[('universal',stock.parent/'tests/native/LB/H/v.bin'),('off',d/'HSPF_all/v.bin')]
 resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 for label0,src in commands:
  r=subprocess.run([root/'bin'/label0/'DecoderApp','-b',src],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
  assert r.returncode and b'ST2' in r.stdout,r.stdout[-340:]
 log('unsupported identities rejected')
if __name__=='__main__':
 out=[]
 for cfg,frames,ps in [('LB',5,[(0,-1),(15,-1),(1,12),(2,0),(4,2),(8,10),(14,12)]),('RA',41,[(0,-1),(15,-1)])]:
  for i,j in ps:out.append(enc(i,j,cfg,frames))
  compare(cfg,frames)
 while not (root/'bin/off/DecoderAnalyserApp').is_file():time.sleep(3)
 out.append(enc(0,-1,'LB',5,True));tests();write(tables/'native.csv',out)
 log('done',len(out))
