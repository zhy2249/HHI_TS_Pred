from registry import *
from build5 import build
from streams import nal,typ
from types import SimpleNamespace
import batch_test as bt
def enc(g,cfg,pin):
 ref=old/'pilot/Race128.yuv'
 q=s1/'tests/native'/cfg/'Current';prior=rd(q/'ok.json');n=prior['n']
 assert sha(ref)==prior['source'] and sha(q/'enc.yuv')==prior['recon']
 f=root/'tests'/cfg/f'g{g}'
 encapp=app(g or -1,'EncoderApp')
 dec=app(g or -1)
 if (f/'pass.json').exists():
  r=rd(f/'pass.json');assert r['encoder']==sha(encapp)and r['decoder']==sha(dec)and r['stream']==sha(f/'v.bin')
  return r
 rc=proj/'cfg'/('encoder_lowdelay_nx2High.cfg'if cfg=='LB'else'encoder_randomaccess_nx2High.cfg')
 assert sha(rc)==next(t['config_sha']for t in cat.values()if t['config']==cfg)
 cmd=bt._encode_command(SimpleNamespace(encoder=encapp,cfgs=[rc],sequence_cfg=proj/'cfg/per-sequence/RaceHorsesC.cfg',input_path=ref,bitstream='v.bin',recon='enc.yuv',write_recon=True,frames=n,qp=37,extra_args=['-wdt','128','-hgt','128','--SEIDecodedPictureHash=1','--OutputBitDepth=10','--PrintHexPSNR=1']))
 if not (f/'encoded.json').is_file():
  usage=run(cmd,f,'enc',pin)
  put(f/'encoded.json',dict(app=sha(encapp),usage=usage))
 zz=rd(f/'encoded.json')
 assert zz['app']==sha(encapp)
 m=g;txt=f'V5-{actual(g):02}-{name(actual(g))}'
 assert sha(f/'enc.yuv')==prior['recon']
 if g:assert txt in (f/'enc.log').read_text()
 v=f/'v.bin'
 if g:
  assert v.read_bytes()==stream(m,'crop'+cfg).read_bytes(),('different',g,cfg)
 else:assert sha(v)==prior['stream']
 def test(d,src,label,skip=0):
  run([d,'-b',src,'-o',label+'.yuv','--OutputBitDepth=10','--UpscaledOutput=2','--SEIDecodedPictureHash=1'],f,label,pin)
  text=(f/(label+'.log')).read_text(errors='replace')
  assert text.count('(OK)')==n-skip and (txt in text)==bool(g)
  assert (f/(label+'.yuv')).read_bytes()==(q/'enc.yuv').read_bytes()[skip*128*128*3:]
 test(dec,v,'dec')
 if cfg=='RA':
  l=list(nal(v.read_bytes()));sp=[i for i,(_,u)in enumerate(l)if typ(u)==17]
  assert len(sp)==2
  cra=f/'cra.bin';cra.write_bytes(b''.join(x+y for x,y in l[sp[1]:]));test(dec,cra,'cra',32)
 elif g and app(g,'DecoderAnalyserApp').exists():test(app(g,'DecoderAnalyserApp'),v,'analyser')
 result=dict(mode=g,method=name(g),cfg=cfg,frames=n,qp=37,source=prior['source'],encoder=sha(encapp),decoder=sha(dec),stream=sha(v),recon=prior['recon'],status='replay_byte_exact'if g else'original_byte_exact',cpu=zz['usage']['cpu'],kib=zz['usage']['kib'])
 put(f/'pass.json',result);log('native',cfg,g,result['status']);return result
def one(g,pin):
 if g>0:
  build(g,True)
  w=cm/'Contexts.cpp'
  f=bin0/str(g);src=f/'Contexts.cpp'
  if not (f/'DecoderAnalyserApp').is_file():
   obj=f/'Analyser.o'
   run(['g++',*flags('CommonAnalyserLib'),'-I'+str(cm),'-c',src,'-o',obj],f,'analyser')
   bind('DecoderAnalyserApp',[obj],f/'DecoderAnalyserApp')
 return [enc(g,c,pin)for c in cfgs]
if __name__=='__main__':
 ar=list(map(int,sys.argv[1:]))or [0,1,21,14]
 with cf.ThreadPoolExecutor(4)as pool:rr=sum(pool.map(lambda t:one(t,2*(ar.index(t)%4)),ar),[])
 write(tables/'native.csv',rr)
