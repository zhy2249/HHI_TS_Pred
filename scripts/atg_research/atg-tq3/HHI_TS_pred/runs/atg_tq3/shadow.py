from observe import relink,build,S
from measured import *
def patchR(name,s):
 s='#include "CostShadow.h"\n'+s
 if name=='TrQuant':
    f='    xIT(tu, compID, tempCoeff, pResi);'
    assert s.count(f)==1
    return s.replace(f,f+'''
    if(checkR::rule && tq3r::applies(tu,compID,cQP)){
      auto analysis=[&](const CPelBuf &p,CoeffBuf &t){xT(tu,compID,p,t,t.width,t.height);};
      if(tq3r::recover(tu,cQP,tempCoeff,pResi,analysis,checkR::rule))xIT(tu,compID,tempCoeff,pResi);
    }''')
 if name=='IntraSearch':
    i=s.index('  //===== Bif parameters =====',s.index('bool IntraSearch::xIntraCodingTUBlockLuma('))
    j=s.index('  return true;',i);body=s[i:j].replace('dist +=','local +=');assert body.count('local +=')==2
    return s[:i]+'''  auto localcost=[&](){
  Distortion local=0;
'''+body+'''  return local;};
  const auto d0=localcost();
  dist+=d0;
  if(absSum>0&&tq3r::applies(tu,COMP_Y,qp)){
    auto &sh=checkR::observer();auto r0=cs.getResiBuf(area);
    if(auto *u=sh.chosen(tu,qp,r0,true,false,m_pcReshape->m_fwdLUT)){
      Pel work[1024],backup[1024];PelBuf temp(work,area),saved(backup,area);saved.copyFrom(rec);
      const bool b=pps.m_BIF&&m_bilateralFilter->getApplyBIF(tu,COMP_Y);
      sh.emit(*u,0,r0,d0,m_pcRdCost->getLambda(true),b);
      for(int m=1;m<=4;m++){
        checkR::rule=m;m_pcTrQuant->invTransformNxN(tu,COMP_Y,temp,qp,false);checkR::rule=0;
        rec.reconstruct(prd,temp,clpRng);
        sh.emit(*u,m,temp,localcost(),m_pcRdCost->getLambda(true),b);
      }
      rec.copyFrom(saved);
    }
  }
'''+s[j:]
 assert name=='InterSearch'
 f='#if WCG_EXT\n                currCompCost = m_pcRdCost->calcRdCost(currCompFracBits, currCompDist, false);'
 assert s.count(f)==1
 return s.replace(f,'''                if(tq3r::applies(tu,compID,cQP)){
                  auto&sh=checkR::observer();
                  if(auto*u=sh.chosen(tu,cQP,resiBuf,false,lumaReshaping,m_pcReshape->m_fwdLUT)){
                    const bool b=cs.pps->m_BIF&&m_bilateralFilter->getApplyBIF(tu,compID);
                    sh.emit(*u,0,resiBuf,currCompDist,m_pcRdCost->getLambda(false),b);
                    for(int m=1;m<=4;m++){
                      Pel raw[1024],filtered[1024];PelBuf alt(raw,compArea),tmp(filtered,compArea);
                      checkR::rule=m;m_pcTrQuant->invTransformNxN(tu,compID,alt,cQP,false);checkR::rule=0;
                      tmp.copyFrom(alt);
                      if(b){
                        const CPelBuf prediction=csFull->getPredBuf(compArea);
                        PelBuf recIPredBuf=csFull->slice->m_pic->getRecoBuf(compArea);
                        CPelBuf reco=csFull->getRecoBuf(compID);
                        m_bilateralFilter->bilateralFilterRDOdiamond5x5(compID,tmp,prediction,tmp,tu.cu->qp,
                          recIPredBuf,reco,cs.slice->clpRng(compID),tu,false);
                      }
                      auto d=m_pcRdCost->getDistPart(orgResiBuf,tmp,channelBitDepth,compID,DFunc::SSE);
                      sh.emit(*u,m,alt,d,m_pcRdCost->getLambda(false),b);
                    }
                  }
                }
'''+f)
def task(k):
    out=R/'shadow'/k;out.mkdir(exist_ok=True,parents=True)
    f=R/'blocks'/k/'region.bin'
    if not (out/'region.bin').exists():(out/'region.bin').symlink_to(f)
    cmd=args(k,R/'Shadow',out);idn=dict(case=k,argv=cmd,encoder=sha(R/'Shadow'),data=sha(f))
    if not (out/'manifest.json').exists():(out/'manifest.json').write_text(json.dumps(idn,indent=1))
    else:assert idn==jsonfile(out/'manifest.json')
    if not (out/'stream.bin').exists():
        with open(out/'enc.log','wb')as file:subprocess.run(cmd,check=True,cwd=out,stdout=file,stderr=subprocess.STDOUT)
    assert sha(out/'stream.bin')==cat[k]['sha256']
    assert sha(out/'enc.yuv')==sha(R/'price'/k/'enc.yuv')
    idn.update(hash=sha(out/'stream.bin'),shadow=sha(out/'shadow.csv'),ok=True)
    (out/'receipt.json').write_text(json.dumps(idn,indent=1));print(k,'identical',flush=True)
if __name__=='__main__':
 if 'build'in sys.argv:relink(build,S,'Shadow','Encoder',[('TrQuant','Common'),('IntraSearch','Encoder'),('InterSearch','Encoder')],patchR)
 if 'go'in sys.argv:
    with ThreadPoolExecutor(4)as p:list(p.map(task,keys))
