from ref import *
import shlex
build=P3/'bd'
S=P3.parents[1]/'source/Lib'
def patch(name,s):
    s='#include "tariff.h"\n'+s
    if name=='TrQuant':
        key='  m_quant->quant(tu, compID, pSrc, absSum, cQP, ctx);'
        assert s.count(key)==1
        return s.replace(key,'''  if(compID==COMP_Y && tu.mtsIdx[compID]==MtsType::DCT2_DCT2 && TU::getNstIdx(tu,compID)==0)
    tq3::prices.see(tu,cQP.Qp(false),getLambda());
'''+key)
    a='  R13SearchDiagnostic::CtuScope r13CtuTrace(cs,area,ctuRsAddr,m_CABACEstimator->getCtx());'
    assert s.count(a)==1
    s=s.replace(a,'  tq3::prices.begin(cs,ctuRsAddr,m_pcRdCost);\n'+a)
    key='  xCompressCU(tempCS, bestCS, partitioner);'
    assert s.count(key)==2
    i=s.index(key);j=s.index(key,i+len(key))
    s=s[:j+len(key)]+'\n    tq3::prices.chosen(*bestCS,1);'+s[j+len(key):]
    s=s[:i+len(key)]+'\n  tq3::prices.chosen(*bestCS,0);'+s[i+len(key):]
    a='  // reset context states and uninit context pointer'
    assert s.count(a)==1
    return s.replace(a,'  tq3::prices.done();\n'+a)
def relink(build,S,app,kind,components,fun):
    db=jsonfile(build/'compile_commands.json');objs=[]
    for name,module in components:
        d,=[z for z in db if z['file'].endswith('/'+name+'.cpp') and '/'+module+'Lib.dir/' in z['command']]
        f=S/(module+'Lib')/(name+'.cpp')
        target=R/(app+'_'+name+'.cpp');o=target.with_suffix('.o')
        target.write_text(fun(name,f.read_text()))
        cmd=shlex.split(d['command'])
        cmd=cmd[:cmd.index('-o')]+['-I'+str(f.parent),'-I'+str(S/'EncoderLib'),'-I'+str(R),'-o',str(o),'-c',str(target)]
        subprocess.run(cmd,check=True,cwd=build);objs.append(str(o))
    cwd=build/'source/App'/(kind+'App')
    cmd=shlex.split((cwd/('CMakeFiles/'+kind+'App.dir/link.txt')).read_text())
    cmd[cmd.index('-o')+1]=str(R/app);cmd[cmd.index('-o'):cmd.index('-o')]=objs
    lib=S.parents[1]/'lib/release'
    cmd+=['-Wl,--start-group']+[str(lib/('lib'+x+'.a'))for x in ('EncoderLib','DecoderLib','Utilities','CommonLib')]+['-Wl,--end-group']
    subprocess.run(cmd,cwd=cwd,check=True)
if __name__=='__main__':relink(build,S,'Capture','Encoder',[('EncCu','Encoder'),('TrQuant','Common')],patch)
