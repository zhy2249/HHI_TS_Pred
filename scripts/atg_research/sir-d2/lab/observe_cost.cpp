#include "project.hpp"
int main(){
 base0();int ident[20][32][6];
 ifstream f("meta/pred.txt");
 for(int g=0;g<20;g++)for(int j=0;j<width[g];j++)for(int&u:ident[g][j])f>>u;
 assert(f);int errors=0;
 ofstream out("tables/counts.csv"),bad("tables/conflict.csv");
 out<<"set,group,case_id,task,pattern,count\n";bad<<"set,group,case_id,index,position\n";
 for(char typ:{'b','v'})for(int g=0;g<20;g++)if(g!=12){
  File data("work/"+string(1,typ)+to_string(g)+".data");int w=width[g],len=4+w;
  vector<array<int,4>> watched;
  for(int j=0;j<w;j++)for(int b=0;b<6;b++){
   for(int k=0;k<=j;k++)for(int z=0;z<6;z++)if(ident[g][j][b]==ident[g][k][z]&&(j!=k||b>z))watched.push_back({j,b,k,z});
  }
  auto a=parts(typ,g);set<int>failed;
  for(auto r:a){
   map<pair<int,unsigned>,long long>d;
   auto*p=data.next(size_t(r.n)*len);
   for(int i=0;i<r.n;i++){
    Cost s(p+i*len);assert(verify0(s,g));
    d[{s.t,groupkey(s,g)}]++;
    for(auto u:watched){
     int x=s.a[u[0]],y=s.a[u[2]];
     if(x<64&&y<64&&((x>>u[1])^(y>>u[3]))&1){
      int z=ident[g][u[0]][u[1]];
      if(failed.insert(z).second)bad<<typ<<','<<g<<','<<r.id<<','<<z<<','<<u[0]<<'\n';errors++;
     }
    }
   }
   for(auto [k,n]:d)out<<typ<<','<<g<<','<<r.id<<','<<k.first<<','<<k.second<<','<<n<<'\n';
  }
  assert(data.end());
 }
 cerr<<"differences "<<errors<<endl;return errors>0;
}
