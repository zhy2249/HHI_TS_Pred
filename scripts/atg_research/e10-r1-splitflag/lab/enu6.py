from native0 import *
from extend import plus,addon
def link():
 dest=addon/'eu6';b=addon/'obj';b.mkdir(exist_ok=True)
 if not dest.exists():
  def obj(scope,stem,bfile):
   cfg=plus/f'build/vscode-r/source/{scope}/CMakeFiles/{scope.split("/")[-1]}.dir/flags.make'
   opts=sum([shlex.split(l.split(' = ')[1]) for l in cfg.read_text().splitlines()if l.startswith('CXX_')],[])
   subprocess.run(['g++',*opts,'-DJVET_BJUT_SF1_MODE=207','-c',plus/'source'/scope/(stem+'.cpp'),'-o',bfile],check=True)
  a=b/'encmain.o';o=b/'EncLib.o'
  obj('App/EncoderApp','encmain',a);obj('Lib/EncoderLib','EncLib',o)
  d0=plus/'build/vscode-r/source/App/EncoderApp'
  v=shlex.split((d0/'CMakeFiles/EncoderApp.dir/link.txt').read_text())
  v[v.index('CMakeFiles/EncoderApp.dir/encmain.cpp.o')]=str(a)
  j=v.index('-o');v[j+1]=str(dest);v.insert(j,str(o))
  subprocess.run(v,cwd=d0,check=True)
 return dest
def check():
 dest=link()
 folder=addon/'U6/LB';prev=root/'native/LB'
 args=rd(prev/'enc.cmd')[3:];args[0]=str(dest);args=[s.replace(str(proj),str(plus))for s in args]
 stat=run(args,folder,'enc',10);v=next(q for q in get('all_modes')if q['short']=='U6')
 tag='mode=207 identity='+v['sps']
 assert tag in (folder/'enc.log').read_text()and sha(folder/'rec.yuv')==sha(prev/'rec.yuv')
 app=plus/'bin/release/DecoderApp'
 run([app,'-b',folder/'v.bin','--OutputBitDepth=10','--UpscaledOutput=2','--SEIDecodedPictureHash=1','-o','proof.yuv'],folder,'dec',10)
 log0=(folder/'dec.log').read_text();assert tag in log0 and log0.count('(OK)')==5 and sha(folder/'proof.yuv')==sha(folder/'rec.yuv')
 write(tables/'native_u6.csv',[dict(short='U6',mode=207,identity=v['sps'],cfg='LB',frames=5,qp=37,encoder=sha(dest),decoder=sha(app),stream=sha(folder/'v.bin'),recon=sha(folder/'rec.yuv'),bits=count((folder/'v.bin').read_bytes()),cpu=stat['cpu'])])

