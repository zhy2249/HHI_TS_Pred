#include "observations.hpp"
struct Rom{
 File buf;
 bool special,all;
 int ids,wideOff;
 struct Result{int v;bool read,wide,dep;};
 Rom(string label,int n,int n16):buf("meta/"+label+".pkg"),special(label!="D4"),all(label=="pairAll"),ids(n),wideOff(1362+20*n+2*n16){}
 uint8_t code(int c)const{return buf.start[c];}
 Result get(int c,int j,int h)const{
  if(!code(c))return {};
  auto z=buf.start+1362+(code(c)-1)*20+j*5;
  int off=word(z)&(special?2047:4095),b=z[1]>>4;
  bool wide=special&&(z[1]&8);
  if(!off)return {};
  unsigned token=j?h:h>>1;
  int nibble=(token^(token>>4)^(token>>8))&15;
  if(!(word(z+3)>>nibble&1))return {};
  unsigned hash=token*(2*z[2]+1)&4095,slot=off-1+(hash>>(12-b));
  if(wide){
   unsigned off0=wideOff+4*slot;
   assert(!j&&off0+4<=buf.size);
   uint32_t pair;memcpy(&pair,buf.start+off0,4);
   if((pair&4095)!=token)return {0,true,true,false};
   int left=(int8_t)((pair>>12)&255),right=(int8_t)((pair>>20)&255);
   return {h&1?right:left,true,true,left!=right};
  }
  unsigned off0=1362+20*ids+2*slot;assert(off0+2<=unsigned(wideOff));
  unsigned v=word(buf.start+off0);
  if((v^hash)&((1u<<(12-b))-1))return {0,true,false,false};
  return {int(int16_t(v))>>(12-b),true,false,false};
 }
};
struct Norm{
 int called=0,words=0,w32=0,peak=0,branch=0,dependent=0;
 double gain[2]{};
};
int main(){
 init();Case k;ifstream seq("work/list.txt");
 ofstream out("tables/rom.csv");out<<setprecision(15)<<"case,model,touched,probes,w32,peak,paired_probes,truth_changes,gain508,gain567\n";
 for(string name:{"D4","pairFilter","pairAll"}){
  Rom p(name,135,name=="D4"?933:name=="pairFilter"?859:547);
  seq.clear();seq.seekg(0);int n=0;
  while(seq>>ws,k.read(seq)){
   File sc("work/"+k.name+".sc");Norm z;
   visit(k,[&](const Event&e){
    auto*m=(const int8_t*)sc.next(2);bool repl=e.g==18||e.g==12||e.part==9;
    if(!p.code(e.c)&&!repl)return;
    z.called+=p.code(e.c)!=0;int read=0,d=0;
    for(int j=0;j<4;j++){auto v=p.get(e.c,j,e.h[j]);d+=v.v;read+=v.read;z.w32+=v.wide;z.branch+=v.wide;z.dependent+=v.dep;}
    z.peak=max(z.peak,read);z.words+=read;
    int inc=cut(clamp(d,-96,96),repl?2:8);
    for(int i=0;i<2;i++){
     assert(repl||m[i]!=127);
     z.gain[i]+=paid(e.y,e.row[i])-paid(e.y,odds(e.raw,(repl?0:int(m[i]))+inc));
    }
   });
   out<<k.name<<','<<name<<','<<z.called<<','<<z.words<<','<<z.w32<<','<<z.peak<<','<<z.branch<<','<<z.dependent<<','<<z.gain[0]<<','<<z.gain[1]<<'\n';
   ++n;
  }
  assert(n==64);cerr<<"ok "<<name<<endl;
 }
}
