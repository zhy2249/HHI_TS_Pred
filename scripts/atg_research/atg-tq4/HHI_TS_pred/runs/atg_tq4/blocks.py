from observe import *
D1=P.home()/'.codex/visualizations/2026/12/14/01a2725b-d9d4-7a93-81f4-6a5368144968/atg-tq2/HHI_TS_pred/runs/atg_tq2_dq'
import numpy as np
def injection(s):
    q='    m_pcTrQuant->invTransformNxN(tu, compID, piResi, cQP, hasSignPred);'
    p='    m_pcTrQuant->invTransformNxN(currTU, compID, resiBuf, cQP, hasSignPred);'
    assert s.count(q)==s.count(p)==1
    return s.replace(q,q+'\n    if(isLuma(compID))probe::sample(*m_pcTrQuant,tu,piPred,piResi,cQP,m_pcReshape->m_fwdLUT,slice.m_lmcsEnabledFlag&&(m_pcReshape->m_ctuFlag||slice.isIntra()),false,1);').replace(p,p+'\n    if(isLuma(compID))probe::sample(*m_pcTrQuant,currTU,cs.getPredBuf(currTU.blocks[compID]),resiBuf,cQP,m_pcReshape->m_fwdLUT,cs.slice->m_lmcsEnabledFlag&&(m_pcReshape->m_ctuFlag||cs.slice->isIntra()),lumaReshape,0);')
def blocks(k):
 a=np.fromfile(P3/'blocks'/k/'region.bin','<i4');i=0
 while i<len(a):
    h=a[i:i+16];i+=16
    n=int(h[3]*h[4]);b=a[i:i+n*7].reshape(-1,7);i+=n*7
    yield h,b
 assert i==len(a)
def collect(k):
 path=P3/'blocks'/k
 p=run(k,R/'Signal',path,source(k))
 old=E/'complete'/k
 assert sha(old/'moments.bin')==jsonfile(old/'record.json')['sha']
 a=np.fromfile(old/'moments.bin','<i4');i=0;N=set()
 for h,b in blocks(k):
    v=a[i:i+16];n=h[3]*h[4];i+=16;f=a[i:i+n*4].reshape(n,4);i+=n*4
    assert np.array_equal(h[:6],v[:6])and tuple(h[6:8])==tuple(v[10:12])
    assert np.array_equal(f[:,3],b[:,6])
    assert np.array_equal(f[:,:3],b[f[:,3]][:,[3,5,4]])
    x,y,w,h0=map(int,h[1:5])
    for u in range(x,x+w,4):
       for t in range(y,y+h0,4):
          key=(int(h[0]),u,t);assert key not in N;N.add(key)
 assert i==len(a)
 p['measure']=sha(path/'region.bin');p['occupied']=len(N);p['old']=sha(old/'moments.bin')
 (path/'proof.json').write_text(json.dumps(p,indent=1))
 print(k,'checked',len(N)*16,flush=True)
if __name__=='__main__':
 if 'build'in sys.argv:relink(build,S,'Signal','Decoder',[('DecCu','Decoder')],lambda n,s:'#include "region.h"\n'+injection(s))
 for k,x in cat.items():
    if x['scope'] in sys.argv[1:]and x['qp'] in ('27','37'):collect(k)
