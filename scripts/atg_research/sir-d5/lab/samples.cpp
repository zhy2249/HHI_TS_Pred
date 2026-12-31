#include "samples.hpp"
int main(){
 init();ifstream f("work/list.txt");Case k;int n=0;
 ofstream log("tables/alignment.csv");log<<setprecision(16)<<"case,group,role,n,base,old\n";
 while(k.read(f)){
  string file="work/"+k.name+".obs";
  ofstream out(file,ios::binary);extract(k,out);out.close();
  File ss(file); long long cnt[20][37]{};double raw[20][37]{},old[20][37]{};
  while(!ss.end()){
   Record x;memcpy(&x,ss.next(sizeof x),sizeof x);int c=x.t&2047,y=x.t>>11,g=st2::family[c],role=x.task;
   cnt[g][role]++;raw[g][role]+=paid(y,x.r);old[g][role]+=paid(y,x.b);
  }
  for(int g=0;g<20;g++)for(int r=0;r<37;r++)if(cnt[g][r])log<<k.name<<','<<g<<','<<r<<','<<cnt[g][r]<<','<<raw[g][r]<<','<<old[g][r]<<'\n';
  if(++n%8==0){cerr<<n<<endl;log.flush();}
 }
 assert(n==64);
}
