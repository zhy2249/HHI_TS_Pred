#include "score.h"
int main(int argc,char**argv){
 verify(argc==4,"input profiles out");
 auto models=methods(argv[2]); ifstream s(argv[1],ios::binary);
 vector<array<double,137>> est(models.size());array<int,137> used{};
 double cost[1024];
 for(int i=0;i<1024;i++)cost[i]=-log2(double(i&512?2*(i&511)+1:1023-2*(i&511))/1024.);
 unsigned char b[86];
 while(s.read((char*)b,86)){
  unsigned k=b[2],r=b[0]+((b[1]&1)<<8),y=(b[1]>>1)<<9;
  used.at(k)++;
  for(unsigned j=0;j<models.size();j++){
    const auto& m=models[j];if(!m.sets[0].empty()&&!(b[3]&4))continue;
    unsigned h=m.value(r,b+4);verify(h<512,"row");est[j][k]+=cost[h|y];
  }
 }
 ofstream out(argv[3]);out<<"method,point,n,bits\n"<<setprecision(15);
 for(unsigned j=0;j<models.size();j++)for(int k=0;k<137;k++)
  if(est[j][k]>0)out<<models[j].id<<","<<k<<","<<used[k]<<","<<est[j][k]<<"\n";
}
