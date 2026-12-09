"""Build a private Current-commit-only encoder. The public source and binaries stay isolated."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from window_batch import ROOT,RAW,digest

SOURCE='d751281ccd0be522139075b43005f03fc07d824d'
PROBE=RAW/'owner_j'
OWNERS={
    0:('IntraSearch','COMP_Y','false','trType','singleCost'),
    1:('IntraSearch','compID','false','trType','bestCostComp'),
    2:('IntraSearch','COMP_Cb','true','trType','bestCostCbCr'),
    3:('IntraSearch','COMP_Cb','true','trType','bestCostCbCr'),
    4:('InterSearch','compID','false','tr','minCost[compID]'),
    5:('InterSearch','codedComp','true','trType','minCostCbCr'),
}


def replace_once(text,old,new):
    if text.count(old)!=1:raise ValueError(f'nonunique observation hook: {old}')
    return text.replace(old,new)


def patch_owner(text,owner,comp,joint,transform,prior):
    call=f'TsFixedPrediction::r8OwnerSearch(tu,{comp},{joint},{transform},*m_CABACEstimator,{owner},evaluate);'
    if text.count(call)!=1:raise ValueError(f'missing owner {owner}')
    end=text.index(call)
    start=text.rindex('const auto evaluate = [&]() -> double {',0,end)
    body=text[start:end]
    if 'm_pcRdCost->calcRdCost(' not in body:raise ValueError('no native price')
    # Capture the actual operands, including the all-zero competitor at owner 4.
    body=body.replace('m_pcRdCost->calcRdCost(', 'R17Shadow::measured(*m_pcRdCost,')
    before='const auto originalFrac = singleTmpFracBits;\n      ' if owner==0 else ''
    restore='singleTmpFracBits=originalFrac; ' if owner==0 else ''
    injected=f'''{before}const double originalLambda = m_pcTrQuant->getLambda();
      const auto repeatTrial = [&]() {{
        m_pcTrQuant->setLambda(originalLambda);
        {restore}return evaluate();
      }};
      R17Shadow::observe(tu,{comp},{joint},{transform},*m_CABACEstimator,{owner},{prior},repeatTrial);'''
    return text[:start]+body+injected+text[end+len(call):]


def prepare(folder):
    folder.mkdir(parents=True,exist_ok=False)
    src=folder/'src'
    src.mkdir()
    with TemporaryDirectory(dir=folder) as temp:
        archive=Path(temp)/'source.tar'
        subprocess.run(['git','archive','-o',archive,SOURCE,'CMakeLists.txt','cmake','source','thirdparty','scripts','models'],
                       cwd=ROOT,check=True)
        subprocess.run(['tar','xf',archive,'-C',src],check=True)
    common=src/'source/Lib/CommonLib'
    header=common/'TsFixedPrediction.h'
    target='inline int mode()\n{'
    header.write_text(replace_once(header.read_text(),target,'''// Scoped only around one private transform evaluation.
inline thread_local int comparisonMode=0;
inline thread_local unsigned comparisonLookups=0, comparisonSwaps=0, comparisonFlags=0;
inline int mode()
{
  if (comparisonMode) { return comparisonMode; }'''))
    unit=common/'QuantRDOQ.cpp'
    text=unit.read_text()
    place='        r17Decision = r17Prefix.at(cctx, dstCoeff, scanPos);'
    text=replace_once(text,place,place+'\n        ++TsFixedPrediction::comparisonLookups;')
    place='        std::swap(fracBitsGr1.intBits[0], fracBitsGr1.intBits[1]);'
    text=replace_once(text,place,place+'\n        ++TsFixedPrediction::comparisonSwaps;')
    unit.write_text(text)
    encoder=src/'source/Lib/EncoderLib'
    writer=encoder/'CABACWriter.cpp'
    place='        r17Prefix.accept(d, gt1, modAbsCoeff & 1);'
    writer.write_text(replace_once(writer.read_text(),place,place+'\n        ++TsFixedPrediction::comparisonFlags;'))
    main=src/'source/App/EncoderApp/encmain.cpp'
    anchor='  TsFixedPrediction::announce();'
    main.write_text(replace_once(main.read_text(),anchor,anchor+'''
  CHECK(TsFixedPrediction::mode()!=1,"The owner observer must commit only Current");
  std::printf("TS R17 owner-J=v1; commit=current; collect=1,4,7; owners=0..5\\n");'''))
    for name in ('InterSearch','IntraSearch'):
        path=encoder/(name+'.cpp')
        text=path.read_text()
        include='#include "TsR8Search.h"'
        text=replace_once(text,include,include+'\n#include "R17OwnerProbe.h"')
        for owner,(unit,comp,joint,transform,prior) in OWNERS.items():
            if name==unit:text=patch_owner(text,owner,comp,joint,transform,prior)
        path.write_text(text)
    subprocess.run(['cmake','-S',src,'-B',folder/'build','-DCMAKE_BUILD_TYPE=Release',
                    '-DNX2_ENABLE_LINK_TIME_OPT=OFF','-DNX2_TOPLEVEL_OUTPUT_DIRS=OFF','-DNX2_BUILD_TS_TESTS=OFF'],
                   cwd=ROOT,check=True)


def build(folder,jobs,core_only,owner_hook=None):
    target='CommonLib' if core_only else 'EncoderApp'
    src=folder/'src/source'
    if not core_only:
        # Ctx copies the probabilities, but not the estimator's accumulated
        # fractional bits. Preserve these even on an invalid TS trial.
        path=src/'Lib/EncoderLib/BinEncoder.h'
        text=path.read_text()
        site='  void resetBits() { m_estFracBits = 0; }'
        if 'pairedState()' not in text:
            path.write_text(replace_once(text,site,site+'''
  std::pair<uint64_t,bool> pairedState() const { return {m_estFracBits,m_useUpdate}; }
  void restorePairedState(std::pair<uint64_t,bool> s) { m_estFracBits=s.first; m_useUpdate=s.second; }'''))
        path=src/'Lib/EncoderLib/CABACWriter.h'
        text=path.read_text()
        site='  void                  resetBits() { m_binEncoder.resetBits(); }'
        if 'pairedEstimator()' not in text:
            path.write_text(replace_once(text,site,site+'''
  BitEstimatorBase &pairedEstimator()
  {
    CHECK(isEncoding() || m_binEncoder.getBinBuffer(),"R17 requires the non-buffering estimator");
    return static_cast<BitEstimatorBase&>(m_binEncoder);
  }'''))
        original=Path(__file__).with_name('j_probe.h')
        shutil.copyfile(owner_hook or original,src/'Lib/EncoderLib/R17OwnerProbe.h')
    subprocess.run(['cmake','--build',folder/'build','--target',target,'-j',str(jobs)],cwd=ROOT,check=True)
    if core_only:return
    changed=['Lib/CommonLib/TsFixedPrediction.h','Lib/CommonLib/QuantRDOQ.cpp','Lib/EncoderLib/R17OwnerProbe.h',
             'Lib/EncoderLib/CABACWriter.cpp','Lib/EncoderLib/InterSearch.cpp','Lib/EncoderLib/IntraSearch.cpp',
             'Lib/EncoderLib/BinEncoder.h','Lib/EncoderLib/CABACWriter.h','App/EncoderApp/encmain.cpp']
    binary=folder/'build/bin/EncoderApp'
    info=dict(source=SOURCE,files={k:digest(src/k) for k in changed},encoder_sha256=digest(binary),
              build_recipe=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    # Freeze each build under its binary digest. Recompilation cannot invalidate a point.
    tag=folder/info['encoder_sha256']
    tag.mkdir(exist_ok=True)
    if not (tag/'EncoderApp').exists():shutil.copy2(binary,tag/'EncoderApp')
    if digest(tag/'EncoderApp')!=info['encoder_sha256']:raise ValueError('damaged binary archive')
    if not (tag/'build.json').exists():(tag/'build.json').write_text(json.dumps(info,indent=2)+'\n')
    print('FROZEN',tag,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--probe',type=Path,default=PROBE)
    p.add_argument('--prepare',action='store_true')
    p.add_argument('--core-only',action='store_true')
    p.add_argument('--jobs',type=int,default=2)
    args=p.parse_args()
    if not 1<=args.jobs<=2:p.error('one or two low-priority build slots')
    folder=args.probe.resolve()
    if args.prepare:prepare(folder)
    build(folder,args.jobs,args.core_only)
