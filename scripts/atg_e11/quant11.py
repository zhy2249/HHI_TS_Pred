from native11 import *
import splice11
lib=P('source/Lib');common=lib/'CommonLib'
def put(f,x):
    f=W/f
    if not f.is_file()or x!=f.read_text():write(f,x)
def raw(f):return subprocess.check_output(['git','show','580c5bc:'+str(f)],text=True,cwd=W)
def prepare():
    assert subprocess.check_output(['git','branch','--show-current'],cwd=W,text=True).strip()=='codex/atg-e11'
    splice11.transform()
    h=common/'TypeDef.h'
    put(h,raw(h).replace('#define CABAC_RETRAINED_INIT 1','''#define CABAC_RETRAINED_INIT 1
// E11-Q1. Reconsider the DQ path against the price of the predicted sign vector.
#ifndef JVET_BJUT_ATG_E11
#define JVET_BJUT_ATG_E11 1
#endif
#ifndef JVET_BJUT_ATG_E11_RD
#define JVET_BJUT_ATG_E11_RD 1
#endif
#if JVET_BJUT_ATG_E11 < 0 || JVET_BJUT_ATG_E11 > 1 || JVET_BJUT_ATG_E11_RD < 0 || JVET_BJUT_ATG_E11_RD > 2
#error "E11 expects activation 0 or 1 and RD policy 0 (original), 1 (on), 2 (shadow)"
#endif'''))
    for rel in ('CommonLib/TrQuant.cpp','DecoderLib/CABACReader.cpp'):
        put(lib/rel,raw(lib/rel))
    q=common/'DepQuant.cpp'
    a=(W/q).read_text().replace('E11Splice.h','E11Frontier.h').replace('JVET_BJUT_ATG_E11_PROBE','JVET_BJUT_ATG_E11').replace('E11Lab::sidetracks','E11::retain').replace('if(scanIdx>0){int s=0;','if(E11::frontier().active&&scanIdx>0){int s=0;')
    orig=raw(q)
    put(q,'#include "CommonDef.h"\n#if JVET_BJUT_ATG_E11\n'+a+'\n#else\n'+orig+'\n#endif\n')
    for ser in ('Inter','Intra'):
        file=lib/'EncoderLib'/(ser+'Search.cpp')
        text=raw(file)
        key='#include "'+ser+'Search.h"'
        text=text.replace(key,key+'\n#if JVET_BJUT_ATG_E11\n#include "E11Decision.h"\n#endif')
        for l in text.splitlines():
            if 'm_pcTrQuant->quantNxN(' not in l or 'codedComp' in l:continue
            comp='compID'if ser=='Inter'else'COMP_Y'
            val='currAbsSum'if ser=='Inter'else'absSum'
            lut='lumaReshaping ? &m_pcReshape->m_fwdLUT : nullptr'if ser=='Inter'else'nullptr'
            text=text.replace(l,f'#if JVET_BJUT_ATG_E11\n  E11::begin(tu,{comp});\n#endif\n{l}\n#if JVET_BJUT_ATG_E11\n  E11::settle(*m_pcTrQuant,tu,{comp},{val},m_CABACEstimator->getCtx(),{lut});\n#endif')
        assert text.count('E11::begin')==1
        put(file,text)
    for ser,p in [('Encoder','encmain'),('Decoder','decmain')]:
        f=P('source/App')/(ser+'App')/(p+'.cpp');text=raw(f)
        opening='int main(int argc, char *argv[])\n{'
        post='  std::printf("E11 decoder revision=%s syntax=Current\\n",E11::revision);'if ser=='Decoder'else'''  std::printf("E11 encoder compiled=%d revision=%s policy=%d syntax=Current\\n",int(JVET_BJUT_ATG_E11),E11::revision,E11::policy());
  if(E11::policy()<0){ std::fprintf(stderr,"Invalid HHI_ATG_E11_POLICY\\n");return 2;}'''
        assert text.count(opening)==1
        put(f,text.replace(opening,'#include "CommonLib/E11Mode.h"\n'+opening+'\n'+post))
    for a,b in [('E11Mode.h','CommonLib'),('E11Frontier.h','CommonLib'),('E11Decision.h','EncoderLib')]:put(lib/b/a,(T/a).read_text())
    sync()
def build(tag):
    if (R/'versions'/tag/'identity.json').exists():return
    with (R/('build-'+tag+'.log')).open('w')as fp:subprocess.run(['make','-j'],cwd=W,stderr=fp,stdout=fp,env=dict(clean(),HHI_JOBS='5'),check=True)
    inventory(tag)
if __name__=='__main__':
    for _ in range(300):
        if (R/'rank/identity.json').exists():break
        time.sleep(2)
    assert (R/'rank/identity.json').exists()
    prepare()
    build('Q1')
