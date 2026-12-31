#include "profile.hpp"
int main(int argc,char**argv){
 req(argc==5,"input list data output");
 auto p=parseModel(argv[2]);auto old=loadBanks("metadata/legacy.list");
 ifstream f(argv[3]);ofstream out(argv[4]);out<<"case,config,dev,source,task,part,n,bits,reads,peak\n"<<setprecision(15);
 double price[1024]; for(int i=0;i<1024;i++)price[i]=-log2(double(i&512?2*(i&511)+1:1023-2*(i&511))/1024);
 for(string k;f>>k;){
   int dev,ra,n,id;f>>dev>>ra>>n>>id;
   ifstream g(string(argv[1])+"/"+k+"/n1.dat",ios::binary);req(bool(g),"data missing");
   vector<Wire>v(n);req(bool(g.read((char*)v.data(),sizeof(Wire)*n)),"events truncated");
   for(auto&m:p){
    array<double,4>a{};array<int,4>events{},hits{},peak{};
    for(auto&e:v){
     int r,t=task(e.code&2047);if(m.bank!=(t!=0))continue;
     int row=m.score(e,t,old,r);
     req(row>=0&&row<512,"invalid probability");
     events[t]++;a[t]+=price[row+((e.code>>11)*512)];hits[t]+=r;peak[t]=max(peak[t],r);
    }
    for(int t=0;t<4;t++)if(events[t])out<<k<<","<<(ra?"RA":"LB")<<","<<dev<<","<<id<<","<<t<<","<<m.label<<","<<events[t]<<","<<a[t]<<","<<hits[t]<<","<<peak[t]<<"\n";
   }
 }
}
