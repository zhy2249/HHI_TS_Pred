from checkpoint7 import encode_at
from measure7 import *
import struct
O=f/'oracle';O.mkdir(exist_ok=True)
def patchname(name):
 t='#include "oracle7.h"\n'+(A/'EncoderLib'/f'{name}.cpp').read_text()
 if name=='IntraSearch':
    i=t.index('  //===== Bif parameters =====',t.index('bool IntraSearch::xIntraCodingTUBlockLuma('))
    j=t.index('  return true;',i);body=t[i:j].replace('dist +=','local +=');assert body.count('local +=')==2
    return t[:i]+'''  auto price7=[&](){
    Distortion local=0;
'''+body+'''  return local;};
  const auto billed7=price7();
  dist+=billed7;
  if(absSum>0 && !CU::isIBC(*tu.cu)){
    auto &p=shadow7::watch();
    if(auto*u=p.lookup(tu,prd,cs.getResiBuf(area),qp,1,nullptr)){
      Pel stash[1024];PelBuf tmp(stash,area);tmp.copyFrom(rec);
      bool b=pps.m_BIF&&m_bilateralFilter->getApplyBIF(tu,COMP_Y);
      double l=m_pcRdCost->getLambda(true);
      p.emit(*u,b,l,0,billed7);
      for(int m=1;m<u->models;++m){
         PelBuf other(u->U.data()+(m+1)*area.area(),area);
         rec.reconstruct(prd,other,clpRng);
         p.emit(*u,b,l,m,price7());
      }
      rec.copyFrom(tmp);
    }
  }
'''+t[j:]
 mark='#if WCG_EXT\n                currCompCost = m_pcRdCost->calcRdCost(currCompFracBits, currCompDist, false);'
 assert t.count(mark)==1
 return t.replace(mark,'''                if(isLuma(compID) && !CU::isIBC(*tu.cu)){
                  auto &p=shadow7::watch(); const CPelBuf pd=csFull->getPredBuf(compArea);
                  if(auto*u=p.lookup(tu,pd,resiBuf,cQP,0,lumaReshaping?&m_pcReshape->m_fwdLUT:nullptr)){
                    bool b=cs.pps->m_BIF&&m_bilateralFilter->getApplyBIF(tu,COMP_Y);
                    double l=m_pcRdCost->getLambda(false);
                    p.emit(*u,b,l,0,currCompDist);
                    for(int m=1;m<u->models;++m){
                        Pel stash[1024];PelBuf tmp(stash,compArea);
                        tmp.copyFrom(CPelBuf(u->U.data()+(m+1)*compArea.area(),compArea));
                        if(b){
                          PelBuf recIPredBuf=csFull->slice->m_pic->getRecoBuf(compArea);
                          CPelBuf reco=csFull->getRecoBuf(compID);
                          m_bilateralFilter->bilateralFilterRDOdiamond5x5(compID,tmp,pd,tmp,tu.cu->qp,recIPredBuf,reco,cs.slice->clpRng(compID),tu,false);
                        }
                        const auto fee=m_pcRdCost->getDistPart(orgResiBuf,tmp,channelBitDepth,compID,DFunc::SSE);
                        p.emit(*u,b,l,m,fee);
                    }
                  }
                }
'''+mark)
def build_oracle():
 shutil.copy(f/'oracle7.h',O/'oracle7.h')
 def make(n):
    p=O/(n+'.cpp');synced(p,patchname(n));codec.compile_src(e_base,p,'EncoderLib',p.with_suffix('.o'));return p.with_suffix('.o')
 with cf.ThreadPoolExecutor(2)as t:objs=list(t.map(make,['IntraSearch','InterSearch']))
 codec.link(e_base,'EncoderApp',objs,O/'Search')
def cmd(k,app,cfg=e_base):
 a=case(k) if k in test else feedback4.info(k)
 return list(map(str,[app,'-c',cfg/'cfg/encoder_lowdelay_nx2High.cfg','-c',cfg/f'cfg/per-sequence/{a["title"]}.cfg','-i',a['src'],'-fs',a['offset'],'-f',3,'-q',a['qp'],'--TemporalSubsampleRatio=1','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','--OutputBitDepth=10','-b','loop.bin','-o','enc.yuv']))
def short(k):
 z=cd(k);z.mkdir(exist_ok=True,parents=True)
 if k in test+dev:
    d=here/'capture'/k;rec=load(d/'record.json');assert rec['tu']==sha(d/'tu.bin')
    if not (z/'tu.bin').exists():(z/'tu.bin').symlink_to(d/'tu.bin')
    save(z/'start.json',dict(hash=rec['tu'],bits=rec['bits']))
def candidates():
 g=grams(learn)
 return [(name+'_'+kind+'_'+str(round(a*100)),kind,solve(g,kind,solvers()[name],a))for kind in ['split','three']for a in [0,.3,.5,.7,1] for name in ['all','raw','r','main']]
def make_early(k):
 short(k)
 info=case(k);d=cd(k);r=load(d/'start.json');z=O/'train'/k;z.mkdir(exist_ok=True,parents=True)
 exe=obs/'Observe'
 if not (d/'fields.json').exists():
    codec.decoded(exe,info['stream'],d,info['hashes'],'ref',d/'r.yuv')
    assert sha(d/'r.yuv')==load(wdir(k,0)/'meta.json')['rec']
    diff=raw(k)-plane(k,d/'r.yuv');diff.astype('<i2').tofile(d/'post.i16')
    save(d/'fields.json',dict(n=3,h=info['height'],w=info['width'],bits=r['bits']))
 v=candidates();a,i,X=loadx(k);G=X[2:].T.astype('f4')/16
 C=[X[:1].ravel()*0]
 for t,kind,w in v:
    val=group(a,kind)[i]
    u=(G@w.T.astype('f4'))[np.arange(len(i)),val];C.append(np.sign(u)*np.floor(.5+np.abs(u)))
 C=np.stack(C).astype('<i2')
 with (z/'check.dat').open('wb')as fp:
    p=0
    for n,(h,q)in enumerate(block7(k)):
        N=len(q);fp.write(struct.pack('<12i',n,*h[:6],h[8],h[15],len(C),h[11],h[16]));q[:,3].astype('<i4').tofile(fp)
        q[:,1].astype('<i2').tofile(fp);(C[:,p:p+N]+q[None,:,2]).astype('<i2').tofile(fp);p+=N
 assert p==C.shape[1]
 save(z/'names.json',['Current']+[s for s,_,_ in v])
def run(k,tag):
 d=O/tag/k;app=O/'Search'
 info=case(k)if k in test else feedback4.info(k);params=cmd(k,app)
 h=load(wdir(k,0)/'meta.json')
 rec=dict(cmd=params,program=sha(app),data=sha(d/'check.dat'),bs=h['stream'],recon=h['rec'])
 print(time.ctime(),k,'start',flush=True)
 if (d/'ok.json').exists():assert load(d/'ok.json')==rec
 else:
    save(d/'plan.json',rec)
    encode_at(d,params,old.env())
    assert sha(d/'loop.bin')==sha(info['stream'])==h['stream'],(k,'bit identity')
    assert sha(d/'enc.yuv')==h['rec']and 'Total Time:'in (d/'enc.log').read_text()
    save(d/'ok.json',rec)
 print(time.ctime(),k,'matched',flush=True)
def dev_shadow(k):
 make_early(k);run(k,'train')
if __name__=='__main__':
 if 'build'in sys.argv:build_oracle()
 if 'train'in sys.argv:
    with cf.ThreadPoolExecutor(2)as t:list(t.map(dev_shadow,test))
