from sample import *
def directmotion(x):
 a=x.index('  const int64_t span = dst ?')
 b=x.index('\n}',a)
 s=x[:a]+'''  // Stable list order for the vector itself. Project its signed temporal
  // displacement onto the selected reference pair below.
  for (const auto list : { RPL0, RPL1 })
  {
    const int i = mi.refIdx[list];
    if (!(mi.interDir & (1 << list)) || i < 0 || i >= owner->m_numRefIdx[list] ||
        owner->m_isUsedAsLongTerm[list][i]) continue;
    const int64_t base = int64_t(src.m_poc) - owner->getRefPOC(list, i);
    if (base && std::abs(base) <= 2048)
    {
      chosen = list;
      return int(base);
    }
  }
  return 0;'''+x[b:]
 return s.replace('const Picture &src, const Picture *dst, const MotionInfo &mi','const Picture &src, const MotionInfo &mi').replace('motionBaseline(*p, other, info, idx)','motionBaseline(*p, info, idx)')
if __name__=='__main__':
 from observer import compile_src,link
 from dev import *
 for m in (1,3):
    repo=R/('old'+str(m));wd=R/'probe'/repo.name
    p=wd/'Direct.cpp'
    put(p,directmotion((wd/'ContextModelling.cpp').read_text()))
    compile_src(repo,p,'CommonLib',wd/'Direct.o')
    link(repo,'DecoderApp',[wd/'BinDecoder.o',wd/'VLCReader.o',wd/'Direct.o',wd/f'pilot{m}geo/Contexts.o'],wd/'DirGeo')
    for k,z in cases.items():
        if z['role']=='dev':trans(repo.name,'DirGeo',k,z)
