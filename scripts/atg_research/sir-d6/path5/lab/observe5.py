from five import *
import shlex,concurrent.futures as cf
src=p/'e10-q2/HHI';cm=src/'build/vscode-r/source';lib=src/'source/Lib';reader=wk/'Listen5'
archives={v['sha256']:v for v in json.loads((p/'e10-r0123/metadata/bvi.json').read_text()).values()}
def inject(q,a,b):
 assert q.count(a)==1,(len(q),a)
 return q.replace(a,b)
def build():
 obs=[]
 for sub,n in [('DecoderLib','CABACReader'),('CommonLib','TrQuant')]:
  code=(root/'path4/work/PhaseReader.cpp').read_text()if n=='CABACReader'else (lib/sub/(n+'.cpp')).read_text()
  if sub=='DecoderLib':
   code=inject(code,' Phase4::flagInter=!CU',' listen5::begin(tu,compID,Phase4::pos);\n Phase4::flagInter=!CU')
   code=inject(code,'  auto block=tu.getCoeffs(compID);','  listen5::bindsign(tu,compID);\n  auto block=tu.getCoeffs(compID);')
   code=inject(code,' uint32_t line[4]={pos',' listen5::keep(pos);\n uint32_t line[4]={pos')
   code=code.replace('    unsigned sigFlag = (!numNonZero && nextSigPos == inferSigPos);','    listen5::step(cctx.posX(nextSigPos),cctx.posY(nextSigPos));\n    unsigned sigFlag = (!numNonZero && nextSigPos == inferSigPos);',1)
  else:
   pos=code.index('  CoeffBuf tempCoeff = CoeffBuf(m_tempCoeff, area);',code.index('void TrQuant::invTransformNxN'))
   code=code[:pos]+'''  listen5::spectrum(tu,compID,cQP.Qp(false),int(tu.mtsIdx[compID])+32*int(TU::getNstIdx(tu,compID)));
'''+code[pos:]
  f=wk/(n+'5.cpp');put(f,'#include "listen.hpp"\n'+code);o=f.with_suffix('.o')
  flags=(cm/f'Lib/{sub}/CMakeFiles/{sub}.dir/flags.make').read_text()
  opts=sum([shlex.split(l.split(' = ')[1])for l in flags.splitlines()if l.startswith('CXX_')],[])
  subprocess.run(['g++','-I'+str(srcdir),'-I'+str(lib/sub),*opts,'-c',f,'-o',o],check=True);obs.append(o)
 dr=cm/'App/DecoderApp';args=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=args.index('-o');args[i+1]=reader;args[i:i]=obs
 subprocess.run(args,cwd=dr,check=True)
 print('reader',sha(reader),flush=True)
def one(id):
 m=co[str(id)];a=archives[m['source']];path=Path(a['file'])
 assert m['part']in ('train','select') and path.suffix=='.bin' and 'BVI-DVC'in path.parts and 'Bitstreams'in path.parts
 assert m['seq']==a['seq']and m['cfg']==a['config']and a['role']=='bvi' and m['source']==sha(path)
 d=wk/'capture'/str(id).zfill(3);d.mkdir(parents=True,exist_ok=True)
 ready=d/'verified.json';old=root/'path4/work/signs'/str(id).zfill(3)/'phase.bin'
 files=['site5.raw','map5.raw','predict5.raw']
 if ready.exists():
  q=json.loads(ready.read_text());assert q['app']==sha(reader)and q['src']==m['source']and all(q[k]==sha(d/k)for k in files)
  return q
 t=d/'read.log'
 with t.open('w')as h:subprocess.run([reader,'-b',path,'--SEIDecodedPictureHash=1'],cwd=d,stdout=h,stderr=h,check=True)
 assert sha(path)==m['source'] and sha(old)==sha(d/'phase.bin')
 hashes=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',t.read_text());assert hashes==a['md5']and len(hashes)==int(m['frames'])
 info=dict(i=m['i'],src=m['source'],app=sha(reader),frames=len(hashes),signs=sha(old),log=sha(t),**{k:sha(d/k)for k in files})
 put(ready,json.dumps(info));return info
if __name__=='__main__':
 if sys.argv[1]=='build':build()
 else:print(one(sys.argv[1]))

