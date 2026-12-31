from validate import *
from tempfile import TemporaryDirectory
def encoder(u):
 if u=='X3':return enc
 g=info[u]['mode'];dest=root/'bin'/('Encoder_'+u)
 def obj(scope,stem,b):
  name=scope.split('/')[-1]
  cfg=proj/f'build/vscode-r/source/{scope}/CMakeFiles/{name}.dir/flags.make'
  opts=sum((shlex.split(l.split(' = ')[1])for l in cfg.read_text().splitlines()if l.startswith('CXX_')),[])
  f=proj/'source'/scope/(stem+'.cpp')
  subprocess.run(['g++',*opts,'-DJVET_BJUT_FD2_MODE='+str(g),'-c',f,'-o',b],check=True)
 w=proj/'build/vscode-r/source/App/EncoderApp';s=shlex.split((w/'CMakeFiles/EncoderApp.dir/link.txt').read_text())
 with TemporaryDirectory(dir=root/'work')as temp:
  f=Path(temp)/'app.o';b=Path(temp)/'lib.o'
  obj('App/EncoderApp','encmain',f);obj('Lib/EncoderLib','EncLib',b)
  s[s.index('CMakeFiles/EncoderApp.dir/encmain.cpp.o')]=str(f)
  i=s.index('-o');s[i+1]=str(dest);s.insert(i,str(b));subprocess.run(s,cwd=w,check=True)
 return dest
def verify(u,app,c,pin):
 folder=root/'native'/u/c;folder.mkdir(parents=True,exist_ok=True)
 ref0=p/'e10-st1/tests/native'/c/'Current';q=rd(ref0/'ok.json')
 file0=old/'pilot/Race128.yuv';assert sha(file0)==q['source'] and sha(ref0/'enc.yuv')==q['recon']
 n=q['n'];stream=folder/'v.bin'
 cfg='encoder_randomaccess_nx2High.cfg' if c=='RA'else 'encoder_lowdelay_nx2High.cfg'
 args=[app,'-c',proj/'cfg'/cfg,'-c',proj/'cfg/per-sequence/RaceHorsesC.cfg','-i',file0,'-q',37,'-b','v.bin','-o','rec.yuv','-f',n,'-wdt',128,'-hgt',128,'--SEIDecodedPictureHash=1','--OutputBitDepth=10','--PrintHexPSNR=1']
 tag='mode='+str(info[u]['mode'])+' identity='+info[u]['sps']
 receipt=folder/'encoded.json'
 if not receipt.exists()or rd(receipt)['encoder']!=appid(app):
  r=run(args,folder,'enc',pin)
  assert tag in(folder/'enc.log').read_text() and sha(folder/'rec.yuv')==q['recon']
  put(receipt,dict(encoder=appid(app),stream=sha(stream),**r))
 assert sha(stream)==rd(receipt)['stream']and sha(folder/'rec.yuv')==q['recon']
 def test(name,f,d,skip):
  run([d,'-b',f,'-o',name+'.yuv','--SEIDecodedPictureHash=1','--OutputBitDepth=10','--UpscaledOutput=2'],folder,name,pin)
  msg=(folder/(name+'.log')).read_text()
  assert tag in msg and msg.count('(OK)')==n-skip
  assert (folder/(name+'.yuv')).read_bytes()==(ref0/'enc.yuv').read_bytes()[skip*128*128*3:]
 test('decode',stream,dec,0)
 if c=='LB':test('analyser',stream,rel/'DecoderAnalyserApp',0)
 else:
  parts=nal(stream.read_bytes());a=[i for i,z in enumerate(parts)if typ(z[1])==17];assert len(a)==2
  f=folder/'cra.bin';f.write_bytes(b''.join(i+j for i,j in parts[a[1]:]));test('cra',f,dec,32)
 log('passed',u,c,n)
 return dict(key=u,mode=info[u]['mode'],sps=info[u]['sps'],cfg=c,n=n,bits=count(stream.read_bytes()),refbits=q['bits'],encoder=appid(app),decoder=appid(dec),sha=sha(stream),recon=q['recon'],enc_cpu=rd(receipt)['cpu'],cra='pass'if c=='RA'else'',analyser='pass'if c=='LB'else'')
def checkfallback():
 folder=root/'native/guard';ref0=p/'e10-st1/tests/native/LB/Current'
 run([dec,'-b',ref0/'v.bin','--SEIDecodedPictureHash=1','--OutputBitDepth=10','-o','anchor.yuv'],folder,'ref',0)
 assert sha(folder/'anchor.yuv')==sha(ref0/'enc.yuv')
 oldv=E/'streams/R0_G3_all'/(next(iter(cat))+'.bin')
 raw=subprocess.run([dec,'-b',oldv],cwd=folder,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 assert raw.returncode and b'E10 model mismatch'in raw.stdout
 put(tables/'guard.json',dict(app=appid(dec),reject=sha(oldv),status=raw.returncode,current=sha(folder/'anchor.yuv')))
if __name__=='__main__':
 checkfallback()
 def lane(i):
  a=[];k=['X3','X5'][i];app=encoder(k)
  for cfg in ('LB','RA'):a.append(verify(k,app,cfg,2+i*4))
  return a
 with cf.ThreadPoolExecutor(2)as pool:results=sum(pool.map(lane,range(2)),[])
 write(tables/'native.csv',results);os.sync()

