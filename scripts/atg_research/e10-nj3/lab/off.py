from core import *
if __name__=='__main__':
  dr=proj
  def check(key):
   lib,stem=key.split('/');sc='App'if lib=='EncoderApp'else'Lib'
   flags=dr/'build/vscode-r/source'/sc/lib/'CMakeFiles'/(lib+'.dir')/'flags.make';args=sum([shlex.split(t.split(' = ')[1])for t in flags.read_text().splitlines()if t.startswith('CXX_')],[])
   cpp=dr/'source'/sc/lib/(stem+'.cpp')
   z=run(['g++',*args,'-fsyntax-only','-DJVET_BJUT_NJ3_MODE=0',cpp],root/'work/off',stem)
   return dict(file=str(cpp.relative_to(dr)),macro=0,test='syntax',status=z['status'])
  with cf.ThreadPoolExecutor(2)as w:a=list(w.map(check,'EncoderApp/encmain EncoderLib/EncLib EncoderLib/BinEncoder EncoderLib/CABACWriter EncoderLib/VLCWriter DecoderLib/BinDecoder DecoderLib/CABACReader DecoderLib/VLCReader CommonLib/Contexts CommonLib/ContextModelling'.split()))
  write(tables/'off.csv',a)
