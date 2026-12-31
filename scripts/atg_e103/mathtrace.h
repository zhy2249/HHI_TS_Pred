#pragma once
#include "E101/Observation.h"
#include <vector>
#include <array>
#include <string>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <filesystem>
#include <sstream>
#include <cmath>
#include <set>
#include <iomanip>
#include <numeric>
using namespace std;
namespace fs=std::filesystem;
inline void verify(bool flag,string msg){if(!flag)throw runtime_error(msg);}
using e101::Point;
using e101::Region;
struct Job{string sc,key;int n;string input;};
inline vector<Job> pick(string root,string tags){
   ifstream f(root+"/files.txt");istringstream ss(tags);string word;set<string> ids;
   while(getline(ss,word,','))ids.insert(word);
   vector<Job> inputs;Job job;
   while(f>>job.sc>>job.key>>job.n>>job.input)if(ids.count(job.sc))inputs.push_back(job);
   verify(!inputs.empty(),"empirical cohort");return inputs;
}
template<class T>inline vector<T> readall(string file){
 ifstream f(file,ios::binary|ios::ate);if(!f||f.tellg()<=0||size_t(f.tellg())%sizeof(T))throw runtime_error("cannot read "+file);
 vector<T> out(size_t(f.tellg())/sizeof(T));f.seekg(0);f.read((char*)out.data(),out.size()*sizeof(T));if(!f)throw runtime_error("short file "+file);
 return out;
}
struct Raw{unsigned v=0,lps=0;};
inline unsigned split103(unsigned R,unsigned row,int policy){
  const unsigned s=std::min(row,511u-row);
  if(policy==0)return 1+((R*s)>>9);
  if(policy==1)return std::max(1u,(R*(2*s+1)+512u)>>10);
  if(policy==2)return std::max(1u,(R*(2*s+1)+256u)>>10);
  if(policy==3)return std::max(1u,(R*(2*s+1)+768u)>>10);
  if(policy==4)return 1+((R*(s+1))>>9);
  if(policy==5)return std::max(1u,(R*s+256u)>>9);
  return 1+((R*s)>>9);
}
#include "mathwrite.inc"
template<class Op>inline void ep(const Point&v,Op visit){
   unsigned bits=(unsigned(v.fast)<<16)|v.r;
   verify(v.step>=1&&v.step<=32,"EP length");
   for(int i=v.step-1;i>=0;i--)visit((bits>>i)&1u);
}
struct Trace{
 vector<Point> events;
 vector<e101::Node> nodes;
 size_t at=0;
 e101::Region region{};
 Trace(string base):events(readall<Point>(base+".events")),nodes(readall<e101::Node>(base+".nodes")){}
 Trace(string r,const Job&v,int i):Trace(r+"/trace/"+v.key+"/"+to_string(i)){}
 const Region&metadata(unsigned j){
    while(at<nodes.size()&&nodes[at].index<=j){region=nodes[at].data;++at;}
    return region;
 }
};




