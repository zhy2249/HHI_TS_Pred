from extend import *
proj=plus
import tempfile
def probe():
 tested=[]
 def unit(key):
  lib,stem=key.split('/')
  scope='App'if lib in ('EncoderApp','DecoderApp')else 'Lib'
  fp=proj/'build/vscode-r/source'/scope/lib/'CMakeFiles'/(lib+'.dir')/'flags.make'
  args=sum([shlex.split(l.split(' = ')[1])for l in fp.read_text().splitlines() if l.startswith('CXX_')],[])
  cpp=proj/'source'/scope/lib/(stem+'.cpp')
  result=run(['g++',*args,'-fsyntax-only','-DJVET_BJUT_SF1_MODE=0',cpp],root/'work'/'off',stem)
  return dict(source=str(cpp.relative_to(proj)),macro=0,kind='syntax',status=result['status'],digest=sha(cpp))
 src='EncoderApp/encmain EncoderLib/EncLib EncoderLib/CABACWriter EncoderLib/VLCWriter DecoderLib/BinDecoder DecoderLib/CABACReader DecoderLib/VLCReader CommonLib/Contexts CommonLib/ContextModelling'.split()
 with cf.ThreadPoolExecutor(1) as w:tested=list(w.map(unit,src))
 write(tables/'off.csv',tested)
if __name__=='__main__':probe()
