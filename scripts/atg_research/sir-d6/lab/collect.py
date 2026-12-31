from data import *
import shlex
hh=p/'e10-q2/HHI';lib=hh/'source/Lib/DecoderLib';bd=hh/'build/vscode-r/source';exe=work/'SideObserver'
def once(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
def build():
 tab=[];objs=[]
 for n in ['CABACReader','BinDecoder','VLCReader']:
  body=(lib/(n+'.cpp')).read_text()
  if n=='CABACReader':
   lines=[]
   pattern=r'\bm_binDecoder\.(decode(?:Bin|BinEP|BinsEP|RemAbsEP))\('
   for j,line in enumerate(body.splitlines(),1):
    if re.search(pattern,line):
     tab.append(dict(site=j,operation=re.search(pattern,line)[1],hint=line.strip()[:130]))
     line=re.sub(pattern,lambda m:f'origin6::tag(m_binDecoder,{j}).'+m[1]+'(',line)
    lines.append(line)
   body='#include "provider.hpp"\n'+'\n'.join(lines)+'\n'
   for op,extra in [('coding_tree_unit','origin6::fence|=1;origin6::layer=cs.slice->m_uiTLayer;'),('coding_unit','origin6::fence|=2;'),('transform_unit_last','origin6::fence|=4;'),('residual_coding_coef','origin6::fence|=8;'),('residual_coding_subblock','origin6::sub(cctx);')]:
    i=body.index('\n{',body.index('void CABACReader::'+op+'('))+2
    body=body[:i]+'\n  '+extra+body[i:]
   a='    unsigned sigFlag = (!numNonZero && nextSigPos == inferSigPos);'
   body=body.replace(a,a+'\n    origin6::step(cctx,nextSigPos,state,numNonZero,numGt1,remRegBins);',1)
  elif n=='BinDecoder':
   body='#include "provider.hpp"\n'+body
   for a,b in [
    ('  path.start();','  path.start();\n  origin6::fence=32;origin6::address=origin6::layer=origin6::part=origin6::ri=origin6::rice=0;'),
    ('  return bin;\n}\n\nunsigned BinDecoderBase::decodeBinsEP','  origin6::ep(bin,1);return bin;\n}\n\nunsigned BinDecoderBase::decodeBinsEP'),
    ('    return decodeAlignedBinsEP(numBins);','    const auto r=decodeAlignedBinsEP(numBins);origin6::ep(r,numBins);return r;'),
    ('  return bins;\n}\n\nunsigned BinDecoderBase::decodeRemAbsEP','  origin6::ep(bins,numBins);return bins;\n}\n\nunsigned BinDecoderBase::decodeRemAbsEP'),
    ('      codeWord = decodeBinEP();','      origin6::rice=goRicePar;origin6::ri=prefix-1;origin6::part=1;\n      codeWord = decodeBinEP();'),
    ('  return offset + decodeBinsEP(length);','  origin6::part=2;origin6::ri=prefix;\n  unsigned r=offset+decodeBinsEP(length);origin6::part=origin6::ri=origin6::rice=0;return r;'),
    ('  const unsigned row = path.mode ? path.run(ctxId, raw, probModel) : raw;','  CHECK(path.mode!=567,"expected frozen observation");const unsigned row=raw;const unsigned side=path.run(ctxId,raw,probModel);'),
    ('  uint32_t lpsRange=path.mode ? (1+((m_range*std::min(row,511u-row))>>9)) : probModel.getLPS(m_range);','  uint32_t lpsRange=probModel.getLPS(m_range);'),
    ('  probModel.update(bin);','  origin6::regular(ctxId,bin,raw,side,path,probModel);\n  probModel.update(bin);')]:
    body=once(body,a,b)
  else:
   body=once(body,'  if (pcSPS->m_e10Mode)\n  {','  CHECK(pcSPS->m_e10Mode,"Only old Current");pcSPS->m_e10Mode=567;\n  if (pcSPS->m_e10Mode)\n  {')
  f=work/(n+'.cpp');o=work/(n+'.o');put(f,body)
  flags=(bd/'Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text()
  args=sum([shlex.split(l.split(' = ')[1])for l in flags.splitlines()if l.startswith('CXX_')],[])
  subprocess.run(['g++','-I'+str(lab),'-I'+str(lib),*args,'-c',f,'-o',o],check=True)
  objs.append(str(o))
 dr=bd/'App/DecoderApp';args=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=args.index('-o')
 args[i+1]=str(exe);args[i:i]=objs;subprocess.run(args,cwd=dr,check=True)
 with exe.open('rb')as f:os.fsync(f.fileno())
 save('sites',tab);compile0('align')
 print('reader',sha(exe))
if __name__=='__main__':build()
