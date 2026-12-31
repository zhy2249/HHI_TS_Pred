#include "wave.hpp"
struct Case{
 const char*name;int n,k,merge,component;float ridge,amp;int leak,mode;
};
constexpr Case spec[]={
 {"one",1,0,0,0,32,.75,11,0},
 {"x",8,1,0,0,32,.75,11,0},{"y",8,2,0,0,32,.75,11,0},
 {"rad",8,3,0,0,32,.75,11,0},{"rad16",16,3,0,0,32,.75,11,0},
 {"x+y",8,4,0,0,32,.5,11,0},{"n4",4,0,0,0,32,.75,11,0},
 {"n8",8,0,0,0,32,.75,11,0},{"n16",16,0,0,0,32,.75,11,0},
 {"site4",4,0,1,0,32,.75,11,0},{"site8",8,0,1,0,32,.75,11,0},{"site16",16,0,1,0,32,.75,11,0},
 {"weighted",8,0,2,0,32,.75,11,0},{"tied23",8,0,3,0,32,.75,11,0},{"avg",8,0,1,0,32,.75,11,1},
 {"tail",8,0,5,0,32,.75,11,0},{"siteUV",8,0,1,1,32,.75,11,0},{"sitePL",8,0,1,2,32,.75,11,0},
 {"half",8,0,1,0,32,.5,11,0},{"long",8,0,1,0,32,.75,16,0},{"short",8,0,1,0,32,.75,7,0},
 {"soft",8,0,1,0,64,.75,11,0},{"fast",8,0,1,0,12,.75,11,0},
 {"peak",8,0,1,0,32,.75,11,2},{"raw",8,0,1,0,32,.75,11,3},{"closed",8,0,1,0,32,.75,11,4},
 {"ev",8,0,1,0,32,.75,11,5},{"forward",8,0,1,0,32,.75,11,6},
 {"slash",8,5,1,0,32,.75,11,0},{"diags",8,6,1,0,32,.75,11,0},{"axes",8,4,1,0,32,.5,11,0},
 {"mix",8,7,1,0,32,.45,11,0},{"aligned",8,8,1,0,32,.75,11,0},{"ell",8,9,1,0,32,.75,11,0}
};
struct Piece {float g=0,h=0;};
struct Grid{
 Piece v[512*4*3]{};
 Piece *u[3]{};int nf=0;
 int slot=0;
 void open(const Case&c,const Tone&t){
  int a=t.col(c.n),b=t.row(c.n),n=c.n,off=512*(c.component==0?0:c.component==1?int(t.c>1):int(t.c-1));
  nf=1;int w=a*n+b;
  if(c.k==1)w=a;
  if(c.k==2)w=b;
  if(c.k==3)w=a+b;
  if(c.k==4){w=a;u[nf++]=v+off+32+b;}
  if(c.k==5)w=a-b+n;
  if(c.k==6){w=a+b;u[nf++]=v+off+32+a-b+n;}
  if(c.k==7){w=a;u[nf++]=v+off+32+b;u[nf++]=v+off+64+a+b;}
  if(c.k==8)w=(int(t.x)*n/t.w)*n+(int(t.y)*n/t.h);
  if(c.k==9)w=int(sqrt(float(a*a+b*b))+.5f);
  u[0]=v+off+w;slot=0;
 }
 Rstats trial(const vector<Tone>&data,const Case&c){
  Rstats stat;float leak=ldexpf(1.f,-c.leak),val=0,g=0,h=0;int seq=-1;
  int nl=c.merge==0?4:c.merge==3?2:1;
  for(auto&t:data){
   if(t.reset!=seq){fill_n(v,nl*3*512,Piece{});seq=t.reset;}
   bool step=!c.merge||t.first()||(c.merge==3&&t.j==1)||c.mode==6;
   bool flush=!c.merge||t.last()||(c.merge==3&&t.j==0)||c.mode==6;
   if(step){
    open(c,t);val=g=h=0;
    int off=(c.merge==0?min(int(t.j),3):c.merge==3?int(t.j>0):0)*1536;
    for(int k=0;k<nf;k++){u[k]+=off;auto&q=*u[k];val+=q.g/(q.h+c.ridge);}
    val*=c.amp;
   }
   float w=c.merge==2?(t.j?0.6f:1.f):c.merge==5?(t.j?1.f:.6f):1.f;
   int row=c.mode==3?t.a:c.mode==2?t.m:t.p;
   int next=table0[row][48+clamp(int(roundf(Rscale*w*val)),-24,24)];
   stat.add(t,row,next);int pp=c.mode==4||c.mode==5?next:row;
   float p=prob4(pp);g+=w*(t.bin-p+(c.mode==4?p*(1-p)*w*val:0.f));h+=w*w*p*(1-p);
   if(flush){
    for(int k=0;k<nf;k++){
     auto&q=*u[k];float f=c.mode==1?1.f/(1.f+t.j):1.f;
     q.g+=g*f-leak*q.g;q.h+=h*f-leak*q.h;
    }
   }
  }
  return stat;
 }
};
int main(int argc,char**argv){
 assert(argc==2);string part=argv[1];assert(part=="train"||part=="select");
 setup();auto records=files(part);vector<string>out(records.size());
 #pragma omp parallel for num_threads(3) schedule(dynamic,1)
 for(size_t i=0;i<records.size();i++){
  auto&m=records[i];auto data=readwave(m);ostringstream w;w<<setprecision(15);
  Grid g;
  for(auto&c:spec)g.trial(data,c).put(w,m.id,c.name);
  out[i]=w.str();
 }
 writeLines("grid_"+part,fields4,out);
}
