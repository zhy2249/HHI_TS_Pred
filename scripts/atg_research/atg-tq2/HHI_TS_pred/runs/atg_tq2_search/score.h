#pragma once
#include "collect.h"
#include "projection.h"
namespace shift{
struct Read{
 int w,h,start,frame=-1;
 FILE *src,*out;
 std::vector<unsigned char> raw;
 Read(){
  w=atoi(getenv("TQ_W"));h=atoi(getenv("TQ_H"));start=atoi(getenv("TQ_START"));
  src=fopen(getenv("TQ_RAW"),"rb");out=fopen("sse.csv","wb");
  if(!src||!out||w<1||h<1)abort();
  raw.resize(w*h);
  fprintf(out,"id,poc,x,y,w,h,Q,intra,last,K,U,Y0,Y1,Y2,Y3,Y4,Y5,Y6,Y7\n");
 }
 void get(int p){
    if(p==frame)return;
    if(fseek(src,1L*(p+start)*w*h*3/2,SEEK_SET)||fread(raw.data(),1,raw.size(),src)!=raw.size())abort();
    frame=p;
 }
};
inline void test(TrQuant&tr,TransformUnit&tu,const CPelBuf&pred,const CPelBuf&decoded,
 const QpParam&qp,const std::vector<Pel>&lut,bool orgCurve,bool predCurve,int intra){
 const CompID c=COMP_Y;const auto &s=*tu.cs->slice;const auto &b=tu.blocks[c];
 const int w=b.width,h=b.height,n=w*h;
 if(!fold::eligible(tu)||tu.lastPos[c]<0||tu.mtsIdx[c]!=MtsType::DCT2_DCT2||TU::getNstIdx(tu,c))return;
 static Read r;r.get(s.m_poc);static int idx=0;int Y[1024],P[1024];int nz=0,ones=0;
 for(int y=0,i=0;y<h;y++)for(int x=0;x<w;x++,i++){
    int v=4*r.raw[(b.y+y)*r.w+b.x+x];int p=pred.at(x,y);
    Y[i]=orgCurve?lut[v]:v;P[i]=predCurve?lut[std::clamp(p,0,1023)]:p;
    int a=std::abs(tu.getCoeffs(c).buf[i]);nz+=a!=0;ones+=a==1;
 }
 fprintf(r.out,"%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d",idx++,s.m_poc,b.x,b.y,w,h,qp.Qp(false),intra,tu.lastPos[c],nz,ones);
 for(int m=0;m<8;m++){
    Pel work[1024];PelBuf rec(work,b);
    option=m;tr.invTransformNxN(tu,c,rec,qp,false);option=0;int64_t sse=0;
    for(int j=0;j<n;j++){
       if(!m&&work[j]!=decoded.at(j%w,j/w))abort();
       int e=Y[j]-std::clamp(P[j]+int(work[j]),0,1023);sse+=e*e;
    }
    fprintf(r.out,",%lld",(long long)sse);
 }
 fprintf(r.out,"\n");
}
}
