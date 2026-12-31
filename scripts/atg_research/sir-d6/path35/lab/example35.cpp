#include "tail35.hpp"
namespace special35{
void example(){
 auto ls=files("select");auto&m=ls.at(0);Source d(m,"select");
 Handle h;h.load();h.reset();
 ifstream f("path35/work/fit.i16",ios::binary);int16_t w[6][34];f.seekg(21*sizeof(w));f.read((char*)w,sizeof w);assert(f);
 int frame=-1,entry=-1,subtotal=0,span=0,before=0;
 ostringstream o;ostringstream head;
 for(int j=0;j<d.x.n;j++){
  auto&e=d.x[j];auto&s=d.s[j];
  if(frame!=e.seq){h.reset();frame=e.seq;}
  int a=h.ask(e,s,d.score[j],d.signedSum[j]);int y=e.y;
  bool done=false;
  if(which(e)==1){
   int k=h.p.k;
   if(k==1){
    entry=j;o.str("");subtotal=0;
    before=_mm_extract_epi16(h.d.banked[1],0);
    if(before&32768)before-=65536;
    head.str("");
    for(int z=0;z<32;z++)head<<z<<','<<h.field.feat[z]<<','<<w[0][z]<<','<<w[1][z]-w[0][z]<<'\n';
   }
   int score=h.p.memory.partial;
   if(k>1){
    score=0;
    for(int r=0;r<34;r++)score+=w[k-2][r]*h.field.feat[r];
    h.row=step28::row(e.u,score+h.d.read);
   }
   int rate=int16_t(_mm_extract_epi16(h.d.weight,0));
   subtotal+=1024*y-2*h.row-1;
   int bias=k==1?0:int(w[k-2][0]),scale=k==1?0:int(w[k-2][32]),square=k==1?0:int(w[k-2][33]);
   int pay=(!y||k==7)?clamp(before+((rate*subtotal+512)>>10),-32768,32767):before;
   o<<m.id<<','<<j<<','<<k<<','<<e.u<<','<<score<<','<<h.d.read<<','<<h.row<<','<<y<<','<<subtotal<<','<<rate<<','<<before<<','<<pay<<','<<bias<<','<<scale<<','<<square<<'\n';
   done=k>=5&&(!y||k==7)&&entry>=0;
  }
  h.update(e,y);
  if(done){
   int after=int16_t(_mm_extract_epi16(h.d.banked[1],0));assert(after==clamp(before+((int16_t(_mm_extract_epi16(h.d.weight,0))*subtotal+512)>>10),-32768,32767));
   string a="i,event,k,raw,score,tilt,q,y,sum,step0,initial,post,bias,scale,square\n"+o.str();
   p5::save5("path35/tables/example.csv",a.data(),a.size());
   string b="column,x,intercept,delta\n"+head.str();
   p5::save5("path35/tables/basis.csv",b.data(),b.size());return;
  }
 }
 abort();
}
}
int main(){setup();pull29::load();special35::example();}
