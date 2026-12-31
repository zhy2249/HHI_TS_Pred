from runner import *
import shlex
speed=root/'speed';speed.mkdir(exist_ok=True)
def opt(s):
 # Make the non-MTS state loop entirely independent of edge recording. Keep
 # the actual transitions, costs and traversal order unchanged.
 for a in ['void checkRdCosts(', 'void checkRdCostsOdd1(', 'inline void checkRdCostStart(', 'inline void checkRdCostSkipSbb(']:
    assert s.count(a)==1
    s=s.replace(a,'template<bool observe=false> '+a)
 s=s.replace('template<int qm>\n  void xDecideAndUpdate','template<int qm, bool observe=false>\n  void xDecideAndUpdate').replace('template<int qm> void xDecide(','template<int qm, bool observe=false> void xDecide(')
 s=s.replace('template<int qm> void DepQuant::xDecide','template<int qm, bool observe> void DepQuant::xDecide').replace('template<int qm>\nvoid DepQuant::xDecideAndUpdate','template<int qm, bool observe>\nvoid DepQuant::xDecideAndUpdate')
 s=s.replace('if (auto* col = m_commonCtx.tq18Column)\n    {','if constexpr (observe)\n    {\n      auto* col = m_commonCtx.tq18Column;')
 s=s.replace('if (auto* col = m_commonCtx.tq18Column) col->add(', 'if constexpr (observe) m_commonCtx.tq18Column->add(')
 s=s.replace('if (qm == 1 && retain)','if constexpr (observe)').replace('xDecide<qm>(scanInfo.spt','xDecide<qm,observe>(scanInfo.spt')
 for k in ['checkRdCosts','checkRdCostsOdd1','checkRdCostStart','checkRdCostSkipSbb']:
    s=s.replace('.'+k+'(','.'+k+'<observe>(')
 s=s.replace('    fdecide = &DepQuant::xDecideAndUpdate<1>;', '''#if JVET_BJUT_TQ18
    fdecide = retain ? &DepQuant::xDecideAndUpdate<1,true> : &DepQuant::xDecideAndUpdate<1,false>;
#else
    fdecide = &DepQuant::xDecideAndUpdate<1>;
#endif''')
 return s
def perf(s):
 s=s.replace('#include "TQ18Search.h"','''#include "TQ18Search.h"
struct TqDiag {
    int64_t nq=0,mt=0,col=0,length=0,test=0,active=0,match=0,solved=0,backup=0,skip=0;
    ~TqDiag(){std::fprintf(stderr,"REPAIR %lld %lld %lld %lld %lld %lld %lld %lld %lld %lld\\n",
       (long long)nq,(long long)mt,(long long)col,(long long)length,(long long)test,(long long)active,
       (long long)match,(long long)solved,(long long)backup,(long long)skip);}
};
static thread_local TqDiag diag;''')
 s=s.replace('  m_commonCtx.tq18Column = nullptr;', '''  diag.nq++;diag.length+=firstTestPos+1;
  if(compID==COMP_Y && isMTS(tu.mtsIdx[COMP_Y]))diag.mt++;
  m_commonCtx.tq18Column = nullptr;''')
 s=s.replace('  if (retain && !tqBank)', '  if(retain){diag.col+=firstTestPos+1;diag.test++;}\n  if (retain && !tqBank)')
 s=s.replace('    if (orig.active(intra))\n    {','    if (orig.active(intra))\n    {\n      diag.active++;')
 s=s.replace('        tq18::Word w;','        diag.match++;\n        tq18::Word w;')
 s=s.replace('      if (tqBank->pool.count) tqBank->pool.words','      diag.solved+=tqBank->pool.count>0;diag.backup+=tqBank->pool.count>1;diag.skip+=tqBank->pool.count==0;\n      if (tqBank->pool.count) tqBank->pool.words')
 return s
def build(m,tag,control):
 src=root/'compile'/m
 app=speed/(m+tag);app.mkdir(exist_ok=True)
 cc=src/'source/Lib/CommonLib'
 c=app/'DepQuant.cpp';obj=app/'dep.o'
 s=(cc/'DepQuant.cpp').read_text()
 if 'opt'in control:s=opt(s)
 if 'trace'in control:s=perf(s)
 c.write_text(s)
 flags=(src/'build/source/Lib/CommonLib/CMakeFiles/CommonLib.dir/flags.make').read_text()
 f=sum([shlex.split(re.search('^'+k+r' = (.*)',flags,re.M)[1]) for k in ['CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS']],[])
 subprocess.run(['/usr/bin/c++','-I'+str(cc),*f,'-o',str(obj),'-c',str(c)],cwd=src/'build',check=True)
 b=src/'build/source/App/EncoderApp';args=shlex.split((b/'CMakeFiles/EncoderApp.dir/link.txt').read_text())
 args[args.index('-o')+1]=str(app/'EncoderApp');args.insert(args.index('-o'),str(obj))
 subprocess.run(args,cwd=b,check=True)
if __name__=='__main__':
 for m in ['B0','D0']:
  for t,l in [('V','opt'),('P','trace')]:build(m,t,l)
