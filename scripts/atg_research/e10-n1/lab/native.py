from price import *
from streams import nal,typ
import batch_test as bt
from types import SimpleNamespace
s1=root.parent/'e10-st1'
s2=root.parent/'e10-st2'
ab=root.parent/'e10-ma1'
def encode(cfg,zone='bvi'):
 f=old/'pilot/Race128.yuv'
 p=s1/'tests/native'/cfg/'Current'
 q=rd(p/'ok.json');n=q['n'];assert q['source']==sha(f)and q['stream']==sha(p/'v.bin') and q['recon']==sha(p/'enc.yuv')
 conf=proj/'cfg'/('encoder_lowdelay_nx2High.cfg'if cfg=='LB'else'encoder_randomaccess_nx2High.cfg')
 assert sha(conf)==next(x for x in catalog if x['config']==cfg)['config_sha']
 a=root/'tests/native'/zone/cfg;e=root/zone/'EncoderApp';dec=root/zone/'DecoderApp'
 c=bt._encode_command(SimpleNamespace(encoder=e,cfgs=[conf],sequence_cfg=proj/'cfg/per-sequence/RaceHorsesC.cfg',input_path=f,bitstream='v.bin',recon='enc.yuv',write_recon=True,frames=n,qp=37,extra_args=['-wdt','128','-hgt','128','--SEIDecodedPictureHash=1','--OutputBitDepth=10','--PrintHexPSNR=1']))
 if (a/'ok.json').is_file():
  r=rd(a/'ok.json');assert sha(e)==r['encoder'] and sha(a/'v.bin')==r['stream'];return r
 identity='N1-R2 mask=31 SPS=0x6f1f'
 usage=run(c,a,'enc',4 if cfg=='LB' else 8)
 assert sha(a/'enc.yuv')==q['recon']
 if zone=='bvi':assert identity in(a/'enc.log').read_text()
 else:assert sha(a/'v.bin')==q['stream']
 def decode(d,file,label,skip=0):
  run([d,'-b',file,'-o',label+'.yuv','--OutputBitDepth=10','--UpscaledOutput=2','--SEIDecodedPictureHash=1'],a,label,4)
  t=(a/(label+'.log')).read_text(errors='replace');assert t.count('(OK)')==n-skip
  assert (identity in t)==(zone=='bvi')
  assert (a/(label+'.yuv')).read_bytes()==(p/'enc.yuv').read_bytes()[skip*128*128*3:]
 v=a/'v.bin';decode(dec,v,'dec')
 if cfg=='RA':
  l=list(nal(v.read_bytes()));ds=[i for i,(_,u)in enumerate(l)if typ(u)==17]
  assert len(ds)==2
  cra=a/'cra.bin';cra.write_bytes(b''.join(x+y for x,y in l[ds[1]:]));decode(dec,cra,'cra',32)
 elif zone=='bvi':decode(root/zone/'DecoderAnalyserApp',v,'analyser')
 if zone=='bvi':
  raw=p/'v.bin'
  run([root/'bin/Observer','-b',raw,'--SEIDecodedPictureHash=1'],a,'capture',2)
  t=dict(config=cfg,seq='RaceCrop',file=str(raw),sha256=sha(raw),frames=n,qp=37)
  reprice('crop'+cfg,zone,t,s2/'tests/native'/cfg/'trace/events.dat',a/'n1.dat',root/zone/'replay_n1')
  assert (root/'bvi/replay'/('crop'+cfg)/'31.bin').read_bytes()==v.read_bytes()
 res=dict(cohort=zone,cfg=cfg,frames=n,qp=37,encoder=sha(e),decoder=sha(dec),input=q['source'],stream=sha(v),raw=q['stream'],recon=q['recon'],checks='native_replay_bitexact'if zone=='bvi'else'Current_exact',**usage)
 put(a/'ok.json',res);log('native',cfg,res['checks']);return res
if __name__=='__main__':
 zone=sys.argv[1]if len(sys.argv)>1 else'bvi'
 with cf.ThreadPoolExecutor(2)as pool:a=list(pool.map(lambda cfg:encode(cfg,zone),['RA','LB']))
 write(tables/(zone+'_native.csv'),a)
