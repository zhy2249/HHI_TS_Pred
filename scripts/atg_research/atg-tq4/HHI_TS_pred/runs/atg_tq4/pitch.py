from wide import *
def tiltpatch(n,s):
 s=widepatch(n,s).replace('"wide_sample.h"','"tilt_sample.h"')
 s='#include "tilt.h"\n'+s
 if n=='TrQuant':
    s=s.replace('grid4::synthesis(tempCoeff.buf,fold::tran,fold::gr);','tilt::sc.synth(tu,tempCoeff.buf,fold::tran);')
 if n=='DepQuant':
    k='      // TCQ with 4 states'
    t=s.index(k);p=s.index('      // scalar quantization',t)
    z=s[t:p].replace('lastOffset, pqData','lastOffset, start')
    z=z.replace(k,k+'''
    PQData start[4]{};
    for(int i=0;i<4;i++){
      if(near0&&i!=1&&i!=2)continue;
      start[i]=pqData[i];
      if(tilt::route>=0){
        const auto &u=tilt::sc;
        int k=2*pqData[i].absLevel-(i&1);
        pqData[i].deltaDist=std::llround(u.factor*u.cost(absCoeff,k,tilt::route,false));
        start[i].deltaDist=std::llround(u.factor*u.cost(absCoeff,k,tilt::route,true));
      }
    }''')
    s=s[:t]+z+s[p:]
 return s
def generate():
 s=(R/'wide_sample.h').read_text()
 s=s.replace('gr.init(tu,qp);','tilt::sc.init(tu,qp,lambda);').replace('m<grid4::MODES','m<10')
 s=s.replace('    TCoeff dual[1024];\n    double norm=grid4::analysis(src,dual,m,gr);','    tilt::route=m;').replace('CCoeffBuf(dual,b),qp,lambda/norm,ctx);','CCoeffBuf(src,b),qp,lambda,ctx);tilt::route=-1;')
 (R/'tilt_sample.h').write_text(s)
if __name__=='__main__':
 if 'build'in sys.argv:
    generate();relink(build,S,'Pitch','Decoder',components,tiltpatch)
 for k in keys:wide(k,'Pitch','pitch')
