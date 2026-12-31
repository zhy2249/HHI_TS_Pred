#include "observations.hpp"
int main(){
 init();ifstream f("work/list.txt");Case k;int n=0;
 ofstream log("tables/align.csv");log<<"case,variant,part,n,loads,changed\n";
 while(k.read(f)){
  for(auto&r:check)for(auto &a:r)a={};
  ofstream out("work/"+k.name+".obs",ios::binary);extract(k,out);out.close();
  for(int i=0;i<2;i++)for(int j=0;j<8;j++){
   auto a=check[i][j];
   log<<k.name<<","<<(i?"V":"S")<<","<<j<<","<<a.n<<","<<a.loads<<","<<a.changed<<'\n';
  }
  if((++n)%16==0)cerr<<n<<endl;
 }
 assert(n==64);
}
