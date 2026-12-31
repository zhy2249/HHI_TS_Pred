from common11 import *
def initial():
    assert subprocess.check_output(['git','branch','--show-current'],text=True,cwd=W).strip()=='codex/atg-e11'
    assert sha(R/'objective.md')=='b48c2a5ca7320e9557b8cd5357780ac778a0e5848ff40f054041577f18b24d5b'
    audit()
    make=R4/'versions/L1/HHI/Makefile'
    assert 'HHI_JOBS' in make.read_text()
    write(W/'Makefile',make.read_text())
    def replace(p,k,v):
        a=W/'source/Lib'/p
        src=subprocess.check_output(['git','show','580c5bc:source/Lib/'+p],text=True)
        assert src.count(k)==1
        out=src.replace(k,v)
        if 'cpp'in p:out=out.replace('\n#include "', '\n#include "CommonLib/E11Probe.h"\n#include "',1)
        if out!=a.read_text():write(a,out)
    key='#define CABAC_RETRAINED_INIT 1'
    replace('CommonLib/TypeDef.h',key,key+'\n// E11 diagnostic build. No change to arithmetic or quantization.\n#define JVET_BJUT_ATG_E11_PROBE 1')
    replace('DecoderLib/CABACReader.cpp','  tu.numPredAreaSigns[compID] = cctx.numSignsPredArea();','  tu.numPredAreaSigns[compID] = cctx.numSignsPredArea();\n#if JVET_BJUT_ATG_E11_PROBE\n  E11Lab::observed(tu,compID);\n#endif')
    key='  tu.lastPos[compID] = scanIdx - 1;'
    replace('CommonLib/DepQuant.cpp',key,key+'\n#if JVET_BJUT_ATG_E11_PROBE\n  if(scanIdx>0){int s=0;for(int j=1;j<numStates;j++)if(m_trellis[j].rdCost<m_trellis[s].rdCost)s=j;\n    E11Lab::opportunities(tu,compID,tCoeff,tuPars.m_scanId2BlkPos,m_trellis,s,scanIdx-1);}\n#endif')
    sync()
def build():
    initial()
    target=R/'probe';target.mkdir(exist_ok=True)
    with (R/'probe-build.log').open('w')as out:subprocess.run(['make','-j'],cwd=W,env=dict(clean(),HHI_JOBS='5'),stdout=out,stderr=out,check=True)
    for p in ['EncoderApp','DecoderApp','DecoderAnalyserApp']:
        shutil.copy2(W/'bin/release'/p,target/p)
    write(target/'sha.json',json.dumps({f.name:sha(f) for f in target.glob('*App')}))
    sync()
if __name__=='__main__':build()
