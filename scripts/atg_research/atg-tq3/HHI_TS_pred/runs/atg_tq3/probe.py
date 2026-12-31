from blocks import *
from price_run import keys
def patch(name,s):
 if name=='DecCu':return '#include "sample.h"\n'+injection(s).replace("probe::sample","fold::test")
 if name=='CABACReader':
    q='void CABACReader::residual_coding_last(TransformUnit &tu, CompID compID, CUCtx &cuCtx)\n{'
    assert s.count(q)==1
    return '#include "collect.h"\n'+s.replace(q,q+'\n  fold::capture(tu,compID,getCtx());')
 if name=='TrQuant':
    f='  DTRACE_COEFF_BUF(D_TCOEFF, tempCoeff, tu, tu.cu->predMode, compID);'
    assert s.count(f)==1
    return '#include "collect.h"\n'+s.replace(f,'  fold::synth(tempCoeff,compID);\n'+f)
 assert name=='DepQuant'
 s=s.replace('  if (firstTestPos < 0)\n  {\n    return;', '  firstTestPos=numCoeff-1;\n  if (firstTestPos < 0)\n  {\n    return;')
 assert 'firstTestPos=numCoeff-1' in s
 def after(s,k,v):
    assert s.count(k)==1
    return s.replace(k,k+'\n'+v)
 s=after(s,'  //===== find best path =====','''  for(int t=0;t<4;t++){
    auto &dst=fold::leaf[t];dst.last=-1;dst.val=m_trellis[t].rdCost;std::fill_n(dst.q,numCoeff,0);
    if(dst.val>=(int64_t(1)<<50))continue;
    int id=t;
    for(int j=0;id>=0&&j<numCoeff;j++){
      if(id>=8)abort();
      auto dec=m_trellis[j*8+id];int pos=tuPars.m_scanId2BlkPos[j].idx;
      if(dec.absLevel<0){dst.last=-1;break;}
      dst.q[pos]=tCoeff[pos]<0?-dec.absLevel:dec.absLevel;
      id=dec.prevId;if(dec.absLevel)dst.last=j;
    }
    if(id!=-1)dst.last=-1;
  }''')
 return '#include "collect.h"\n'+s+'''
namespace fold{
void solve(TransformUnit&tu,const CCoeffBuf&src,const QpParam&qp,double lam,const Ctx&ctx){
 static bool ready=false;if(!ready){DQIntern::g_Rom.init();ready=true;}
 static DQIntern::DepQuant quant;
 TCoeff sum=0;
 quant.quant(tu,src,COMP_Y,qp,lam,ctx,sum,false,nullptr);
}
}
'''
def probe(case):
    p=R/'paths'/case;p.mkdir(exist_ok=True,parents=True)
    z=[m for m in read(R/'lambda.csv')if m['case']==case]
    (p/'lam.txt').write_text(''.join(' '.join(m[t]for t in ('frame','x','y','actual'))+'\n'for m in z))
    data=run(case,R/'Route',p,source(case))
    data.update(costs=sha(p/'costs.csv'),prices=sha(p/'lam.txt'))
    (p/'receipt.json').write_text(json.dumps(data,indent=1))
    print(case,flush=True)
if __name__=='__main__':
 if 'build'in sys.argv:relink(build,S,'Route','Decoder',[('DepQuant','Common'),('CABACReader','Decoder'),('TrQuant','Common'),('DecCu','Decoder')],patch)
 for k in keys:probe(k)
