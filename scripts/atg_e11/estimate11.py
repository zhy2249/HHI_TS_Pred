from quant11 import *
import numpy as np
def fit():
    hist=R/'gram'
    samples=[x for x in rows(hist/'units.csv')if x['scope']in FITTING];assert len(samples)==21
    data=np.stack([np.fromfile(hist/(s['case']+'.f64'),'<f8').reshape(3,2,4,422) for s in samples])
    denom=np.array([float(x['sse'])for x in samples])
    p=data[...,2:]/denom[:,None,None,None,None]
    a=p.mean(axis=0)
    v=a[...,20:].reshape(6,4,20,20);v+=np.swapaxes(np.tril(v,k=-1),-1,-2)
    u=a[...,:20].reshape(6,4,20)
    sel=list(range(5,19));m=np.zeros((6,4,len(sel)),int)
    for group,k in np.ndindex((6,4)):
        M=v[group,k][np.ix_(sel,sel)]
        score=np.linalg.solve(M+.0005*np.eye(len(sel)),u[group,k,sel])
        m[group,k]=np.clip(np.rint(score*256),-127,127).astype('i')
    return m
def fitheader(m):
    line=lambda v:'{'+','.join(map(str,v))+'}'
    return '#pragma once\n#include <cstdint>\nnamespace e11 {\nconstexpr int8_t beta[6][4][14]={\n'+''.join('  {'+',\n   '.join(map(line,group))+'},\n'for group in m)+'};\n}\n'
def syntax(tag,n):
    assert subprocess.check_output(['git','branch','--show-current'],cwd=W,text=True).strip()=='codex/atg-e11'
    prior=R4/'versions/L3/HHI'
    h=common/'TypeDef.h'
    put(h,raw(h).replace('#define CABAC_RETRAINED_INIT 1','''#define CABAC_RETRAINED_INIT 1
// E11. 1 enables the compiled reconstruction profile. 0 restores Current.
#ifndef JVET_BJUT_ATG_E11
#define JVET_BJUT_ATG_E11 1
#endif
#if (JVET_BJUT_ATG_E11 != 0 && JVET_BJUT_ATG_E11 != 1) || (JVET_BJUT_ATG_E11 && !CABAC_RETRAINED_INIT)
#error "E11 requires the retrained baseline and an activation of 0 or 1"
#endif'''))
    def rename(txt):
        return txt.replace('E104/Mode.h','E11Mode.h').replace('E104','E11').replace('e104','e11').replace('E10.4','E11').replace('E11 fixed-decision profile','E11 profile')
    for rel in ('CommonLib/SequenceParameterSet.h','EncoderLib/EncLib.cpp','EncoderLib/VLCWriter.cpp','DecoderLib/VLCReader.cpp'):
        put(lib/rel,rename((prior/lib/rel).read_text()))
    mode=rename((prior/common/'E104/Mode.h').read_text())
    mode=mode.replace('#include "Model.h"','').replace('namespace e11 {',f'namespace e11 {{\ninline constexpr char revision[]="{tag}";\ninline constexpr unsigned modelId={hex(n)};')
    mode=mode.replace('"HHI_ATG_E103"}','"HHI_ATG_E103","HHI_ATG_E104"}').replace('getenv("HHI_ATG_E11")','getenv("HHI_ATG_E11_POLICY")')
    mode=mode.split('inline int priceMode()')[0]+'}\n'
    put(common/'E11Mode.h',mode)
    f=P('source/App/EncoderApp/encmain.cpp')
    k='  TsFixedPrediction::announce();'
    put(f,raw(f).replace('int main(int argc, char *argv[])','#include "CommonLib/E11Mode.h"\nint main(int argc, char *argv[])').replace(k,k+'''
  const int e11profile=e11::encoderMode();
  std::printf("E11 encoder compiled=%d revision=%s policy=%d model=0x%04x\\n",int(JVET_BJUT_ATG_E11),e11::revision,e11profile,e11::code(e11profile));
  if(e11profile<0){std::fprintf(stderr,"Invalid HHI_ATG_E11_POLICY or conflicting profile\\n");return 2;}'''))
    for f in [lib/'CommonLib/DepQuant.cpp',lib/'DecoderLib/CABACReader.cpp',P('source/App/DecoderApp/decmain.cpp'),lib/'EncoderLib/InterSearch.cpp',lib/'EncoderLib/IntraSearch.cpp']:
        put(f,raw(f))
    for q in ['CommonLib/E11Probe.h','CommonLib/E11Splice.h','CommonLib/E11Frontier.h','EncoderLib/E11Decision.h']:
        item=W/lib/q
        if item.exists():
            dest=R/'lab-only'/q;dest.parent.mkdir(parents=True,exist_ok=True)
            assert not dest.exists()or sha(dest)==sha(item);item.rename(dest)
def make(tag,n,policy):
    syntax(tag,n)
    put(common/'E11Field.h',(T/'E11Field.h').read_text())
    put(common/'E11Params.h',fitheader(fit()))
    p=common/'TrQuant.cpp';src=raw(p);i=src.index('  DTRACE_COEFF_BUF(',src.index('void TrQuant::invTransformNxN'))
    src=src[:i]+f'''#if JVET_BJUT_ATG_E11
  if (tu.cs->sps->m_e11Mode != 0 && isLuma(compID))
  {{
    e11::refine(tu,compID,tempCoeff,cQP,{policy});
  }}
#endif
'''+src[i:]
    put(p,src.replace('#include "TrQuant.h"','#include "TrQuant.h"\n#if JVET_BJUT_ATG_E11\n#include "E11Field.h"\n#endif'))
    assert (W/p).read_text().count('#include "E11Field.h"')==1
    write(R/tag/'fit.json',json.dumps(dict(algorithm=tag,policy=policy,marker=n,prior=sha(R/'gram/units.csv'),weights=sha(W/common/'E11Params.h'),features=sha(T/'project11.cpp')),indent=1))
    sync();build(tag)
if __name__=='__main__':make('R1',0x8101,7)

