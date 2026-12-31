// Only aggregate diagnostic moments. No fitted parameter crosses into the reader.
#include "probe.hpp"
#include "model.hpp"
#include <iomanip>
#include <sstream>
#include <map>
using namespace std;
using namespace e8;
template<class T>vector<T> loadF(const string& p){
  ifstream f(p,ios::binary|ios::ate);if(!f||f.tellg()<=0||size_t(f.tellg())%sizeof(T))throw runtime_error(p);
  vector<T>x(size_t(f.tellg())/sizeof(T));f.seekg(0);f.read((char*)x.data(),x.size()*sizeof(T));return x;
}
int main(int argc,char**argv){
 if(argc!=2)throw runtime_error("frontier run");
 string root=argv[1],dest=root+"/diagnostics";core.read(root+"/base.tbl");
 Policy probe;probe.read(root+"/e8.tbl");
 ofstream tab(dest+"/menu.csv");
 tab<<"role,case,group,branch,total,anchor,bias,price\n"<<setprecision(14);
 ifstream cases(root+"/hold.txt");string role,name;int n;
 while(cases>>role>>name>>n){
   using Counts=array<array<array<unsigned,2>,512>,3>;
   map<pair<int,int>,Counts> cells;
   for(int k=0;k<n;k++){
     string base=root+"/data/"+name+"/"+to_string(k);
     auto src=loadF<Raw>(base+".ev");
     auto states=loadF<View>(base+".view");
     Path path{};int j=0;
     ofstream qs(base+".priors",ios::binary);
     for(const auto& x:src){
       if(x.ctx==65535)break;
       if(x.ctx==65534){path.ep(x.x);continue;}
       unsigned c=x.ctx,g=family(c),r=x.st>>6;
       int d=path.adjust(c);
       auto& a=states.at(j++);
       Features f(path,c,r,a,d); int branch=0;
       if(!probe.group[g].empty()){
         auto &z=probe.group[g][0].rows[0];
         if(z.feat>=0)branch=(f.f[z.feat]>z.val);
       }
       auto& b=cells[{g,branch}];
       b[0][r][x.x]++;
       b[1][core.row(r,d)][x.x]++;
       uint16_t q[2]={uint16_t(core.row(r,d)),uint16_t(probe.eval(c,r,d,f))};
       b[2][q[1]][x.x]++;
       qs.write(reinterpret_cast<const char*>(q),sizeof(q));
       path.push(c,r,a,x.x);
     }
   }
   for(auto& [z,v]:cells){
     for(int h=0;h<3;h++)for(int a=-16;a<=16;a++){
       unsigned N=0;double cost=0.;
       for(int r=0;r<512;r++)for(int y=0;y<2;y++){
          cost+=v[h][r][y]*core.ll[core.row(r,a)][y];
          N+=v[h][r][y];
       }
       tab<<role<<","<<name<<","<<GNAME[z.first]<<","<<z.second<<","<<N<<","<<h<<","<<a<<","<<cost<<"\n";
     }
   }
 }
}
