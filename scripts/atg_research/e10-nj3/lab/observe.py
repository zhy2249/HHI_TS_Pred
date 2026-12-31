from layout import *
from functools import lru_cache
comp=root/'work/observe';obs=root/'bin/Observer'
def build():
 comp.mkdir(exist_ok=True,parents=True);src=L/'work/compile';m0=origin/'build/vscode-r/source'
 s='uint8_t nj3key[160];\n'+inl
 stub='  const bool shortPath = (a.qp != 0 && a.qp <= 94);'
 op=lambda i,r:f"nj3key[{i}]=uint8_t({r['formula']});"
 h=stub+'\n  [[maybe_unused]] const int task=int(fd2::partid(c,unsigned(std::clamp(int(a.kind)-1,0,3))))-(g==13?13:10);\n  switch(g){\n'
 for f in [5,4,2,3,6]:
  h+=''.join('  case '+str(j)+':\n'for j in groups[f])+'  {\n'+block(f,list(range(width[f])),op)+'    break;\n  }\n'
 h+='  default:break;\n  }\n'
 s=replace(s,stub,h);put(comp/'E10Models.inl',s);objects=[]
 for name,lib0 in [('Contexts','CommonLib'),('BinDecoder','DecoderLib'),('VLCReader','DecoderLib')]:
  cfg=m0/'Lib'/lib0/'CMakeFiles'/(lib0+'.dir')/'flags.make'
  args=sum([shlex.split(l.split(' = ')[1])for l in cfg.read_text().splitlines()if l.startswith('CXX_')],[])
  txt=(src/(name+'.cpp')).read_text()
  if name=='BinDecoder':
   pos0=txt.index('template <class BinProbModel> unsigned TBinDecoder') if 'template <class BinProbModel> unsigned TBinDecoder' in txt else txt.index('template<class BinProbModel> unsigned TBinDecoder')
   txt=txt[:pos0]+(lab/'trace.inc').read_text().replace('"rd"','"r"')+'\n'+txt[pos0:]
   i=txt.index('  extern uint8_t keysN1');j=txt.index('  uint32_t lpsRange',i)
   txt=txt[:i]+'''  extern uint8_t nj3key[160];
  unsigned id=e10::fd2::partid(ctxId,unsigned(std::clamp(int(path.a.kind)-1,0,3)));
  const int group=id<4||id>=20?0:id<7?2:id<10?3:id<13?4:id<17?5:6;
  const int start[7]={0,0,4,7,10,13,17};
  const unsigned val3=group?path.additive(e10::families[ctxId],ctxId,raw,probModel):raw;
  const unsigned flag=(path.a.inter?1:0)|((path.a.qp && path.a.qp<=94)?2:0);
  path.slot=-1;
'''+txt[j:]
   j=txt.index('  path.advance(ctxId,raw,val2,bin);');i=txt.rindex('  if(',0,txt.index('    struct Item{uint16_t code'))
   txt=txt[:i]+'''  if(group){
    static CaptureNJ3 out;
    out.put(group,id-start[group],ctxId,raw,bin,val3,flag,nj3key);
  }
  path.advance(ctxId,raw,raw,bin);'''+txt[j+len('  path.advance(ctxId,raw,val2,bin);'):]
  f=comp/(name+'.cpp');put(f,txt);o=f.with_suffix('.o')
  subprocess.run(['g++','-I'+str(comp),'-I'+str(lib/lib0),*args,'-c',f,'-o',o],check=True);objects.append(str(o))
 dr=m0/'App/DecoderApp';args=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=args.index('-o')
 args[i+1]=str(obs);args[i:i]=objects;subprocess.run(args,cwd=dr,check=True)
if __name__=='__main__':build()
