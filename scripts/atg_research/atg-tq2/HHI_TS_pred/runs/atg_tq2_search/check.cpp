#include "boundary.h"
#include <iostream>
using namespace boundary;
int main(){
  long long total=0,branches=0;
  for(int d: {2,3,4,5,7,8,11,16,24,31,32,48,64,96,127,128,129,144,180,248,256,512,1023,1820,4096}){
    for(int n=1;n<=9;++n){
      auto a=domain(d);auto b=minimalCatalog(d,n);
      assert(includes(a.begin(),a.end(),b.begin(),b.end()));
      for(int i=0;i<(1<<n);++i)for(int first=0;first<=1;first++){
        if(first&&(i&1))continue;
        vector<int> seq(n);for(int j=0;j<n;j++)seq[j]=j==0&&first?2:(i>>j)&1;
        auto z=project(d,seq);int c=-1e7;for(int j=0;j<n;j++)c=max(c,mark(seq[j],d,z[j]));
        assert(binary_search(b.begin(),b.end(),c));
        assert(accepted(d,seq,z,c));
        int cnt=0;for(auto t:b){
            if(t>c+128||t<c-128)continue;
            vector<int> acc;
            auto dfs=[&](auto&&self,int pos,int phase,int B)->void{
              if(pos==n){
                  ++branches;
                  if(phase&&B>=-64&&B<=63){assert(acc==z&&t==c);cnt++;}
                  return;
              }
              Pair p[2];int nopt=choices(d,seq[pos],t,phase,p);
              for(int k=0;k<nopt;k++){
                acc.push_back(p[k].z);self(self,pos+1,p[k].b,B+credit(seq[pos],d,p[k].z));acc.pop_back();
              }
            };
            dfs(dfs,0,0,0);
        }
        assert(cnt==1);++total;
      }
    }
  }
  cout<<"placements "<<total<<" enumerated leaves "<<branches<<endl;
}
