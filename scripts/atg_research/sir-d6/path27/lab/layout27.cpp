#include "joined26.hpp"
#include "joined27.hpp"
#include <iostream>
#include <fstream>
using namespace std;
template<int K,int Bits>void measure(string label){
 using T=joined27::Engine<K,Bits>;T obj;obj.load18("path27/work/"+label+".bin",".");
 auto&data=obj.net;
 ifstream b("path27/work/"+label+".bin",ios::binary|ios::ate);
 assert(size_t(b.tellg())==sizeof(data));
 auto old=sizeof(joined26::Engine<384,false>);
 cout<<label<<','<<sizeof(T)<<','<<old<<','<<int(sizeof(T))-int(old)<<','<<sizeof(data)<<','<<sizeof(data)-4624-8880<<','<<sizeof(data.records[0])<<'\n';
}
int main(){
 cout<<"label,object,parent,delta,bank,cells,record\n";
 measure<16,4>("Twin27");measure<16,3>("Cell27");measure<32,4>("Joint27");measure<32,3>("Pair27");
}
