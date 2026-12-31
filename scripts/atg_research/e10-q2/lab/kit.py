from price import *
import tempfile
def make_zip(out,entries):
 seen=set()
 with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5)as z:
  for k,t in entries:
   assert k not in seen and not k.startswith('/') and '..'not in Path(k).parts
   z.write(t,k);seen.add(k)
 with zipfile.ZipFile(out)as z:assert not z.testzip()
 log('pack',out.name,out.stat().st_size,len(seen))
def package():
 full=[];src=[];before=B/'release/NJ3-Q1-HHI.zip'
 with zipfile.ZipFile(before)as z:
  for fn in z.namelist():
   f=root/fn
   assert f.is_file()and fn.startswith('HHI/')
   if fn=='HHI/README-Q1.md':continue
   full.append((fn,f))
   if fn.startswith('HHI/source/'):src.append((fn[4:],f))
 assert len(src)==324
 full+= [('HHI/Q2-modes.csv',proj/'Q2-modes.csv'),('HHI/Q2-links.csv',proj/'Q2-links.csv'),('HHI/Q2-banks.csv',proj/'Q2-banks.csv'),('HHI/README-Q2.md',root/'USAGE.md')]
 make_zip(release/'source.zip',src);make_zip(release/'NJ3-Q2-HHI.zip',full)
 rr=[]
 with zipfile.ZipFile(before)as z:
  for name,f in src:rr.append(dict(file=name,parent=hashlib.sha256(z.read('HHI/'+name)).hexdigest(),now=sha(f)))
 assert {r['file']for r in rr if r['now']!=r['parent']}==set(t['file']for t in get('changes'))
 write(tables/'files.csv',rr)
 write(tables/'packages.csv',[dict(name=f.name,bytes=f.stat().st_size,sha256=sha(f))for f in [before,release/'NJ3-Q2-HHI.zip',release/'source.zip']])
def build():
 with tempfile.TemporaryDirectory(dir=root/'work')as t:
  base=Path(t);dr=base/'HHI'
  with zipfile.ZipFile(release/'NJ3-Q2-HHI.zip')as z:z.extractall(base)
  with zipfile.ZipFile(release/'source.zip')as z:z.extractall(base/'src')
  for q in get('files'):
   f=q['file'];assert sha(dr/f)==sha(base/'src'/f)==q['now']
  assert sha(dr/'Q2-modes.csv')==sha(tables/'modes.csv')
  with (root/'logs/rebuild').open('w')as logf:subprocess.run(['make','-j'],cwd=dr,env=dict(os.environ,HHI_JOBS='3'),stdout=logf,stderr=subprocess.STDOUT,check=True)
  log('clean build OK')
  apps=[]
  for name in ['EncoderApp','DecoderApp','DecoderAnalyserApp','CabacTraining','parcat','SEIRemovalApp']:
   new=dr/'bin/release'/name;old=proj/'bin/release'/name
   apps.append(dict(app=name,measure=sha(old),unpacked=sha(new),bytes=old.stat().st_size))
  z=root/'native/S-F/LB'
  a=[w.replace(str(proj),str(dr))for w in rd(z/'enc.cmd')[3:]]
  run(a,base,'enc',0)
  assert sha(base/'v.bin')==sha(z/'v.bin')and sha(base/'rec.yuv')==sha(z/'rec.yuv')
  for name,c in [('S-F','LB'),('S-F','RA'),('S-06','LB'),('S-14','LB'),('S-Pair','LB'),('K-Pair','LB'),('V-F','LB')]:
   z=root/'native'/name/c;can=tab[name,]
   for app in (['DecoderApp','DecoderAnalyserApp']if c=='LB'else['DecoderApp']):
    s=name+c+app
    run([dr/'bin/release'/app,'-b',z/'v.bin','-o','verify.yuv','--OutputBitDepth=10','--UpscaledOutput=2','--SEIDecodedPictureHash=1'],base,s,0)
    txt=(base/(s+'.log')).read_text()
    assert f"mode={can['id']} identity={can['sps']}"in txt and txt.count('(OK)')==(5 if c=='LB'else 41)
    assert sha(base/'verify.yuv')==sha(z/'rec.yuv')
  write(tables/'apps.csv',apps);log('clean native OK')
def checks():
 def test(key):
  lib,stem=key.split('/');sc='App'if lib=='EncoderApp'else'Lib'
  flags=proj/'build/vscode-r/source'/sc/lib/'CMakeFiles'/(lib+'.dir')/'flags.make'
  args=sum([shlex.split(t.split(' = ')[1])for t in flags.read_text().splitlines()if t.startswith('CXX_')],[])
  cpp=proj/'source'/sc/lib/(stem+'.cpp')
  z=run(['g++',*args,'-fsyntax-only','-DJVET_BJUT_NJ3_MODE=0',cpp],root/'work/off',stem)
  return dict(file=str(cpp.relative_to(proj)),macro=0,test='syntax',status=z['status'])
 with cf.ThreadPoolExecutor(2)as w:a=list(w.map(test,'EncoderApp/encmain EncoderLib/EncLib EncoderLib/BinEncoder EncoderLib/CABACWriter EncoderLib/VLCWriter DecoderLib/BinDecoder DecoderLib/CABACReader DecoderLib/VLCReader CommonLib/Contexts CommonLib/ContextModelling'.split()))
 for n in ('-1','720'):
  cp=subprocess.run(['g++','-std=c++17','-E','-x','c++','-DJVET_BJUT_NJ3_MODE='+n,'-I'+str(proj/'source/Lib/CommonLib'),'-I'+str(proj/'source/Lib'),'-'],input=b'#include "CommonDef.h"\n',stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
  assert cp.returncode and b'Invalid NJ3 mode'in cp.stderr,cp.stderr[:418]
  a.append(dict(file='source/Lib/CommonLib/CommonDef.h',macro=n,test='rejected',status=cp.returncode))
 write(tables/'macro.csv',a);log('macro check OK')
if __name__=='__main__':
 if 'package'in sys.argv:package()
 if 'build'in sys.argv:build()
 if 'macro'in sys.argv:checks()
