#include "trace.h"
#include "E101/Family.h"
int main(int argc,char**argv){
 verify(argc==3,"root and cohorts");
 string root=argv[1];auto cases=pick(root,argv[2]);
 cout<<"key,frame,g,header,low,high\n";
 for(auto&c:cases)for(int i=0;i<c.n;i++){
    Trace tr(root,c,i);int a[20][3]{};
    for(unsigned j=0;j<tr.events.size();j++){
      auto &x=tr.events[j];if(x.c>=1362)continue;
      int q=tr.metadata(j).size[0];a[e101::families[x.c]][q?(q<=94?1:2):0]++;
    }
    for(int g=0;g<20;g++)cout<<c.key<<','<<i<<','<<g<<','<<a[g][0]<<','<<a[g][1]<<','<<a[g][2]<<'\n';
 }
}

