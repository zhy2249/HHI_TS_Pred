#pragma once
#include <cstdint>
#include <vector>
#include <array>
#include <fstream>
#include <string>
#include <algorithm>
#include <iostream>
#include <sstream>
#include <cmath>
#include <cstring>
#include <stdexcept>
#include <filesystem>
#include <chrono>
#include <numeric>
#include <iomanip>
#define JVET_BJUT_ATG_E83 1
#include "Atg84.h"
using namespace std;
namespace fs=std::filesystem;
namespace exp85 {
using AtgPath::View;
using Atg83::Evidence;
using AtgPath::State;
using AtgPath::bucket;
using Atg82::delta;
constexpr int NUM=20;
constexpr const char *names[]={"Split","SplitType","Skip","MergeFlag","MergeIdx","InterTools","IntraMode","Motion","RootCBF","CBF","Last","Group","Sig","Level","LFNST","MTS","Sign","TS","Filter","Other"};
struct Raw {uint16_t ctx,st,v;uint8_t lps,x;};
struct States {
  uint16_t slow[2],used[2];uint8_t rate,weight,zero,one;
  unsigned estimate() const {
    const unsigned t[5]={10,12,16,20,22};
    const unsigned a=t[weight>>3],b=t[weight&7];
    return (a*used[0]+b*used[1])>>(a+b<=32?11:12);
  }
};
static_assert(sizeof(States)==12 && sizeof(Raw)==8);
inline unsigned row(unsigned q,int d){return AtgE4::odds[512*(48+clamp(d,-48,48))+q];}
inline double prob(unsigned q){return (q+0.5)/512.;}
inline double ll(unsigned q,unsigned y){return -log2(prob(y?q:511-q));}
inline void verify(bool test,string s){if(!test)throw runtime_error(s);}
struct Case {string role,key;int frames=0;};
inline vector<Case> cases(const string&dir,const string&set){
   ifstream f(dir+"/"+set+".txt");vector<Case> out;Case e;
   while(f>>e.role>>e.key>>e.frames)out.push_back(e);
   verify(!out.empty(),"Missing manifest "+set);
   return out;
}
template<class T>vector<T> take(string p) {
 ifstream f(p,ios::binary|ios::ate);if(!f||f.tellg()<=0||size_t(f.tellg())%sizeof(T))throw runtime_error("bad file "+p);
 vector<T>x(size_t(f.tellg())/sizeof(T));f.seekg(0);f.read((char*)x.data(),x.size()*sizeof(T));if(!f)throw runtime_error("read error");return x;
}
struct Picture {
 string prefix;
 vector<Raw> events;
 vector<States> sts;
 vector<View> view;
 vector<Evidence> ev;
 Picture(const string &root,const string&name,int i):prefix(root+"/data/"+name+"/"+to_string(i)),events(take<Raw>(prefix+".ev")),
     sts(take<States>(prefix+".s85")),view(take<View>(prefix+".view")),ev(take<Evidence>(prefix+".extra")) {
   verify(events.back().ctx==65535&&events.back().x&&sts.size()==ev.size()&&view.size()==ev.size(),"bad layout "+prefix);
 }
};
struct Witness {
 State p{};
 unsigned c=0,r=0,g=0,y=0,e4=0,b=0,u=0,f=0,d0=0,d1=0;
 int d=0;
 Atg83Direct::Pending pending{};
 Witness(){p.mode=5;p.start();}
 void before(const Picture &fr,size_t i,Raw x) {
   c=x.ctx;r=x.st>>6;y=x.x;g=Atg82::families[c];
   if (fr.sts.at(i).estimate()!=r)throw runtime_error("state disagreement "+fr.prefix);
   p.a=fr.view.at(i);p.evidence=fr.ev.at(i);
   d=AtgE4::delta(c,p.history,4);e4=row(r,d);
   b=Atg82::lookup(p,c,r,g);
   pending={};
   // Atg82::lookup has consumed the node transition. Never prepare twice.
   u=row(b,Atg83::displacement(p,c,b,g));
   int fix=p.control.before(g,r,b,u,2);
   f=row(u,fix);
   if(p.control.i<4){
      pending.selected=&p.control.channel[p.control.i][p.control.j];
      pending.uncalibrated=u;
   }
 }
 void after(){
   ++p.run;p.last[c]=++p.tick;p.prevShape=p.a.lw+p.a.lh;p.prevNode=p.a.node;p.lastRow=r;p.epN=p.epWord=0;
   pending.finish(y);Atg82::push(p,c,r,y,g);
 }
};
inline unsigned fold(int a,unsigned shift,unsigned max){return unsigned(clamp((a>>shift)+int(max/2),0,int(max)-1));}
inline unsigned sat(unsigned a,unsigned n){return a>=n?n-1:a;}
inline unsigned scale(unsigned a,unsigned n){return (a*n)>>9;}
inline unsigned polarity(int x){return unsigned(x>0)+2*unsigned(x<0);}
inline unsigned age8(unsigned tick,unsigned t){return t?min(7u,bucket(tick-t+1)):0;}
} // exp85
