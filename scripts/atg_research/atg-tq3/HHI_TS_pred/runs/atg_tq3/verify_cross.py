from shadow import *
from blocks import injection
from r2 import P0
def build_cross(name,s):
 if name=='TrQuant':return patchR(name,s)
 q='    m_pcTrQuant->invTransformNxN(currTU, compID, resiBuf, cQP, hasSignPred);'
 assert s.count(q)==1
 return '#include "CostShadow.h"\n#include "region.h"\n'+s.replace(q,q+'''
    if(tq3r::applies(currTU,compID,cQP)){
      static probe::Input input;
      static FILE*out=fopen("dual.csv","w"); if(!out)abort();
      const int p=cs.slice->m_poc;input.seek(p);
      const auto &lut=m_pcReshape->m_fwdLUT;
      const bool curved=cs.slice->m_lmcsEnabledFlag&&(m_pcReshape->m_ctuFlag||cs.slice->isIntra());
      Pel tmp[1024];PelBuf t(tmp,area);const auto pred=cs.getPredBuf(area);
      checkR::rule=4;m_pcTrQuant->invTransformNxN(currTU,compID,t,cQP,false);checkR::rule=0;
      int64_t d=0,d1=0;int change=0;
      for(int y=0;y<int(area.height);++y)for(int x=0;x<int(area.width);++x){
        const int v=4*input.raw[(y+area.y)*input.w+x+area.x],ref=curved?lut[v]:v;
        const int pr=pred.at(x,y),px=lumaReshape?lut[std::clamp(pr,0,1023)]:pr;
        int e=ref-std::clamp(px+int(resiBuf.at(x,y)),0,1023);d+=e*e;
        e=ref-std::clamp(px+int(t.at(x,y)),0,1023);d1+=e*e;
        change+=resiBuf.at(x,y)!=t.at(x,y);
      }
      fprintf(out,"%d,%d,%d,%d,%d,%d,%lld,%lld,%d,%d\\n",p,area.x,area.y,area.width,area.height,cQP.Qp(false),(long long)d,(long long)d1,change,int(CU::isIBC(*currTU.cu)));
    }''')
def cross(k):
    t=R/'cross'/k;v=source(k)
    proof=run(k,R/'Joint',t,v)
    f=t/'dual.csv';proof['table']=sha(f);(t/'receipt.json').write_text(json.dumps(proof,indent=1))
    z=np.loadtxt(f,delimiter=',',dtype=np.int64)
    pos=set()
    for p,x,y,w,h,*_ in z:
       for j in range(x,x+w,4):
        for i in range(y,y+h,4):
            assert(p,j,i)not in pos;pos.add((p,j,i))
    if k in keys:
        hist=read(R/'shadow'/k/'shadow.csv');from0={(j['id']):int(j['raw']) for j in hist if j['mode']=='0' and j['intra']=='0'}
        to1={(j['id']):int(j['raw']) for j in hist if j['mode']=='4' and j['intra']=='0'}
        coord={(int(h[0]),int(h[1]),int(h[2])):str(i)for i,h,b,l,c in match(k)}
        for p,x,y,w,h,q,d0,d1,*_ in z:
            i=coord[p,x,y]
            if i in from0:assert d0==from0[i]and d1==to1[i]
    r=dict(case=k,stage='dev'if k in keys else 'transfer',blocks=len(z),ibc=z[:,9].sum(),frames=len(proof['md5']),pix=len(pos)*16,changed=z[:,8].sum(),
        D0=z[:,6].sum(),D1=z[:,7].sum(),delta=z[:,7].sum()-z[:,6].sum(),pct=100*(z[:,7].sum()/z[:,6].sum()-1),wins=(z[:,7]<z[:,6]).sum(),loss=(z[:,7]>z[:,6]).sum(),winFrames=sum(z[z[:,0]==p,7].sum()<z[z[:,0]==p,6].sum()for p in set(z[:,0])),occupiedFrames=len(set(z[:,0])),stream=proof['input'],table=proof['table'])
    print(k,r['blocks'],round(r['pct'],4),flush=True)
    return r
if __name__=='__main__':
 if 'build'in sys.argv:relink(build,S,'Joint','Decoder',[('TrQuant','Common'),('DecCu','Decoder')],build_cross)
 if 'go'in sys.argv:
    held=[k for k,a in cat.items()if a['scope']=='unseen32'and a['qp']in('27','37')]
    assert len(held)==4
    rows=[cross(k)for k in held+keys]
    save(R/'cross.csv',rows)
