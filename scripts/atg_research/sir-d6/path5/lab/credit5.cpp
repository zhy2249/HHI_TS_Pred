#include "intgate.hpp"
using namespace node5;
using namespace p5;
struct Raw{unsigned v,lps;};
#include "writer.inc"
struct Fees{
 unsigned n=0,changed=0;
 long double l[5]{},c[5]{};
};
int main(int argc,char**argv){
 assert(argc==2);
 string root=argv[1];setup();ifstream in("work/check.txt");
 assert(in);vector<Meta>ms;Meta m;while(m.next(in))ms.push_back(m);
 assert(ms.size()==44);vector<string>rows(ms.size()),audits(ms.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(size_t l=0;l<ms.size();l++){
   auto&m=ms[l];Input x(m);Extra w(m);
   string sub=root+"/path5/work/ctc/";ostringstream a;a<<setw(3)<<setfill('0')<<m.id;
   auto pos=readnode(sub+a.str()+"/node/node.data");
   a4x::Walker<false> prev;Node<false,2> big;Node<true,2> small;
   prev.load(root+"/path3/work");big.strength=small.strength=3;
   big.load(root+"/path5/work");small.load(root+"/path5/work");
   double ordered[5]{};long double control[5]{};uint64_t dig[5]{},bits[5]{};int records=0,entries=0,frames=0,level=0,active=0,repeat=0;
   Fees z[2][38]{};Out writer[5];
   for(size_t i=0;i<x.n;i++){
    auto&e=x[i];auto&s=w[i];
    if(s.flag&32){
     prev.reset();big.reset();small.reset();
     frames++;
    }
    if(records<int(pos.size())&&pos[records].at==i){
     auto&p=pos[records++];big.begin(p);small.begin(p);entries+=bool(p.w);
    }
    repeat+=big.hist.ongoing;
    int q[]={e.role==37?512:e.u,e.role==37?512:e.r,prev.query(e,s),big.query(e,s),small.query(e,s)};
    int y=e.y;bool close=i+1==x.n||x[i+1].seq!=e.seq;
    auto&b=z[e.seq==0?0:1][e.role];b.n++;b.changed+=q[2]!=q[3];
    active+=!big.word.pass();
    level+=!big.word.pass()&&big.word.kind==0;
    for(int j=0;j<5;j++){
     dig[j]=dig[j]*11400714819323198485ULL+q[j];
     b.l[j]+=price[q[j]][y];ordered[j]+=price[q[j]][y];control[j]+=price[q[j]][y];
     if(q[j]==512){writer[j].bypass(y);b.c[j]+=1;}
     else b.c[j]+=writer[j].regular(y,q[j],nullptr);
     if(close){writer[j].finish();bits[j]+=8*writer[j].buf.size();writer[j]=Out{};}
    }
    prev.commit(y);big.commit(y);small.commit(y);
   }
   assert(frames==m.frames&&records==int(pos.size()));
   ostringstream cost,aud;cost<<setprecision(20);aud<<setprecision(16);
   for(int j=0;j<5;j++)aud<<m.id<<','<<j<<','<<x.n<<','<<frames<<','<<records<<','<<entries<<','<<active<<','<<repeat<<','<<level<<','<<dig[j]<<','<<bits[j]<<','<<ordered[j]<<','<<control[j]<<'\n';
   for(int a0=0;a0<2;a0++)for(int r=0;r<38;r++){
    auto&b=z[a0][r];cost<<m.id<<','<<a0<<','<<r<<','<<b.n<<','<<b.changed;
    for(int j=0;j<5;j++){cost<<','<<b.l[j]<<','<<b.c[j];}cost<<'\n';
   }
   rows[l]=cost.str();audits[l]=aud.str();
 }
 for(int n=0;n<2;n++){
  ofstream a(root+"/path5/tables/"+(n?string("confirm"):string("cost"))+".csv");
  a<<(n?"cid,model,n,frames,nodes,valid,active,repeat,structural,order,payload,ordered,wide\n":"cid,after,role,n,changed,Current,rangeCurrent,567,range567,P128,rangeP128,C8,rangeC8,C4,rangeC4\n");
  for(auto&v:n?audits:rows)a<<v;
  a.close();assert(a);
 }
}
