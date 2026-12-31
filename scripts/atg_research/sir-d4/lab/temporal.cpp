#include "scores.hpp"
// Prefix-only calibration on regular events in the same substream. No frame-to-frame signal.
struct FitRec{
 float residual=0,info=0;
 int fr=-1;
};
struct Opt{
 string id;int type,rate,leak,level,scale;
 vector<int>cols;
 vector<vector<FitRec>> learn;
 int calc(int original,int ix[],int fr,int y){
  float w[8];int m=0;float c=0;
  for(auto k:cols){
   auto&v=learn[m][ix[k]];
   if(v.fr!=fr){v=FitRec{};v.fr=fr;}
   float val=type==0?v.residual/(rate+v.info):v.residual;
   c+=w[m++]=clamp(val,-.85f,.85f);
  }
  int corr=clamp(int(lround(c/eta)),-32,32);
  int p=odds(original,clamp(level+corr,-48,48));
  float q=(p+.5f)/512.f;
  float delta=y-q,h=q*(1-q);
  m=0;
  for(auto k:cols){
   auto&v=learn[m][ix[k]];
   if(type==0){
    v.residual+=delta+h*w[m];v.info+=h;
    if(v.info>leak){v.info*=.5f;v.residual*=.5f;}
   }else{
    v.residual=clamp(v.residual+(delta-v.residual*(float(rate)/leak))/rate,-.85f,.85f);
   }
   m++;
  }
  return level+corr;
 }
};
int main(int argc,char**argv){
 setup();define();string name=argv[1];ofstream f("tables/"+name+".csv");header(f);
 vector<Opt> opts;
 auto add=[&](string nm,int typ,int rate,int leak,int scale,initializer_list<int>ks){
  Opt o{nm,typ,rate,leak,0,scale,ks,{}};
  opts.push_back(o);
 };
 add("none",0,120,200,9,{});
 for(int k:{16,48,128}){
  add("area"+to_string(k),0,k,400,9,{0});
  add("multi"+to_string(k),0,k,400,9,{0,1,2,3});
  add("votes"+to_string(k),0,k,200,9,{0,1,2,3,4,5,6,7});
  add("cell"+to_string(k),0,k,400,9,{8,9,10,11});
 }
 for(int k:{32,96,256}){
  add("const"+to_string(k),1,k,512,9,{0});
  add("grad"+to_string(k),1,k,512,9,{0,1,2,3});
  add("sites"+to_string(k),1,k,2048,9,{8,9,10,11});
 }
 vector<string>names;for(auto&v:opts)names.push_back(v.id);
 for(auto&s:segments)if(s.title<4){
  File cache("work/"+s.id+".cache");
  for(auto&o:opts)o.learn.assign(o.cols.size(),vector<FitRec>(4096));
  Table0 acc(names);int fr=-1;
  stream(s,[&](const Record&e,const Bus&b){
   auto*w=(const signed char*)cache.next(16)+8;int d=accumulate(w,w+8,0);
   auto*r=acc.ref0(e);int t=e.task,g=dir0[t],q=e.b,y=e.t>>11,z=e.r,c=e.t&2047;
   auto&last=b.h[0];
   int area=min(7,int(e.lw+e.lh)/2),sign=(q>=256);
   int ix[]={
    t*8+area,t,t*8+turn(q-z),t*16+(last.role%16),
    t*16+(e.mode%4)*4+min(3,int(e.skip)), t*8+(q>>6),g*64+(c&63),t*8+(b.history&7),
    g, t*8+(e.mode%4)*2+sign,t*8+area,g*64+(last.node&63)
   };
   for(auto&o:opts){
    o.level=(d<0?-1:1)*((abs(d)*o.scale+8)/16);
    int v=o.calc(q,ix,e.fr,y);(r++)->push(y,q,v,o.cols.size());
   }
   fr=e.fr;
  });assert(cache.end());acc.write(f,s.i);
 }
}
