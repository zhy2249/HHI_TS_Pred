#include "solve.h"
#include <chrono>
int main(int argc,char**argv){
 using namespace opt;
 if(argc!=5)return 1;
 ifstream input(argv[1],ios::binary);ofstream out(argv[2]);
 int cap=atoi(argv[3]);int limit=atoi(argv[4]);if(!input||!out)return 2;
 int index=-1;int64_t tested=0;Head u;Item source[1024];
 out<<"id,poc,w,h,q,K,unit,price,step,exact,old,post,one,cut,alloc,changed,offers,kept,peak,upper,DP,probes,win,heur1,heur2,heur3,charge,chosen\n";
 while(input.read((char*)&u,sizeof(u))){
    int n=u.w*u.h;index++;
    if(n<1||n>1024||!input.read((char*)source,n*sizeof(Item)))throw runtime_error("size");
    if(n>cap)continue;
    Scale sc(u);Cost price=llround(.57*exp2((u.q-12.)/3.)/sc.pixel);
    Block block(u,source,price);
    auto orig=block.relax(0,0,1);
    auto base=block.actual(orig.w);
    int d=block.d;
    Sol single=block.actual(block.relax(-7*d+64,0,3).w);
    auto solver=block.solve();
    // Frozen three-point guide: the three extreme role prices of a unit-amplitude event.
    Sol a=base,b=single,c=single;
    if(b.cost>a.cost)b=a;
    c=b;
    for(int l:{6,-12}){
       auto v=block.actual(block.relax(l*d+64,0,3).w);
       if(v.cost<c.cost)c=v;
    }
    // Use actual class counts of the original winner in one additional surrogate.
    int st=4,N=0,S=0,ed=0;
    for(int j=0;j<n;j++){
       int m=orig.w[j];if(m==1){S+=digit[role(st)];N++;}
       st=update(st,m);ed+=m!=solver.words[j];
    }
    int t=N?floorDiv(-d*(7*N+S)+64*N,N):-7*d+64;
    auto adjusted=block.actual(block.relax(t,0,3).w);
    if(adjusted.cost>a.cost)adjusted=a;
    assert(base.cost>=solver.cost&&c.cost>=solver.cost&&adjusted.cost>=solver.cost);
    auto& g=block.counts;
    int outn=count(solver.words.begin(),solver.words.end(),1);
    out<<index<<','<<u.p<<','<<u.w<<','<<u.h<<','<<u.q<<','<<u.nz<<','<<N<<','<<price<<','<<d<<','<<solver.cost<<','<<orig.value<<','<<base.cost<<','<<single.cost<<','<<solver.cut<<','<<g.catalog<<','<<ed<<','<<g.offers<<','<<g.kept<<','<<g.peak<<','<<g.feasible<<','<<g.cutleaf<<','<<g.relaxed<<','<<(base.cost>solver.cost)<<','<<b.cost<<','<<c.cost<<','<<adjusted.cost<<','<<outn<<','<<int(base.cost!=orig.value)<<'\n';
    tested++;
    if(limit&&tested>=limit)break;
 }
 cout<<tested<<endl;
}
