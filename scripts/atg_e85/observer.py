"""Create an independent Current-only observer with stable E8 markers and the new causal fields."""
import sys,subprocess,shlex,json
from pathlib import Path
here=Path(__file__).resolve().parent
prior=here.parent/'atg_e81'
sys.path.insert(0,str(prior))
import build_probe
def main(build,dest):
    dest.mkdir(exist_ok=True,parents=True)
    h=(prior/'probe.hpp').read_text().replace('#pragma once','#pragma once\n#include "Atg83Evidence.h"')
    h=h.replace('inline View a{};', 'inline View a{};\ninline Atg83::Evidence e{};\ninline std::vector<Atg83::Evidence> ext;')
    h=h.replace('raw.clear();','ext.clear(); e={}; raw.clear();').replace('meta.push_back(a);','meta.push_back(a); ext.push_back(e);')
    h=h.replace('dump(".view",','dump(".extra",ext.data(),ext.size()*sizeof(Atg83::Evidence)); dump(".view",')
    (dest/'probe.hpp').write_text(h)
    files=build_probe.patch(prior/'observer')
    x=files['CABACReader.cpp'].replace('#include "probe.hpp"','#include "probe.hpp"\n#include "Atg83Observe.h"')
    def addAfter(line,more):
        nonlocal x
        assert x.count(line)==1,line
        x=x.replace(line,line+'\n'+more)
    addAfter('  partitioner.initCtu(area, ChannelType::LUMA, cs);','  e8::e={};')
    addAfter('    nearby(cuRestrictedAbove[a.channel],a.aw0,a.ah0,a.above);',
       '    Atg83::open(e8::e,cuRestrictedLeft[a.channel],cuRestrictedAbove[a.channel],cs,partitioner);')
    addAfter('e8::a.phase=5; e8::a.merge=1+unsigned(cu.mergeFlag);e8::a.affine=1+unsigned(cu.affine);',
             '  Atg83::predict(e8::e,cu);')
    addAfter('a.ptr=nextSigPos+1; a.edge=sigFlag ? 1+(nextSigPos==cctx.scanPosLast()):0;',
             '      Atg83::stencil(e8::e,cctx,coeff,nextSigPos);')
    addAfter('e8::a.ns=numPredSigns; e8::a.nz=numSignsPredArea;',
             '  if (numPredSigns) Atg83::signs(e8::e,tu,compID,tu.numPredAreaSigns[compID]>>16);')
    addAfter('  unsigned zoTbHeight  = getNonzeroTuSize(cctx.height());',
      '  e8::e.hx=e8::e.hy=0;e8::e.axis=1;e8::e.mx=maxLastPosX;e8::e.my=maxLastPosY;e8::e.rev=tu.cu->slice->m_reverseLastSigCoeffFlag;')
    s0='    if (!(e8::a.site='
    for axis in ('X','Y'):
        idx=x.index('.decodeBin(cctx.last'+axis+'CtxId(posLast'+axis+')')
        n=x.rindex('\n',0,idx)
        x=x[:n]+'\n    e8::e.h'+axis.lower()+'=posLast'+axis+';'+x[n:]
    key='  for (; posLastY < maxLastPosY; posLastY++)'
    x=x.replace(key,'  e8::e.axis=2;e8::e.hx=posLastX;\n'+key)
    key='  if (posLastX > 3)'
    x=x.replace(key,'  e8::e.axis=3;e8::e.hy=posLastY;\n'+key,1)
    key='  if (posLastY > 3)'
    x=x.replace(key,'  e8::e.axis=4;\n'+key,1)
    # Label individual bypass events at their original call positions.
    import re
    src=(prior/'observer/CABACReader.cpp').read_text().splitlines()
    for line_no,row in enumerate(src,1):
        for fn in ('decodeBinEP','decodeBinsEP','decodeRemAbsEP'):
            token='m_binDecoder.'+fn+'('
            if token not in row:continue
            if row not in x:raise ValueError(('ep source',line_no,row))
            lab='e8::startEP('+str(line_no)+'),'
            x=x.replace(row,row.replace(token,'('+lab+'m_binDecoder).'+fn+'('),1)
    files["BinDecoder.cpp"]=files["BinDecoder.cpp"].replace('  unsigned prefix = 0;', '  unsigned prefix = 0;\n  e8::rice=goRicePar+1;',1)
    epcode="""
struct EP {uint16_t site,step,rice,word,width,phase,plane,bit;};
inline std::vector<EP> bypass;
inline unsigned siteNum=0,sub=0,rice=0,word=0;
inline void startEP(unsigned i){siteNum=i;sub=rice=word=0;}
"""
    h=h.replace('inline View a{};',epcode+'\ninline View a{};')
    h=h.replace('  raw.push_back({65534,','  bypass.push_back({uint16_t(siteNum),uint16_t(sub++),uint16_t(rice),uint16_t(word),uint16_t(n),a.phase,a.plane,uint16_t(b)});word=2*word+b;\n  raw.push_back({65534,')
    h=h.replace('ext.clear();','bypass.clear();ext.clear();')
    h=h.replace('dump(".view",','dump(".ep",bypass.data(),sizeof(EP)*bypass.size());dump(".view",')
    h=h.replace('inline std::vector<Raw> raw;', 'inline std::vector<Raw> raw;\nstruct States85 {uint16_t slow[2], used[2];uint8_t rate,weight,zero,one;}; static_assert(sizeof(States85)==12); inline std::vector<States85> sm;')
    h=h.replace('raw.clear();','sm.clear();raw.clear();')
    h=h.replace('dump(".view",','dump(".s85",sm.data(),sm.size()*sizeof(States85));dump(".view",')
    p=files['BinDecoder.cpp']
    mark='const unsigned row8=e8::prior'
    assert p.count(mark)==1
    files['BinDecoder.cpp']=p.replace(mark,'''const auto st85=probModel.getState(),u85=probModel.getStateUsed();
  e8::sm.push_back({{st85.first,st85.second},{u85.first,u85.second},probModel.getWinSizes(),probModel.getAdaptRateWeight(),probModel.getAdaptRateOffset(false),probModel.getAdaptRateOffset(true)});
  '''+mark)
    (dest/"probe.hpp").write_text(h)
    files['CABACReader.cpp']=x
    db=json.loads((build/'compile_commands.json').read_text())
    obj=[]
    for name,body in files.items():
        row=next(z for z in db if z['file'].endswith('/'+name) and '/DecoderLib.dir/' in z['command'])
        base=Path(row['file']).parent
        args=shlex.split(row['command'])
        src=dest/name;src.write_text(body)
        o=src.with_suffix('.o')
        assert '-DJVET_BJUT_ATG_E81=3' not in args
        subprocess.run(args[:args.index('-o')]+['-I'+str(base),'-I'+str(here.parents[1]/'source/Lib/CommonLib'),'-c',str(src),'-o',str(o)],check=True)
        obj.append(str(o))
    app=build/'source/App/DecoderApp'
    cmd=shlex.split((app/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    cmd[cmd.index('-o')+1]=str(dest/'observer')
    cmd[1:1]=obj
    subprocess.run(cmd,cwd=app,check=True)
if __name__=='__main__':main(*[Path(x).resolve() for x in sys.argv[1:3]])
