#include "joined24.hpp"
#include "joined26.hpp"
#include <iostream>
#include <fstream>
using namespace std;
using namespace joined26;
template<int K,bool Direct>void measure(string label){
 using T=Engine<K,Direct>;T obj;obj.load18("path26/work/"+label+".bin",".");
 auto&data=obj.net;
 ifstream b("path26/work/"+label+".bin",ios::binary|ios::ate);
 assert(size_t(b.tellg())==sizeof(data));
 auto old=sizeof(joined24::Engine<18>);
 cout<<label<<','<<sizeof(T)<<','<<old<<','<<int(sizeof(T))-int(old)<<','<<sizeof(data)<<','<<sizeof(Dictionary<K,Direct>)<<'\n';
}
int main(){
 cout<<"label,object,parent,delta,bank,input\n";
 measure<256,1>("Byte26");measure<384,0>("Wide26");measure<320,0>("Mid26");measure<256,0>("Slim26");
}
