from validate import *
from streams import typ,nal
from types import SimpleNamespace
import batch_test as bt
def fixed_price(g,cfg,f,q,n):
 raw=q/'v.bin';audit=ab/'tests/native'/cfg/f'check{g}'/'sample.cmt'
 if not audit.is_file():
  audit=f/'sample.cmt'
  run([collect/str(g)/'CabacModelCollect','-b',raw,'-o',audit],f,'collect',10)
  assert (f/'collect.log').read_text().count('(OK)')==n
 plan=f/'single.txt';put(plan,'58 1048575\n')
 run([ab/'bin/replay_ma',g,audit,s2/'tests/native'/cfg/'trace/events.dat',plan,f/'x.dat',f/'counts.csv',root/'models'],f,'replay',10)
 out=dict(payload(raw.read_bytes(),f/'x.dat',[255,58],n));assert out[255]==raw.read_bytes()
 return signal(out[58],mid('R1',g,0))
def pilot(z,g,config,pin,open_app=None):
 control=z=='R1'
 base=s1/'tests/native'/config/'Current';q=rd(base/'ok.json');n=q['n'];t=0 if control else 7
 src=old/'pilot/Race128.yuv';assert sha(src)==q['source']and sha(base/'v.bin')==q['stream']and sha(base/'enc.yuv')==q['recon']
 enc=exe(z,g,'EncoderApp')if control else open_app
 dec=exe(z,g);folder=root/'native'/name(z,g,t)/config
 if (folder/'ok.json').exists():
  a=rd(folder/'ok.json');assert sha(enc)==a['encoder'] and sha(dec)==a['decoder'] and sha(folder/'v.bin')==a['stream'];return a
 conf=proj/'cfg'/('encoder_lowdelay_nx2High.cfg'if config=='LB'else'encoder_randomaccess_nx2High.cfg')
 assert sha(conf)==next(v for v in cat.values()if v['config']==config)['config_sha']
 cmd=bt._encode_command(SimpleNamespace(encoder=enc,cfgs=[conf],sequence_cfg=proj/'cfg/per-sequence/RaceHorsesC.cfg',input_path=src,bitstream='v.bin',recon='enc.yuv',write_recon=True,frames=n,qp=37,extra_args=['-wdt','128','-hgt','128','--SEIDecodedPictureHash=1','--OutputBitDepth=10','--PrintHexPSNR=1']))
 if not(folder/'built.json').exists():
  stats0=run(cmd,folder,'enc',pin)
  put(folder/'built.json',dict(encoder=sha(enc),**stats0))
 u=rd(folder/'built.json');assert u['encoder']==sha(enc)
 tag=f'identity=0x{mid(z,g,t):04X}'
 assert tag in(folder/'enc.log').read_text(),(folder,tag)
 assert sha(folder/'enc.yuv')==q['recon']
 v=folder/'v.bin'
 def check(app,st,stem,skip):
  run([app,'-b',st,'-o',stem+'.yuv','--SEIDecodedPictureHash=1','--OutputBitDepth=10','--UpscaledOutput=2'],folder,stem,pin)
  msg0=(folder/(stem+'.log')).read_text()
  assert tag in msg0 and msg0.count('(OK)')==n-skip and (folder/(stem+'.yuv')).read_bytes()==(base/'enc.yuv').read_bytes()[skip*128*128*3:]
 check(dec,v,'dec',0)
 if config=='RA':
  l=list(nal(v.read_bytes()));ds=[i for i,(_,b)in enumerate(l)if typ(b)==17];assert len(ds)==2
  cra=folder/'cra.bin';cra.write_bytes(b''.join(x+y for x,y in l[ds[1]:]));check(dec,cra,'cra',32)
 elif control and g==3:check(root/'G3/bin/release/DecoderAnalyserApp',v,'analyser',0)
 elif not control:check(root/'bin/DecoderAnalyserApp',v,'analyser',0)
 if control:expected=fixed_price(g,config,folder,base,n)
 else:
  from open_price import probe
  expected=probe(config,base,n)[g*10+t]
 assert v.read_bytes()==expected,(name(z,g,t),config,sha(v),hashlib.sha256(expected).hexdigest())
 a=dict(cfg=config,stage=z,group=g,task=t,method=name(z,g,t),frames=n,qp=37,control=q['stream'],stream=sha(v),input=sha(src),recon=q['recon'],encoder=sha(enc),decoder=sha(dec),cpu=u['cpu'],kib=u['kib'],verified='exact-stream-and-recon')
 put(folder/'ok.json',a);log('matched',a['method'],config,n);return a
if __name__=='__main__':
 if 'open'not in sys.argv:
  a=[pilot('R1',g,c,10)for g in [3,2,1]for c in cfgs]
  write(tables/'native_fixed.csv',a)
 else:
  def lane(c):
   return [pilot(z,g,c,0 if c=='LB' else 10,root/'bin'/f'E{g}7')for z,g in [('R3',3),('R2',2),('NT',4)]]
  with cf.ThreadPoolExecutor(2)as workers:a=sum(workers.map(lane,cfgs),[])
  write(tables/'native.csv',read('native_fixed')+a)
