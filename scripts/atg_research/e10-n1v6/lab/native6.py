from build6 import *
from streams import nal,typ
from types import SimpleNamespace
import batch_test as bt
def enc(g,cfg,pin):
 ref=old/'pilot/Race128.yuv'
 q=s1/'tests/native'/cfg/'Current';prior=rd(q/'ok.json');n=prior['n']
 assert sha(ref)==prior['source'] and sha(q/'enc.yuv')==prior['recon']
 f=root/'tests'/cfg/f'g{g}'
 encapp=prog(g or -2,'EncoderApp')
 dec=prog(g or -2)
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
 m=g;txt=f'V6-{g:02}-{name(g)}'
 assert sha(f/'enc.yuv')==prior['recon']
 if g:assert txt in (f/'enc.log').read_text()
 v=f/'v.bin'
 if g:
  assert v.read_bytes()==(root/'replay'/('crop'+cfg)/f'{g}.bin').read_bytes(),('different',g,cfg)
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
 elif g and prog(g,'DecoderAnalyserApp').exists():test(prog(g,'DecoderAnalyserApp'),v,'analyser')
 result=dict(mode=g,method=name(g),cfg=cfg,frames=n,qp=37,source=prior['source'],encoder=sha(encapp),decoder=sha(dec),stream=sha(v),recon=prior['recon'],status='replay_byte_exact'if g else'original_byte_exact',cpu=zz['usage']['cpu'],kib=zz['usage']['kib'])
 put(f/'pass.json',result);subprocess.run(['sync','-f',str(f)]);log('native',cfg,g,result['status']);return result
def job(g,pin):
 target=prog(g or -2,'EncoderApp')
 while not (target.is_file() and ((target.parent/'DecoderAnalyserApp.json').is_file()if g else(root/'off.ready').is_file())):time.sleep(3)
 a=[enc(g,c,pin)for c in cfgs];subprocess.run(['sync','-f',root]);return a
if __name__=='__main__':
 seq=[31,35,38,23,34,37,27,19,0]
 def lane(i):return sum([job(g,3)for g in seq[i::1]],[])
 with cf.ThreadPoolExecutor(1)as pool:r=sum(pool.map(lane,range(1)),[])
 write(tables/'native.csv',r);log('passed',len(r))
