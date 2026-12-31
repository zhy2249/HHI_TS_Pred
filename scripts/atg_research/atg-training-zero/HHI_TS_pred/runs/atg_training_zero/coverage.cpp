#include "Trace.h"
#include <iostream>
#include <cmath>
#include <algorithm>
using namespace cabacmodel;
struct Count:Visitor {
 std::vector<uint64_t> n;
 uint64_t total=0;
 explicit Count(unsigned g):n(64*tables(g)){}
 void start() override {}
 void nonterminal() override {}
 void align() override {}
 void finish(uint64_t,unsigned) override {}
 void regular(const Bin& b) override {
    for(unsigned j=0;j<b.size;++j)n[b.hits[j].index]++;
    total+=b.size;
 }
};
int main(int argc,char**argv){
 unsigned g=unsigned(std::stoi(argv[1]));
 Count a(g),b(g);
 for(unsigned i=0;i<2;++i){
    auto plan=manifest(std::string(i?"B":"A")+argv[1]+".tsv",g);
    for(const auto&s:plan)if(s.split=="train") visit(s,g,i?b:a);
 }
 for(auto const&s:manifest(std::string("held")+argv[1]+".tsv",g)){
    Count test(g);visit(s,g,test);
    for(unsigned j=0;j<3;++j){
        uint64_t all=j==0?a.total:j==1?b.total:a.total+b.total;
        uint64_t seen=0,off=0,cold=0,lt100=0;double tv=0;
        for(unsigned k=0;k<a.n.size();++k){
            uint64_t cnt=j==0?a.n[k]:j==1?b.n[k]:a.n[k]+b.n[k];
            if(cnt)seen++;else off+=test.n[k];
            if(cnt<16)cold+=test.n[k];
            if(cnt<100)lt100+=test.n[k];
            tv+=std::abs(double(test.n[k])/test.total-double(cnt)/all)*0.5;
        }
        std::cout<<g<<','<<(j==0?"A":j==1?"B":"AB")<<','<<s.label<<','<<all<<','<<seen<<','<<a.n.size()<<','<<test.total<<','<<off<<','<<cold<<','<<lt100<<','<<tv<<'\n';
    }
 }
}
