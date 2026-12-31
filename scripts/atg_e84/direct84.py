from pathlib import Path
import sys,re,shutil,concurrent.futures
from trees import code
from relink import link
from entropy import gen,specialize
from exact import geometry
src=Path('source/Lib/DecoderLib')
def make(r,name):
    out=r/name
    modes=name[1:]
    if 'B' in modes:
        weights=[(a+b,b) for a,b in (map(int,line.split(',')) for line in (r/'micro/fit/paths.csv').read_text().splitlines())]
        code(out,modes,weights)
    else:gen(out,'P' if 'P' in modes else '')
    if 'O' in modes:geometry(out)
    read=(out/'CABACReader.cpp' if 'O' in modes else src/'CABACReader.cpp').read_text()
    h=(src/'BinDecoder.h').read_text().replace('  unsigned decodeBin(unsigned ctxId);','  unsigned decodeBin(unsigned ctxId);\n  template<unsigned G> unsigned decodeFixed(unsigned ctxId);')
    ah=(src/'CABACReader.h').read_text()
    assert 'BinDecoderBase &m_binDecoder;' in ah
    ah=ah.replace('BinDecoderBase &m_binDecoder;', 'BinDecoder_Std &m_binDecoder;').replace('CABACReader(BinDecoderBase &binDecoder,','CABACReader(BinDecoder_Std &binDecoder,')
    (out/'BinDecoder.h').write_text(h)
    (out/'CABACReader.h').write_text(ah)
    a=out/'Atg83Direct.h';b=out/'BinDecoder.cpp'
    s,head=specialize(b.read_text(),a.read_text(),[12,13,10,6,16])
    a.write_text(head)
    start=s.index('#if JVET_BJUT_ATG_E83\n  // Selected only')
    end=s.index('  if (usePath82)',start)
    f=s[s.index('    const unsigned q =',start):s.index('  };',start)].replace('    return y;', '    return y;')
    native=b.read_text()
    p=native.index('template<class BinProbModel> unsigned TBinDecoder<BinProbModel>::decodeBin(')
    func='''template<class BinProbModel> template<unsigned g>
unsigned TBinDecoder<BinProbModel>::decodeFixed(unsigned ctxId)
{
    if (!usePath82 || path.mode!=5 || Atg82::families[ctxId]!=g) return decodeBin(ctxId);
    BinProbModel &probModel=m_ctx[ctxId];
'''+f+'}\n'
    if 'R' in modes:func=func.replace('probModel.getRenormBitsLPS(lps) & mask','unsigned(__builtin_clz(lps|4)-23) & mask')
    if 'I' in modes:
        func=func.replace('probModel.state_est();','Atg84::estimate(probModel);').replace('probModel.updatePath(y);','Atg84::update(probModel,y);')
        func='#include "prob.h"\n'+func
        shutil.copyfile(Path(__file__).with_name('prob.h'),out/'prob.h')
    sets=set();s=[]
    for lineno,line in enumerate(read.splitlines(),1):
        if 'm_binDecoder.decodeBin(' in line:
            g=None
            if 'decodeBin(sigCtxId)' in line:g=12
            if 'gtX ' in line and 'decodeBin(ctxId)' in line:g=13
            if 'cctx.last' in line or 'Ctx::last' in line:g=10
            if 'A' in modes and 1800<lineno<=2090:g=6
            if 'A' in modes and 4100<lineno<4170:g=16
            if g:
                line=line.replace('m_binDecoder.decodeBin(',f'm_binDecoder.decodeFixed<{g}>(')
                sets.add(g)
        s.append(line)
    if 'L' in modes:
        func=func.replace('unsigned TBinDecoder','inline unsigned TBinDecoder')
        func=func.replace('recordPathAudit(tsAudit,ctxId,y,probModel.estFracBits(y))','tsAudit->bin(ctxId,y,probModel.estFracBits(y))')
        s.insert(next(i for i,k in enumerate(s) if k.startswith('#include "CABACReader.h"'))+1,'#include "Atg83Direct.h"\n'+func)
    else:
        func+=''.join(f'template unsigned TBinDecoder<BinProbModel_Std>::decodeFixed<{g}>(unsigned);\n' for g in sorted(sets))
        native=native[:p]+func+native[p:]
    (out/'CABACReader.cpp').write_text('\n'.join(s)+'\n')
    b.write_text(native)
    link(out,Path('build/vscode-r'),[('BinDecoder.cpp','DecoderLib'),('CABACReader.cpp','DecoderLib')])
if __name__=='__main__':
    r=Path(sys.argv[1])
    with concurrent.futures.ThreadPoolExecutor(4) as ex:list(ex.map(lambda c:make(r,c),sys.argv[2:]))
