from object import *
from price_run import *
def patchsearch(n,s):
 s='#include "Measure.h"\n'+s
 if n=='IntraSearch':
    i=s.index('  //===== Bif parameters =====',s.index('bool IntraSearch::xIntraCodingTUBlockLuma('))
    j=s.index('  return true;',i);body=s[i:j].replace('dist +=','local +=');assert body.count('local +=')==2
    return s[:i]+'''  auto localcost=[&](){
  Distortion local=0;
'''+body+'''  return local;};
  const auto d0=localcost();dist+=d0;
  if(absSum>0&&ret::tap().matched(tu,cs.getResiBuf(area),qp,true,false,m_pcReshape->m_fwdLUT)){
      Pel backup[1024];PelBuf saved(backup,area);saved.copyFrom(rec);
      const bool b=pps.m_BIF&&m_bilateralFilter->getApplyBIF(tu,COMP_Y);
      auto score=[&](PelBuf candidate){
        rec.reconstruct(prd,candidate,clpRng);
        return localcost();
      };
      ret::measure(*m_pcTrQuant,tu,qp,d0,m_pcRdCost->getLambda(true),b,nullptr,score);
      rec.copyFrom(saved);
  }
'''+s[j:]
 assert n=='InterSearch'
 f='#if WCG_EXT\n                currCompCost = m_pcRdCost->calcRdCost(currCompFracBits, currCompDist, false);'
 assert s.count(f)==1
 return s.replace(f,'''                if(compID==COMP_Y&&ret::tap().matched(tu,resiBuf,cQP,false,lumaReshaping,m_pcReshape->m_fwdLUT)){
                   const bool b=cs.pps->m_BIF&&m_bilateralFilter->getApplyBIF(tu,compID);
                   auto score=[&](PelBuf alt){
                      Pel filtered[1024];PelBuf tmp(filtered,compArea);tmp.copyFrom(alt);
                      if(b){
                        const CPelBuf prediction=csFull->getPredBuf(compArea);
                        PelBuf recIPredBuf=csFull->slice->m_pic->getRecoBuf(compArea);
                        CPelBuf reco=csFull->getRecoBuf(compID);
                        m_bilateralFilter->bilateralFilterRDOdiamond5x5(compID,tmp,prediction,tmp,tu.cu->qp,
                          recIPredBuf,reco,cs.slice->clpRng(compID),tu,false);
                      }
                      return m_pcRdCost->getDistPart(orgResiBuf,tmp,channelBitDepth,compID,DFunc::SSE);
                   };
                   ret::measure(*m_pcTrQuant,tu,cQP,currCompDist,m_pcRdCost->getLambda(false),b,lumaReshaping?&m_pcReshape->m_fwdLUT:nullptr,score);
                }
'''+f)
def compile_all():
 with ThreadPoolExecutor(3)as pool:
    jobs=[pool.submit(make,n,'Encoder',patchsearch)for n in ('IntraSearch','InterSearch')]
    jobs.append(pool.submit(make,'DepQuant','Common',lambda n,s:patchdq(s)))
    for j in jobs:j.result()
 link()
def run_one(k,folder,tag='Probe'):
 p=R/folder/k;p.mkdir(exist_ok=True,parents=True)
 a=R/'anchors'/k/'region.bin'
 if not (p/'region.bin').exists():(p/'region.bin').symlink_to(a)
 assert sha(a)==jsonfile(a.parent/'receipt.json')['sha']
 app=R/tag;cmd=args(k,app,p)
 rec=dict(case=k,anchor=sha(a),app=sha(app),cmd=cmd,expected=cat[k]['sha256'])
 f=p/'manifest.json'
 if f.exists():assert jsonfile(f)==rec
 else:f.write_text(json.dumps(rec,indent=2))
 if not (p/'stream.bin').exists():
    with (p/'enc.log').open('wb')as o:subprocess.run(cmd,cwd=p,check=True,stdout=o,stderr=subprocess.STDOUT)
 assert sha(p/'stream.bin')==cat[k]['sha256']and sha(p/'enc.yuv')==sha(P3/'price'/k/'enc.yuv')
 rec.update(hash=sha(p/'stream.bin'),recon=sha(p/'enc.yuv'),table=sha(p/'paths.csv'),visits=sha(p/'visits.csv'))
 (p/'receipt.json').write_text(json.dumps(rec,indent=2));print(k,'baseline bytes and pixels verified',flush=True)
if __name__=='__main__':
 if 'build'in sys.argv:compile_all()
 if 'go'in sys.argv:
    with ThreadPoolExecutor(4)as pool:
        list(pool.map(lambda k:run_one(k,sys.argv[-1]),keys))
