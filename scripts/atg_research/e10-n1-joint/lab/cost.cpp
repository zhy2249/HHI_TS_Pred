#include "score.h"
int main(int argc,char**argv){
 validate(argc==4,"args");auto banks=loadBanks(argv[1]);vector<vector<int>> runs(4);for(auto&b:banks)runs[b.task].push_back(b.id);
 ifstream list(argv[2]);ofstream out(argv[3]);out<<setprecision(15)<<"case,task,id,n,bits,reads,peak\n";
 double price[1024];for(int i=0;i<1024;i++)price[i]=-log2(double(i&512?2*(i&511)+1:1023-2*(i&511))/1024);
 for(string k;list>>k;){
  ifstream f("work/"+k+"/n1.dat",ios::binary);validate(bool(f),"file");N1Event e{};
  vector<double> sum(banks.size());vector<long long> use(sum.size()),peak(sum.size()),n(4);
  while(f.read((char*)&e,sizeof(e))){
    int t=tag(e.code%2048);n[t]++;
    for(int j:runs[t]){
     auto&a=banks[j];int cost;int row=a.score(e,cost);
     validate(row>=0&&row<512,"range");
     if(a.kind>0&&a.kind<=3)validate(row==e.ref[a.kind-1],"R1 condition");
     use[j]+=cost;peak[j]=max(peak[j],(long long)cost);sum[j]+=price[row+512*(e.code>>11)];
    }
  }
  for(auto&b:banks)out<<k<<","<<b.task<<","<<b.id<<","<<n[b.task]<<","<<sum[b.id]<<","<<use[b.id]<<","<<peak[b.id]<<"\n";
 }
}
