from probe import *
def modify(n,s):
 s=patch(n,s)
 if n=='TrQuant':
    return s.replace('fold::synth(tempCoeff,compID);','if(compID==COMP_Y && fold::act)grid4::synthesis(tempCoeff.buf,fold::tran,fold::gr);')
 return s
def make():
 t=(P3/'collect.h').read_text()
 t=t[:t.index('inline thread_local TCoeff *add')] + '''inline thread_local bool act=false;
inline thread_local int tran=0;
inline thread_local grid4::Block gr;
''' +t[t.index('inline double realPrice'):]
 (R/'collect.h').write_text('#include "lattice.h"\n'+t)
 s=(P3/'sample.h').read_text().replace('#include "basis_table.h"','').replace('sy,choice,last,nz,bits,lambda,d0,p1,m1,p2,m2,p3,m3','sy,mode,last,nz,bits,lambda,D,sum,energy')
 s=s[:s.index(' // DCT')] + ''' gr.init(tu,qp);
''' + s[s.index(' auto measure='):s.index('   PelBuf rec')]+r'''   PelBuf rec(work,b);
   act=true;tran=choice;
   tr.invTransformNxN(tu,c,rec,qp,false);
   act=false;
   int64_t d=0;int sum=0,energy=0;
   for(int j=0;j<n;j++){
     if(choice==-1 && work[j]!=decoded.at(j%w,j/w))abort();
     int e=target[j]-std::clamp(pre[j]+int(work[j]),0,1023);
     d+=e*e;sum+=std::abs(q[j]);energy+=int(q[j]*q[j]);
   }
   fprintf(a.out,"%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%.12f,%.17g,%lld,%d,%d\n",
     ordinal,s.m_poc,b.x,b.y,w,h,qp.Qp(false),intra,nos,L,sy,choice,last,pop,bits,lambda,(long long)d,sum,energy);
   (void)use;
 };
 restore();measure(s0,-1);
 for(int m=0;m<grid4::MODES;m++){
    TCoeff dual[1024];
    double norm=grid4::analysis(src,dual,m,gr);
    restore();solve(tu,CCoeffBuf(dual,b),qp,lambda/norm,ctx);
    for(int t=0;t<4;t++){
      auto&l=leaf[t];if(l.last<0)continue;
      restore();std::copy_n(l.q,n,q);tu.lastPos[c]=l.last;measure(t,m);
    }
    restore();measure(s0,m);
 }
 restore();entries.erase(it);
}
}
'''
 s=s.replace('if(choice==0&&','if(choice==-1&&')
 (R/'sample.h').write_text(s)
 relink(build,S,'Atlas','Decoder',[('TrQuant','Common'),('DepQuant','Common'),('CABACReader','Decoder'),('DecCu','Decoder')],modify)
def evaluate(k,app='Atlas',folder='atlas'):
 d=R/folder/k;d.mkdir(exist_ok=True,parents=True)
 (d/'lam.txt').write_bytes((P3/'paths'/k/'lam.txt').read_bytes())
 rec=run(k,R/app,d,source(k));rec.update(cost=sha(d/'costs.csv'),lam=sha(d/'lam.txt'))
 (d/'receipt.json').write_text(json.dumps(rec,indent=1))
 print(k,'OK',flush=True)
if __name__=='__main__':
 if 'build'in sys.argv:make()
 for k in keys:evaluate(k)
