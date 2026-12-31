from common import *
from streams import prefix,typ,nal
control=p/'e10-ma1/bin/Current/DecoderApp'
def target(tag='DecoderApp'):return proj/'bin/release'/tag
cases0=p/'e10-st1/tests/native'
def appbranch(t):
 dest=root/'bin'/f'Enc{t}'
 if t==6:return target('EncoderApp')
 name='EncoderLib';z='EncLib'
 f=proj/'source/Lib'/name/(z+'.cpp')
 cfg=proj/'build/vscode-r/source/Lib'/name/'CMakeFiles'/f'{name}.dir/flags.make'
 opt=sum((shlex.split(l.split(' = ')[1]) for l in cfg.read_text().splitlines() if l.startswith('CXX_')),[])
 obj=dest.with_suffix('.o')
 subprocess.run(['g++',*opt,f'-DJVET_BJUT_ATG_NL1={t*100+63}','-c',f,'-o',obj],check=True)
 w=proj/'build/vscode-r/source/App/EncoderApp';s=shlex.split((w/'CMakeFiles/EncoderApp.dir/link.txt').read_text())
 i=s.index('-o');s[i+1]=str(dest);s.insert(i,str(obj))
 subprocess.run(s,cwd=w,check=True)
 return dest
def native(t,c,app,core):
 folder=root/'native'/('N'+str(t))/c;folder.mkdir(exist_ok=True,parents=True)
 ref=cases0/c/'Current';stats0=rd(ref/'ok.json');n=stats0['n']
 assert sha(ref/'enc.yuv')==stats0['recon']and sha(ref/'v.bin')==stats0['stream']
 src=old/'pilot/Race128.yuv';assert sha(src)==stats0['source']
 cfg='encoder_randomaccess_nx2High.cfg' if c=='RA' else 'encoder_lowdelay_nx2High.cfg'
 params=[app,'-c',proj/'cfg'/cfg,'-c',proj/'cfg/per-sequence/RaceHorsesC.cfg','-i',src,'-q','37','-b','v.bin','-o','enc.yuv','-f',n,'-wdt',128,'-hgt',128,'--SEIDecodedPictureHash=1','--OutputBitDepth=10','--PrintHexPSNR=1']
 tag=f'identity=0x{0xf000+t*256+63:04X}'
 done=folder/'done.json'
 if done.exists():
  q=rd(done)
  if q['encoder']==sha(app)and q['decoder']==sha(target())and q['stream']==sha(folder/'v.bin'):return q
 start=folder/'encoded.json'
 if not start.exists()or rd(start)['app']!=sha(app):
  mr=run(params,folder,'encode',core)
  assert tag in (folder/'encode.log').read_text()
  assert sha(folder/'enc.yuv')==stats0['recon']
  put(start,dict(app=sha(app),**mr));os.sync()
 data=folder/'v.bin'
 def decode(program,stream,k,skip):
  u=run([program,'-b',stream,'-o',k+'.yuv','--SEIDecodedPictureHash=1','--OutputBitDepth=10','--UpscaledOutput=2'],folder,k,core)
  msg=(folder/(k+'.log')).read_text()
  assert tag in msg and msg.count('(OK)')==n-skip
  assert (folder/(k+'.yuv')).read_bytes()==(ref/'enc.yuv').read_bytes()[skip*128*128*3:]
  return u
 dec=decode(target(),data,'decoder',0)
 if c=='LB':
  decode(target('DecoderAnalyserApp'),data,'analyser',0)
 else:
  units=nal(data.read_bytes());sps=[i for i,(_,s)in enumerate(units) if typ(s)==17]
  assert len(sps)==2
  fr=folder/'cra.bin';fr.write_bytes(b''.join(a+b for a,b in units[sps[1]:]))
  decode(target(),fr,'cra',32)
 marker=dict(task=t,profile=t*100+63,cfg=c,identity=tag[9:],input=sha(src),frames=n,qp=37,stream=sha(data),recon=sha(folder/'enc.yuv'),reference=sha(ref/'enc.yuv'),encoder=sha(app),decoder=sha(target()),bits=count(data.read_bytes()),ref_bits=count((ref/'v.bin').read_bytes()),cpu=rd(start)['cpu'],decode_cpu=dec['cpu'],analyser='pass' if c=='LB'else'',cra='pass'if c=='RA'else'')
 put(done,marker);log('matched',t,c,n);os.sync()
 return marker
def generic():
 for c in ('LB','RA'):
  ref=cases0/c/'Current';n=rd(ref/'ok.json')['n']
  folder=root/'native'/'fallback'/c
  usage=run([target(),'-b',ref/'v.bin','-o','v.yuv','--SEIDecodedPictureHash=1','--OutputBitDepth=10'],folder,'read',2)
  msg=(folder/'read.log').read_text()
  assert msg.count('(OK)')==n and 'NL1 model='not in msg and sha(ref/'enc.yuv')==sha(folder/'v.yuv')
  log('Current accepted',c)
 oldfile=baseline(6,next(iter(cat)))
 cp=subprocess.run([target(),'-b',oldfile],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,cwd=folder)
 assert cp.returncode and b'E10 model mismatch' in cp.stdout,cp.stdout[-200:]
 put(root/'native/compat.json',dict(old=sha(oldfile),returncode=cp.returncode,CurrentLB=5,CurrentRA=41,decoder=sha(target())))
if __name__=='__main__':
 generic()
 def lane(t):
  a=appbranch(t)
  return [native(t,c,a,2 if t in (6,5)else 6)for c in ('LB','RA')]
 with cf.ThreadPoolExecutor(2)as pool:
  z=[]
  for a in pool.map(lane,[6,2,5,3]):z+=a;write(tables/'native.csv',z)
