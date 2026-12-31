from pack import packed,here
from link import build
from pathlib import Path
import sys,re
def emit(opt,out):
    packed(opt,out)
    z=(out/'Atg82.h').read_text()
    src=(out/'BinDecoder.cpp').read_text()
    if 'N' in opt:src=src.replace('unsigned q = probModel.state_est();','unsigned q = probModel.pathEstimate();')
    rdr=(here/'E81reader.cpp').read_text()
    if 'T' in opt:
        start=z.index('inline unsigned row(')
        mid=z.index('  if(c == 1223',start)
        init=z[z.index('{',start)+1:mid]
        z=z[:start]+'''inline void prepare(State &p,unsigned g)
{'''+init+'''}
'''+z[start:z.index('{',start)+1]+'''\n  prepare(p,g);
'''+z[mid:]
        a=src.index('    const unsigned q = probModel.')
        b=src.index('    return y;',a)+len('    return y;')
        kernel=src[a:b].replace('    const unsigned g = Atg82::families[ctxId];','''    constexpr unsigned g = Group;
    Atg82::prepare(path,g);''').replace('    const unsigned used = Atg82::row(path,ctxId,q,g);','''    const unsigned used = Group==12 ? Atg82::family12(path,ctxId,q,g) : Atg82::family13(path,ctxId,q,g);''')
        fast='''
#if JVET_BJUT_ATG_E81 && !ENABLE_CABAC_DUMP && !ENABLE_TRACING && !RExt__DECODER_DEBUG_BIT_STATISTICS
template<unsigned Group> unsigned BinDecoderBase::decodePath(unsigned ctxId)
{
    if (path.mode!=3 || Atg82::families[ctxId]!=Group || tsAudit) return decodeBin(ctxId);
    auto &probModel = static_cast<CtxStore<BinProbModel_Std> &>(*this)[ctxId];
'''+kernel+'''
}
template unsigned BinDecoderBase::decodePath<12>(unsigned);
template unsigned BinDecoderBase::decodePath<13>(unsigned);
#endif
'''
        src=src.replace('template class TBinDecoder<BinProbModel_Std>;',fast+'\ntemplate class TBinDecoder<BinProbModel_Std>;')
        for g,pat in [(12,'      sigFlag                 = m_binDecoder.decodeBin(sigCtxId);'),(13,'        gtX            = m_binDecoder.decodeBin(ctxId);')]:
            assert rdr.count(pat)==(2 if g==12 else 1)
            rdr=rdr.replace(pat,'#if JVET_BJUT_ATG_E81 && !ENABLE_CABAC_DUMP && !ENABLE_TRACING && !RExt__DECODER_DEBUG_BIT_STATISTICS\n'+pat.replace('decodeBin(',f'decodePath<{g}>(')+'\n#else\n'+pat+'\n#endif',1)
    if 'V' in opt:
        rdr=re.sub(r'      a.kind = 0;\n','',rdr)
        rdr=re.sub(r'      a.edge = .*?;\n','',rdr)
        rdr=rdr.replace('#if JVET_BJUT_ATG_E81\n        if (m_binDecoder.path.mode >= 2) m_binDecoder.path.a.kind = k;\n#endif\n','')
    (out/'Atg82.h').write_text(z)
    (out/'BinDecoder.cpp').write_text(src)
    (out/'CABACReader.cpp').write_text(rdr)
if __name__=='__main__':
    r=Path(sys.argv[1]).resolve()
    for opt in sys.argv[2:]:
        dst=r/opt
        emit(opt,dst);build(r/'ref',dst,('BinDecoder','CABACReader'))
        print(opt,flush=True)
