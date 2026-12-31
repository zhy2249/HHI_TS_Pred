#include "train25.hpp"
using namespace stem25;
int main(){
 setup();ifstream f("path25/work/pool.i16",ios::binary);vector<Law25>laws(28);f.read((char*)laws.data(),sizeof(Law25)*28);assert(f);
 for(string key:{"select","train"}){
  Set a;a.load(key);cerr<<key<<" built"<<endl;
  for(int id:{6,9,14,17,21}){
   for(int m=0;m<4;m++)if(!m||id==21)earn(a,laws[id],key+to_string(id)+"_"+to_string(m),m);
   cerr<<key<<" "<<id<<endl;
  }
 }
}
