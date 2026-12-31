#include "observations.hpp"
const double tick=log(2.)/16;
struct Sum {
 int n=0,changed=0,match=0,alter=0,unserved=0;
 double anch=0,cur=0,hist=0,top=0,other=0,half=0,quart=0,conserve=0,still=0,rest=0,lag1=0,lag12=0,earlier=0,back=0,sim=0,late=0;
 double G=0,H=0,Q=0,C=0,GN=0,GD=0,GI=0,J=0;
 void one(const Event&e,int r){
  ++n;int h=e.delta,y=e.y,raw=e.raw;
  double a=paid(y,raw),b=paid(y,r);
  anch+=a;cur+=b;changed+=(r!=raw);
  int rw=odds(raw,h);hist+=a-paid(y,rw);
  auto gain=[&](int dz){return b-paid(y,odds(r,dz));};
  double extra=gain(h);
  top+=extra;
  int sum=0;
  for(int j=0;j<4;j++){int old=e.h[j];sum+=old?(W4[e.c][j][old]+W4[e.c][j][old^1]):0; // The no-y diagnostic also suppresses the reset contribution.}
  int no=clamp(cut(sum,2),-48,48);
  other+=gain(no);
  half+=gain(cut(h,2));quart+=gain(cut(h,4));
  lag1+=gain(e.taps[0]);lag12+=gain(e.taps[0]+e.taps[1]);
  earlier+=gain(e.taps[1]+e.taps[2]+e.taps[3]);back+=gain(cut(h,4)*-1);
  int a0=e.h[0];
  late+=gain(cut(2*(e.taps[1]+e.taps[2]+e.taps[3])+e.taps[0]+(a0?W4[e.c][0][a0^1]:e.taps[0]),2));
  if(!h)return;
  ++match;
  if(raw==r){++unserved;still+=extra;}else rest+=extra;
  double p=(r+0.5)/512.,u=tick*h;
  G+=(y-p)*u;H+=p*(1-p)*u*u;Q+=u*u;
  C+=(y-(raw+.5)/512)*u;
  double g0=y*u-log1p(p*expm1(u));J+=g0/log(2.);
  if((r-raw)*h>0){++alter;sim+=extra;GI+=(y-p)*u;}
  if((r-raw)*h<=0){conserve+=extra;GN+=(y-p)*u;}
  if(raw==r)GD+=(y-p)*u;
 }
 void save0(ostream&os){
  os<<n<<','<<changed<<','<<match<<','<<alter<<','<<unserved<<','<<anch<<','<<cur<<','<<anch-cur<<','<<hist<<','<<top<<','<<other<<','<<half<<','<<quart<<','<<conserve<<','<<still<<','<<rest<<','<<lag1<<','<<lag12<<','<<earlier<<','<<back<<','<<sim<<','<<late<<','<<G<<','<<H<<','<<Q<<','<<C<<','<<GN<<','<<GD<<','<<GI<<','<<J<<'\n';
 }
};
int main(){
 init();ifstream f("work/list.txt");Case k;int num=0;
 ofstream out("tables/parts.csv");
 out<<setprecision(14)<<"case,version,task,n,corrected,hits,same_dir,hits_eq,raw_cost,parent_cost,parent_vs_raw,hist_vs_raw,naive,ignore_y,half,quarter,conflict,neutral,nonneutral,first,first2,old3,reverse,agree,delay1,G,H,Q,C,GN,GD,GI,continuous\n";
 while(k.read(f)){
  array<Sum,37>a{},b{};
  visit(k,[&](const Event&e){
   a[e.part].one(e,e.row[0]);
   if(e.part>=20&&e.part<28)b[e.part].one(e,e.row[1]);
  });
  for(int m=0;m<2;m++)for(int i=0;i<37;i++){
   out<<k.name<<','<<(m?567:508)<<','<<i<<',';
   (m&&i>=20&&i<28?b[i]:a[i]).save0(out);
  }
  if(++num%16==0)cerr<<num<<endl;
 }
 assert(num==64&&out);
}
