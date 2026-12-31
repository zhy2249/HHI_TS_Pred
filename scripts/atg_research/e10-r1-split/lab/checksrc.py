from combine import *
import tempfile
def probe():
 tested=[]
 def unit(key):
  lib,stem=key.split('/')
  scope='App'if lib in ('EncoderApp','DecoderApp')else 'Lib'
  fp=proj/'build/vscode-r/source'/scope/lib/'CMakeFiles'/(lib+'.dir')/'flags.make'
  args=sum([shlex.split(l.split(' = ')[1])for l in fp.read_text().splitlines() if l.startswith('CXX_')],[])
  cpp=proj/'source'/scope/lib/(stem+'.cpp')
  result=run(['g++',*args,'-fsyntax-only','-DJVET_BJUT_FD2_MODE=0',cpp],root/'work'/'off',stem)
  return dict(source=str(cpp.relative_to(proj)),macro=0,kind='syntax',status=result['status'],digest=sha(cpp))
 src='EncoderApp/encmain EncoderLib/EncLib EncoderLib/CABACWriter EncoderLib/VLCWriter DecoderLib/BinDecoder DecoderLib/CABACReader DecoderLib/VLCReader CommonLib/Contexts CommonLib/ContextModelling'.split()
 with cf.ThreadPoolExecutor(2) as w:tested=list(w.map(unit,src))
 write(tables/'off.csv',tested)
 with tempfile.TemporaryDirectory(dir=root/'work')as td:
  with zipfile.ZipFile(release/'FD2-HHI.zip') as z:z.extractall(td)
  dr=Path(td)/'HHI'
  assert all(sha(dr/f['path'])==f['sha256']for f in get('code'))
  with zipfile.ZipFile(release/'source.zip') as z:
   assert len(z.namelist())==len(get('code')) and all(hashlib.sha256(z.read(f['path'])).hexdigest()==f['sha256']for f in get('code'))
  run(['cmake','--preset','vscode-r','-G','Unix Makefiles','-DNX2_ENABLE_LINK_TIME_OPT=OFF'],dr,'config')
 print(len(tested),'translation units verified at 0; fresh configure passed',flush=True)
if __name__=='__main__':probe()
