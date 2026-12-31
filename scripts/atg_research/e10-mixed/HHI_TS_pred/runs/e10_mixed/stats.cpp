#include "hooks.h"
#include <fstream>
#include <sstream>
#include <iostream>
#include <map>
#include <cstddef>
#include <string>
#include <vector>
#include <cmath>
#include <cassert>
using namespace std;
using mixlab::Trial;
struct Stats{
 double base=0,pred=0,grad=0,hess=0;
 uint64_t n=0;
 void insert(const Trial&t){
   double p=(t.predicted+.5)/512.,q=(t.raw+.5)/512.;
   double d=log(p/(1-p))-log(q/(1-q));
   n++;base-=log2(t.y?q:1-q);pred-=log2(t.y?p:1-p);
   grad+=d*(t.y-q);hess+=d*d*q*(1-q);
 }
};
int main(int argc,char**argv){
 string name=argv[1];ifstream input(name+".lst");
 map<string,Stats> status;
 string cfg,tag,fn,k;
 while(input>>cfg>>tag>>k>>fn){
    ifstream f(fn,ios::binary); Trial t{}; assert(f.good());
    Stats all;
    while(f.read((char*)&t,offsetof(Trial,code))){
        assert(t.g<20 && t.y<2 && t.n<=42 && t.ctx<1362 && t.predicted<512 && t.raw<512);
        assert(f.read((char*)t.code,t.n));
        for(int b=0;b<t.n;b++)assert(t.code[b]<64);
        all.insert(t);
        string p=cfg+" "+tag;
        auto add=[&](string key){status[key].insert(t);};
        add(p+" g "+to_string(t.g));
        add(p+" id "+to_string(t.flag[1]));
        add(p+" within "+to_string(t.flag[3]));
        add(p+" delay "+to_string(t.flag[0]));
        add(p+" quality "+to_string(int(t.flag[4])-64));
        add(p+" gl "+to_string(10*t.g+t.flag[1]));
    }
    assert(f.eof());
    cout<<k<<" "<<all.n<<" "<<(all.pred-all.base)<<"\n";
 }
 ofstream os(name+".stats");
 for(auto& v:status){
   auto& x=v.second;
   os<<v.first<<" "<<x.n<<" "<<x.base<<" "<<x.pred-x.base<<" "<<(x.hess>0?x.grad/x.hess:0)<<"\n";
 }
}
