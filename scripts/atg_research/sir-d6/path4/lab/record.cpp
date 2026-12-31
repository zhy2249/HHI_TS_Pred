#include "base4.hpp"
struct Stat {
 int n=0,ones=0,first=0,turn=0,skip=0,level=0,mix=0;
 double curr=0,host=0,now=0;
};
int main(int argc,char**argv){
 setup();assert(argc==2);string part=argv[1];auto tasks=files(part);vector<string>out(tasks.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int it=0;it<int(tasks.size());it++){
  const auto&m=tasks[it];Input z(m);Extra s(m);Online<false> net;net.load("path3/work");
  vector<uint16_t>pr(z.n);Stat stat[58]{};uint64_t hash=0;int first=0,maxxy=0,count=0;
  for(int i=0;i<int(z.n);i++){
   auto&e=z[i];auto&a=s[i];
   if(!i||e.seq!=z[i-1].seq)net.reset();
   int q=net.query(e,a);net.commit(e.y);pr[i]=q;hash=hash*11400714819323198485ULL+q;
   int r=target4(e,a);assert(r>=0&&r<58);
   auto&g=stat[r];g.n++;g.ones+=e.y;g.first+=e.seq==0;g.turn+=q!=(e.role==37?512:e.r);
   g.curr+=price[e.role==37?512:e.u][e.y];g.host+=price[e.role==37?512:e.r][e.y];g.now+=price[q][e.y];
   if(a.flag&8){first=1;count++;}
   if(r<8){
    auto*t=a.val;assert(t[12]==r);maxxy=max(maxxy,max<int>(t[2],t[3]));
    bool parent=i&&phase4(z[i-1],s[i-1])>=0&&phase4(z[i-1],s[i-1])+1==r&&z[i-1].y&&t[2]==s[i-1].val[2]&&t[3]==s[i-1].val[3]&&!(a.flag&8);
    g.skip+=!parent;g.level+=first;first=0;
    if(!parent)assert(r<=1);
    if(r==1)g.mix+=(t[13]==0)==(!parent);
   }
  }
  ofstream f(recfile(m.id),ios::binary);f.write((char*)pr.data(),2*z.n);f.close();assert(f);
  ostringstream w;w<<setprecision(16);
  for(int r=0;r<58;r++){
   auto&g=stat[r];w<<m.id<<','<<r<<','<<g.n<<','<<g.ones<<','<<g.first<<','<<g.turn<<','<<g.skip<<','<<g.level<<','<<g.mix<<','<<g.curr<<','<<g.host<<','<<g.now<<','<<hash<<','<<maxxy<<','<<count<<'\n';
  }
  out[it]=w.str();
 }
 writeLines("record_"+part,"i,role,n,ones,intra,change,starts,tu_first,bad,cur,host,now,digest,xy,tus",out);
}
