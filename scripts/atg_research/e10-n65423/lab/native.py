from price import *
from streams import nal,typ
from types import SimpleNamespace
import batch_test as bt
def crop(cfg):
 a=root/'tests'/cfg/'observer'
 f=s1/'tests/native'/cfg/'Current';sig=rd(f/'ok.json')
 if not(a/'ready.json').is_file():
  assert sha(f/'v.bin')==sig['stream']
  run([root/'bin/Observer','-b',f/'v.bin','--SEIDecodedPictureHash=1'],a,'collect',2)
  assert (a/'collect.log').read_text().count('(OK)')==sig['n']
  put(a/'ready.json',sig)
def enc(g,cfg,pin):
 ref=old/'pilot/Race128.yuv'
 q=s1/'tests/native'/cfg/'Current';prior=rd(q/'ok.json');n=prior['n']
 assert sha(ref)==prior['source'] and sha(q/'enc.yuv')==prior['recon']
 f=root/'tests'/cfg/f'g{g}'
 app=root/'bin'/f'g{g}'/'EncoderApp' if g else root/'off/EncoderApp'
 dec=root/'bin/DecoderApp' if g else root/'off/DecoderApp'
 if (f/'pass.json').exists():
  r=rd(f/'pass.json');assert r['encoder']==sha(app)and r['decoder']==sha(dec)and r['stream']==sha(f/'v.bin')
  return r
 rc=proj/'cfg'/('encoder_lowdelay_nx2High.cfg'if cfg=='LB'else'encoder_randomaccess_nx2High.cfg')
 assert sha(rc)==next(t['config_sha']for t in cat.values()if t['config']==cfg)
 cmd=bt._encode_command(SimpleNamespace(encoder=app,cfgs=[rc],sequence_cfg=proj/'cfg/per-sequence/RaceHorsesC.cfg',input_path=ref,bitstream='v.bin',recon='enc.yuv',write_recon=True,frames=n,qp=37,extra_args=['-wdt','128','-hgt','128','--SEIDecodedPictureHash=1','--OutputBitDepth=10','--PrintHexPSNR=1']))
 if not (f/'encoded.json').is_file():
  usage=run(cmd,f,'enc',pin)
  put(f/'encoded.json',dict(app=sha(app),usage=usage))
 zz=rd(f/'encoded.json')
 assert zz['app']==sha(app)
 m=mx(g)if g else 0
 txt=f'NX-R1 mask={tag(g,m)} SPS=0x{identity(g,m):04x}'
 assert sha(f/'enc.yuv')==prior['recon']
 if g:assert txt in (f/'enc.log').read_text()
 v=f/'v.bin'
 if g:
  source=dict(config=cfg,seq='RaceCrop',file=str(q/'v.bin'),sha256=prior['stream'],frames=n,qp=37)
  reprice('crop'+cfg,g,source,s2/'tests/native'/cfg/'trace/events.dat',f.parent/'observer'/f'n{g}.dat')
  assert v.read_bytes()==(root/f'N{g}'/'replay'/('crop'+cfg)/f'{m}.bin').read_bytes(),('different',g,cfg)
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
 elif g:test(root/'bin/DecoderAnalyserApp',v,'analyser')
 result=dict(task=g,mask=m,cfg=cfg,frames=n,qp=37,source=prior['source'],encoder=sha(app),decoder=sha(dec),stream=sha(v),recon=prior['recon'],status='replay_byte_exact'if g else'original_byte_exact',cpu=zz['usage']['cpu'],kib=zz['usage']['kib'])
 put(f/'pass.json',result);log('native',cfg,g,result['status']);return result
if __name__=='__main__':
 if 'off'in sys.argv:
  for c in ['LB','RA']:crop(c)
  for cfg in ['LB','RA']:enc(0,cfg,10)
 else:
  jobs=[(g,c)for g in order for c in ('RA','LB')]
  def lane(i):return [enc(g,c,2+i*3)for g,c in jobs[i::3]]
  with cf.ThreadPoolExecutor(3)as pool:result=sum(pool.map(lane,[0,1,2]),[])
  write(tables/'native.csv',result+[enc(0,c,10)for c in ('LB','RA')])
