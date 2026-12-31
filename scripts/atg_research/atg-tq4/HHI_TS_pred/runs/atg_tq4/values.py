from wide import *
from profile import data
def modify4(n,s):
    if n=='DecCu':return widepatch(n,s).replace('wide_sample.h','points.h')
    return widepatch(n,s)
def pointbuild():
 s=(R/'wide_sample.h').read_text()
 u=s[:s.index(' auto measure=')]+r''' TCoeff iy[1024]={};CoeffBuf y(iy,b);tr.getQuant()->dequant(tu,y,c,qp);
 int st=0;
 auto ds=[&](int j){return scan[j].idx;};
 int q0=qp.Qp(false)+1;int norm=TU::needsSqrt2Scale(tu,c);int sh=getTransformShift(10,b.size(),15);
 double step=std::ldexp(g_invQuantScales[norm][q0%6],q0/6+sh-norm-7),du=std::ldexp(1.,norm-2*sh)/lambda;
 for(int j=L;j>=0;--j){
   int k=ds(j);int l=std::abs(q[k]);
   if(l){
     int num=0;for(int h=-3;h<=3;h++)if(j+h>=0&&j+h<=L&&h!=0&&q[ds(j+h)])num++;
     fprintf(a.out,"%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%.12f,%.12f\n",
       ordinal,s.m_poc,b.x,b.y,w,h,qp.Qp(false),intra,int(tu.mtsIdx[c]),nos,L,j,num,st,int(q[k]),int(src[k]),int(iy[k]),step,du);
   }
   st=((st&1)<<1)^((st>>1)^(l&1));
 }
 (void)lambda;(void)work;(void)ctx;(void)restore;(void)s0;
 entries.erase(it);
}
}
'''
 u=u.replace('id,poc,x,y,w,h,qp,intra,K,ls,sy,mode,last,nz,bits,lambda,D,sum,energy,type,bidx,tra,dc,n0','id,poc,x,y,w,h,qp,intra,type,K,L,j,near,state,q,src,y,step,du')
 (R/'points.h').write_text(u)
 relink(build,S,'Point','Decoder',[('CABACReader','Decoder'),('DecCu','Decoder')],modify4)
if __name__=='__main__':
 if 'build'in sys.argv:pointbuild()
 for k in keys:
    wide(k,'Point','features')
