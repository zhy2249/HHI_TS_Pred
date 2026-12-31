#pragma once
#include "observed.hpp"
#include "Atg85.h"
#include <map>
#include <set>
#include <unordered_map>
using namespace exp85;
#include "writer.inc"
struct Pre:States{
  pair<uint16_t,uint16_t> getState()const{return {slow[0],slow[1]};}
  pair<uint16_t,uint16_t> getStateUsed()const{return {used[0],used[1]};}
  uint8_t getWinSizes()const{return rate;}
  uint8_t getAdaptRateWeight()const{return weight;}
};
struct EP {uint16_t site,step,rice,word,width,phase,plane,bit;};
static_assert(sizeof(EP)==16 && sizeof(View)==88);
struct Input {string tag,key;int count;string path;};
inline vector<Input> split(const string&dir,const string&list){
 vector<Input> inputs;set<string> tags;istringstream ss(list);string label;
 while(getline(ss,label,','))tags.insert(label);
 ifstream src(dir+"/cases.txt"); Input v;
 while(src>>v.tag>>v.key>>v.count>>v.path)if(tags.count(v.tag)||list=="all")inputs.push_back(v);
 verify(!inputs.empty(),"missing samples");return inputs;
}
inline vector<EP> epData(string prefix){
 if(!fs::file_size(prefix+".ep"))return {};
 return take<EP>(prefix+".ep");
}
inline string keyfile(const string&dir,const Input&v,int i){
 return dir+"/rows/"+v.key+"/"+to_string(i);
}
inline void finish(Out &out,const vector<Raw>&events){
 verify(!events.empty() && events.back().x==1 && events.back().ctx==65535,"need a single terminated substream");
 out.finish();
}

