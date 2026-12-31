// Deterministic lower certificate for a four-tap causal projection.
// A hash collision discards evidence. It can never create a distinction.
#include "paths.hpp"
#include <iostream>
#include <map>
#include <set>
#include <functional>
using namespace std;
using namespace e4;

struct Node {
  size_t count;
  vector<pair<W,U>> edge;
};
using Vector=vector<W>;
using Set=set<Vector>;
map<Set,U> canon;
vector<Node> nodes{{1,{}}};
U intern(const Set &s){
  if(s.size()<=1)return 0; // translates the future output by a fixed vector
  auto it=canon.find(s);
  if(it!=canon.end())return it->second;
  map<W,Set> child;
  for(auto &v:s)child[v[0]].emplace(v.begin()+1,v.end());
  Node node{s.size(),{}};
  for(auto &e:child)node.edge.emplace_back(e.first,intern(e.second));
  U idx=nodes.size();
  if(idx>65535)throw runtime_error("node id");
  canon[s]=idx;
  nodes.push_back(move(node));
  return idx;
}

W extend(W state,U node){return node?(state<<16)+node:state;}
struct Record{
  W y,group,mass;
  bool operator<(const Record& b) const{
    if(y!=b.y)return y<b.y;
    return mass!=b.mass?mass>b.mass:group<b.group;
  }
};
void expand(W state, Record r, vector<Record>& out){
  if(!state){out.push_back(r);return;}
  for(auto [value,k]:nodes[state&65535].edge)
    expand(state>>16,{r.y+value,extend(r.group,k),r.mass*nodes[k].count},out);
}
W mix(W x){
  x+=0x9e3779b97f4a7c15ULL;
  x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
  x=(x^(x>>27))*0x94d049bb133111ebULL;
  return x^(x>>31);
}
using Term=array<int,3>;
int main(int argc,char**argv){
  if(argc!=3)throw runtime_error("memory fit_dir work_cap");
  W cap=stoull(argv[2]);
  vector<Term> t[4];
  int low[C]{},high[C]{};
  for(int j=0;j<4;j++){
    ifstream f(string(argv[1])+"/table"+to_string(j)+".txt");
    int axis,c,x,v,n,lo[C]{},hi[C]{}; double g,h,k;
    while(f>>axis>>c>>x>>v>>k>>g>>h>>n){
      if(axis!=j || c<0 || c>=int(C) || x<0 || x>2725)throw runtime_error("bad input");
      lo[c]=min(lo[c],v);hi[c]=max(hi[c],v);
      t[j].push_back({c,x,v});
    }
    if(t[j].empty())throw runtime_error("empty");
    for(U u=0;u<C;u++){low[u]+=lo[u]; high[u]+=hi[u];}
  }
  int omitted=0;
  for(U u=0;u<C;u++)omitted+=low[u]<-48||high[u]>48;
  W features[4][2726]{};
  for(U j=0;j<4;j++)for(auto [c,x,v]:t[j])
    if(low[c]>=-48 && high[c]<=48) features[j][x]+=mix(c)*W(v);
  U start[4]{};
  W initial=1;
  for(int age=0;age<4;age++){
    Set s;
    for(int tok=2;tok<=2725;tok++){
      Vector p;
      for(int j=3;j>=age;j--)p.push_back(features[j][tok]);
      s.insert(p);
    }
    start[age]=intern(s);
    initial*=s.size();
    cout<<"age "<<age+1<<" classes "<<s.size()<<'\n';
  }
  cout<<"safe contexts "<<C-omitted<<" roots "<<initial<<'\n';
  // Each prefix represented by 'copies' has a different prior output.
  map<W,W> current{{0,1}};
  W mass=initial;
  for(int j=0;j<4;j++){
    W skip=0,lost=0,work=0,remaining=1;
    for(int r=j+1;r<4;r++)remaining*=nodes[start[r]].count;
    map<W,W> next;
    for(auto [prior,copies]:current){
      W state=extend(prior,start[j]),fanout=1,volume=1;
      for(W x=state;x;x>>=16){
        fanout*=nodes[x&65535].edge.size();
        volume*=nodes[x&65535].count;
      }
      if(fanout>cap){skip+=copies*volume*remaining; continue;}
      work+=fanout;
      vector<Record> out;out.reserve(fanout);
      expand(state,{0,0,1},out);
      sort(out.begin(),out.end());
      W count=0;
      for(size_t i=0;i<out.size();i++){
        if(i && out[i].y==out[i-1].y)continue;
        next[out[i].group]+=copies;
        count+=out[i].mass;
      }
      lost+=(volume-count)*copies*remaining;
    }
    mass-=skip+lost;
    cout<<"stage "<<j+1<<" work "<<work<<" skipped "<<skip<<" collisions "<<lost
        <<" nodes "<<next.size()<<" retained "<<mass<<endl;
    current.swap(next);
  }
  if(current.size()!=1 || current[0]!=mass)throw runtime_error("witness accounting");
  cout<<"distinguishable histories at least "<<mass<<" need "<<ceil(log2(double(mass)))<<" bits\n";
}
