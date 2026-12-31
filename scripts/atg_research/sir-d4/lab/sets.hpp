#pragma once
#include "extensions.hpp"
struct KMap{
 string name;
 vector<pair<int,int>> k[NT];
 int dot(const int *v,int t){
  int s=0;for(auto&[j,w]:k[t])s+=v[j]*w;return s;
 }
};
using Dict=map<string,KMap>;
array<Dict,10>loadmap(const string&file){
 ifstream f("models/"+file+".kernel");array<Dict,10>d;
 int id,t,n;string tag;
 while(f>>id>>tag>>t>>n){
  auto&z=d[id][tag];z.name=tag;
  for(int j=0;j<n;j++){int k,w;f>>k>>w;assert(f);z.k[t].push_back({k,w});}
 }
 return d;
}
