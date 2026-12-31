#pragma once
#include "events.hpp"
namespace d6{
struct Index{
 int poc,layer,qp,f,g,other;
};
inline map<int,vector<Index>> frames(string part){
 ifstream f("path6/work/links_"+part+".txt");string line;map<int,vector<Index>>v;
 while(getline(f,line)){istringstream d(line);int i;d>>i;Index x;while(d>>x.poc>>x.layer>>x.qp>>x.f>>x.g>>x.other)v[i].push_back(x);}
 return v;
}
using Spot=node5::Position;
inline uint64_t point(int x,int y,int w,int h,int channel){
 if(x<0||y<0)return 0;
 return uint64_t(x)|(uint64_t(y)<<16)|(uint64_t(w)<<32)|(uint64_t(h)<<45)|(uint64_t(channel)<<58);
}
struct Stamp{
 uint8_t seq[38]{},n[38]{};
 void update(const Record&e){int j=e.task;if(n[j]<8)seq[j]|=e.y<<n[j]++;}
};
using Book=unordered_map<uint64_t,Stamp>;
inline const Stamp&seek(const vector<Book>&b,int f,const Spot&p,int dx=0,int dy=0){
 static const Stamp miss;
 if(f<0)return miss;auto it=b.at(f).find(point(p.x+p.w*dx,p.y+p.h*dy,p.w,p.h,p.channel));
 return it==b[f].end()?miss:it->second;
}
inline int key(const Stamp&p,int t,int rank){
 if(p.n[t]<=rank)return 0;
 return 1+((p.seq[t]>>rank)&1);
}
inline int aligned(const Stamp&p,const Stamp&now,int t,int rank){
 int v=key(p,t,rank);
 if(!v)return 0;
 return ((p.seq[t]^now.seq[t])&((1<<rank)-1))?0:v;
}
struct Ref6{
 const Stamp *sa,*sb,*sc,*sd,*se;
 int dist=0,ratio=0;
 void get(const vector<Book>&bank,const vector<Index>&frame,int k,const Spot&p){
  auto&f=frame[k];
  assert(f.f<k&&f.g<k&&f.other<k);
  sa=&seek(bank,f.f,p);sb=&seek(bank,f.g,p);sc=&seek(bank,k,p,-1,0);sd=&seek(bank,k,p,0,-1);se=&seek(bank,f.other,p);
  dist=f.f>=0?min(3,logbin(abs(frame[f.f].poc-f.poc))):0;
  ratio=f.f>=0?(f.qp<frame[f.f].qp?0:f.qp>frame[f.f].qp?2:1):3;
 }
};
}
