from measure7 import *
B=f/'proxy';B.mkdir(exist_ok=True)
def build_bif():
 d=(A/'DecoderLib/DecCu.cpp').read_text()
 for x,y in [('m_pcTrQuant->invTransformNxN(currTU, compID, resiBuf, cQP, hasSignPred);','if(isLuma(compID))bill::tap(currTU,cs.getPredBuf(area),resiBuf,m_pcReshape->m_fwdLUT,m_pcReshape->m_invLUT,false,lumaReshape);'),('m_pcTrQuant->invTransformNxN(tu, compID, piResi, cQP, hasSignPred);','if(isLuma(compID))bill::tap(tu,piPred,piResi,m_pcReshape->m_fwdLUT,m_pcReshape->m_invLUT,true,slice.m_lmcsEnabledFlag&&(slice.isIntra()||m_pcReshape->m_ctuFlag));')]:
    assert d.count(x)==1;d=d.replace(x,x+'\n    '+y)
 p=B/'DecCu.cpp';synced(p,'#include "proxy7.h"\n'+d)
 for name in ('pass7.h','proxy7.h'):shutil.copy(f/name,B/name)
 codec.compile_src(e_base,p,'DecoderLib',B/'p.o');codec.link(e_base,'DecoderApp',[B/'p.o'],B/'Read')
def get(k):
 d=cd(k);pr=B/'Read'
 if not (d/'rdo.json').exists():
    if k in test:
        x=case(k);s=x['stream'];md=x['hashes'];r=load(wdir(k,0)/'meta.json')['rec']
    else:
        a,md,s,_=rawinfo(k,True);r=a['reference']
    with tempfile.TemporaryDirectory(dir=d)as p:
        p=P(p);u=p/'o.yuv'
        codec.decoded(pr,s,p,md,'read',u);assert r==sha(u)
        (p/'rdo.bin').replace(d/'rdo.bin')
    save(d/'rdo.json',dict(hash=sha(d/'rdo.bin'),program=sha(pr),rec=r))
 q=load(d/'rdo.json');assert sha(pr)==q['program']and q['hash']==sha(d/'rdo.bin')
 p=np.fromfile(d/'rdo.bin','<i2');n=0;s=[];B0=[]
 for h,u in block7(k):
    a=p[n:n+16].view('<i4');n+=16
    assert h[:5]==tuple(a[:5]);B0.append(a[6])
    s.append(u[:,0]-u[:,1]-p[n:n+len(u)]);n+=len(u)
 assert n==len(p)
 s=np.concatenate(s).astype('i2')
 np.savez(d/'rdo.npz',B=B0,e=s)
 print(k,len(B0),sum(map(int,B0)),flush=True)
if __name__=='__main__':
 if 'build'in sys.argv:build_bif()
 if 'dev'in sys.argv:
    with cf.ProcessPoolExecutor(4)as pool:list(pool.map(get,learn+dev7+test))
