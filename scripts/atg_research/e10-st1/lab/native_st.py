from reprice import *
from emit import variants
from types import SimpleNamespace
sys.path.insert(0,str(lab/'host'))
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
def labelset():
 return [('Current',0,-1)]+[(identity(h,f),h,f)for h,f in variants()]
def enc(name,cfg,n,cpu):
 d=root/'tests/native'/cfg/name;app=root/'bin'/name/'EncoderApp'
 ref=crop()
 config=proj/'cfg'/('encoder_lowdelay_nx2High.cfg'if cfg=='LB'else'encoder_randomaccess_nx2High.cfg')
 c=bt._encode_command(SimpleNamespace(encoder=app,cfgs=[config],sequence_cfg=proj/'cfg/per-sequence/RaceHorsesC.cfg',input_path=ref,bitstream='v.bin',recon='enc.yuv',write_recon=True,frames=n,qp=37,extra_args=['-wdt','128','-hgt','128','--SEIDecodedPictureHash=1','--OutputBitDepth=10','--PrintHexPSNR=1']))
 if (d/'ok.json').is_file():
  r=rd(d/'ok.json')
  assert sha(app)==r['binary']and sha(d/'v.bin')==r['stream'] and r['n']==n
  return r
 usage=run(c,d,'enc',cpu)
 s=(d/'enc.log').read_text()
 assert len(re.findall(r'^POC\s',s,re.M))==n and s.count('[MD5:')==n
 if name not in ('Current','off'):assert 'run='+('H'if name=='clean-H'else name)+' ' in s
 v=d/'v.bin';raw=v.read_bytes()
 decoder=root/'bin'/name/'DecoderApp'
 def decode(it,input,recon,frames,app):
  r=run([app,'-b',input,'-o',it+'.yuv','--SEIDecodedPictureHash=1','--OutputBitDepth=10','--UpscaledOutput=2'],d,it,cpu)
  assert (d/(it+'.log')).read_text().count('(OK)')==frames
  assert (d/(it+'.yuv')).read_bytes()==recon
  return r
 rec=(d/'enc.yuv').read_bytes();assert len(rec)==n*128*128*3
 decode('dec',v,rec,n,decoder)
 if name=='clean-H':decode('analyser',v,rec,n,root/'bin/clean-H/DecoderAnalyserApp')
 if cfg=='RA':
  x=list(nal(raw));ix=[i for i,(_,q)in enumerate(x) if typ(q)==17]
  assert len(ix)==2
  cra=d/'seek.bin';cra.write_bytes(b''.join(a+b for a,b in x[ix[1]:]))
  decode('seek',cra,rec[32*128*128*3:],n-32,decoder)
 r=dict(method=name,config=cfg,qp=37,n=n,bytes=len(raw),bits=count(raw),stream=sha(v),binary=sha(app),decoder=sha(decoder),recon=sha(d/'enc.yuv'),source=sha(ref),**usage)
 if name!='Current':
  base=rd(d.parent/'Current/ok.json')
  assert base['recon']==r['recon']
  if name=='off':assert base['stream']==r['stream']
  if name=='clean-H':assert r['stream']==rd(d.parent/'H/ok.json')['stream']
 put(d/'ok.json',r);log('encoded',name,cfg,round(usage['cpu'],2),usage['kib'])
 return r
def compare(cfg,n,profiles):
 a=root/'tests/native'/cfg
 raw=(a/'Current/v.bin').read_bytes()
 d=a/'trace';d.mkdir(parents=True,exist_ok=True)
 run([root/'bin/TraceReader','-b',a/'Current/v.bin'],d,'trace',10)
 plan=d/'plan.txt';put(plan,''.join(f'{h} {f}\n'for _,h,f in profiles))
 run([root/'bin/price',d/'events.dat',d,plan,root/'models'],d,'price',10)
 for name,h,f in profiles:
  z,_=rewrite(raw,d/'0_-1',d/f'{h}_{f}',n)
  if h:z=signal(z,tag(h,f))
  assert z==(a/name/'v.bin').read_bytes(),(name,cfg)
 log('stream check',cfg,len(profiles),'passed')
def main():
 tests=labelset();entries=[]
 for cfg,n,seq in [('LB',5,tests),('RA',41,[r for r in tests if r[0]in ('Current','R_split01')])]:
  for name,h,f in seq:entries.append(enc(name,cfg,n,10))
  compare(cfg,n,seq)
 write(tables/'native.csv',entries)
if __name__=='__main__':main()
