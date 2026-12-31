from prices import *
from alts import program,tag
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
def enc(g,x,cfg,n):
 ref=crop()
 title=label(g,x)if g else'off'
 folder=root/'tests/native'/cfg;a=folder/title
 q=s1/'tests/native'/cfg/'Current'
 e=program(g,x,'EncoderApp')if g else program('off',0,'EncoderApp')
 dec=program(g,x)if g else program('off',0)
 ref0=rd(q/'ok.json')
 assert sha(ref)==ref0['source'] and sha(q/'v.bin')==ref0['stream'] and sha(q/'enc.yuv')==ref0['recon'] and n==ref0['n']
 cfgroot=root/'builds'/str(g)/'cfg'
 conf=cfgroot/('encoder_lowdelay_nx2High.cfg'if cfg=='LB'else'encoder_randomaccess_nx2High.cfg')
 c=bt._encode_command(SimpleNamespace(encoder=e,cfgs=[conf],sequence_cfg=cfgroot/'per-sequence/RaceHorsesC.cfg',input_path=ref,bitstream='v.bin',recon='enc.yuv',write_recon=True,frames=n,qp=37,extra_args=['-wdt','128','-hgt','128','--SEIDecodedPictureHash=1','--OutputBitDepth=10','--PrintHexPSNR=1']))
 if (a/'ok.json').is_file():
  d=rd(a/'ok.json');assert d['encoder']==sha(e)and d['decoder']==sha(dec)and sha(a/'v.bin')==d['stream']
  return d
 jobs=run(c,a,'enc',0)
 assert sha(a/'enc.yuv')==ref0['recon']
 if g:assert tag(g,x)in (a/'enc.log').read_text()
 def check(app,file,step,skip):
  run([app,'-b',file,'-o',step+'.yuv','--SEIDecodedPictureHash=1','--OutputBitDepth=10','--UpscaledOutput=2'],a,step,0)
  t=(a/(step+'.log')).read_text();assert t.count('(OK)')==n-skip
  if g:assert tag(g,x)in t
  assert (a/(step+'.yuv')).read_bytes()==(q/'enc.yuv').read_bytes()[skip*128*128*3:]
 v=a/'v.bin';check(dec,v,'dec',0)
 if cfg=='RA':
  l=list(nal(v.read_bytes()));ds=[i for i,(_,b)in enumerate(l)if typ(b)==17]
  assert len(ds)==2
  cra=a/'cra.bin';cra.write_bytes(b''.join(x+y for x,y in l[ds[1]:]));check(dec,cra,'cra',32)
 if g==3 and cfg=='LB' and x==7:check(program(3,7,'DecoderAnalyserApp'),v,'analyse',0)
 if not g:assert sha(v)==ref0['stream']
 rec=dict(method=title,cfg=cfg,n=n,qp=37,encoder=sha(e),decoder=sha(dec),stream=sha(v),bits=count(v.read_bytes()),recon=sha(a/'enc.yuv'),input=sha(ref),**jobs)
 put(a/'ok.json',rec);log('native',title,cfg,round(jobs['cpu'],2))
 return rec
def compare(g,cfg,n):
 folder=root/'tests/native'/cfg
 a=folder/('check'+str(g));a.mkdir(exist_ok=True)
 raw=s1/'tests/native'/cfg/'Current/v.bin'
 base=p/'atg-training/HHI_TS_pred/runs/atg_training/seed'
 cm=a/'sample.cmt'
 if not cm.is_file():run([base/str(g)/'CabacModelCollect','-b',raw,'-o',cm],a,'observe',0)
 assert (a/'observe.log').read_text().count('(OK)')==n
 shutil.copyfile(s2/'tests/native'/cfg/'trace/events.dat',a/'events.dat')
 v=dict(role='pilot',config=cfg,seq='RaceCrop',qp=37,file=str(raw),sha256=sha(raw),frames=n,start=0,folder=str(a))
 for stage in ['A','B']:
  data=single(g,cfg,stage,v)
  for r in data:
   cand=folder/r['run']/'v.bin'
   if cand.is_file():assert sha(cand)==r['stream']
 log('byte verified',g,cfg)
def main():
 out=[]
 for g in [2,1,3,0]:
  f=root/'bin'/str(g)/('extras.json' if g else 'built.json')
  end=time.time()+1900
  while not f.exists():
   assert time.time()<end
   time.sleep(4)
  for x in ([4,7,fullmap[g],70 if g==2 else 51] if g else [0]):
   out.append(enc(g,x,'LB',5))
  if g:compare(g,'LB',5)
  if g==3:
   out.append(enc(g,7,'RA',41));compare(g,'RA',41)
 write(tables/'native.csv',out)
 log('native done',len(out))
if __name__=='__main__':main()
