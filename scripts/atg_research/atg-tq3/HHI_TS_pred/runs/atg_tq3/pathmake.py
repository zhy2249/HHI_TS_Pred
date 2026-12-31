from blocks import *
z=D1.parent/'atg_tq2_search'
s=(z/'sample.h').read_text().replace('#include "collect.h"','#include "collect.h"\n#include "basis_table.h"')
s=s.replace('method,sy,choice,last,nz,d0,d1,bits,lambda,cut,hits,changed','sy,choice,last,nz,bits,lambda,d0,p1,m1,p2,m2,p3,m3')
s=s.replace('.57*exp2((qp.Qp(false)-12.)/3.)','realPrice(tu)')
s=s[:s.index(' int hcnt=')] + r''' // DCT of the Laplacian of the supplied predictor
 double v[1024]={},a0[1024]={};
 auto* tw=lift::dct(w); auto* th=lift::dct(h);
 for(int y=0;y<h;++y)for(int k=0;k<w;++k)for(int x=0;x<w;++x)a0[y*w+k]+=tw[k*w+x]*pre[y*w+x];
 for(int k=0;k<h;++k)for(int x=0;x<w;++x)for(int y=0;y<h;++y)v[k*w+x]+=th[k*h+y]*a0[y*w+x];
 double U=0;
 for(int i=0;i<n;i++){
   v[i]*=-(lift::eigen(w)[i%w]+lift::eigen(h)[i/w]);
   U+=v[i]*v[i];
 }
 // approximate one DQ index step
 int trSh=getTransformShift(10,b.size(),15),norm=TU::needsSqrt2Scale(tu,c);
 int qq=qp.Qp(false)+1;double scale=std::ldexp(double(g_invQuantScales[norm][qq%6]),qq/6+trSh-norm-7);
 for(int i=0;i<n;i++)v[i]*=scale/std::sqrt(U+1.);
 int labels[]={0,1,-1,2,-2,3,-3};TCoeff delta[7][1024]{};
 for(int m=1;m<7;m++)for(int i=0;i<n;i++)delta[m][i]=std::lround(v[i]*labels[m]/4);
''' + s[s.index(' auto measure='):s.index('   int64_t dist')]
s=s.replace('choice==0&&mode==0','choice==0')
s+=r'''   fprintf(a.out,"%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%.12f,%.17g",
     ordinal,s.m_poc,b.x,b.y,w,h,qp.Qp(false),intra,nos,L,sy,choice,last,pop,bits,lambda);
   for(int m=0;m<7;m++){
     if(m){add=delta[m];tr.invTransformNxN(tu,c,rec,qp,false);add=nullptr;}
     int64_t dist=0;
     for(int j=0;j<n;j++){
        if(!m&&!choice&&work[j]!=decoded.at(j%w,j/w))abort();
        int e=target[j]-std::clamp(pre[j]+int(work[j]),0,1023);dist+=e*e;
     }
     fprintf(a.out,",%lld",(long long)dist);
   }
   fprintf(a.out,"\n");
   (void)use;
 };
 restore();measure(s0,0);
 for(int m=0;m<7;m++){
    TCoeff dual[1024];
    for(int i=0;i<n;i++)dual[i]=std::clamp<int>(src[i]-delta[m][i],-32768,32767);
    restore();solve(tu,CCoeffBuf(dual,b),qp,lambda,ctx);
    for(int t=0;t<4;t++){
      auto&l=leaf[t];if(l.last<0)continue;
      restore();std::copy_n(l.q,n,q);tu.lastPos[c]=l.last;measure(t,m+1);
    }
 }
 restore();entries.erase(it);
}
}
'''
(R/'sample.h').write_text(s)
