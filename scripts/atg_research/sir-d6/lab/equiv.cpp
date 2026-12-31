#include "simd.hpp"
int main(){
 Instance<true>low;low.init();
 Instance<false>hi;hi.init();
 IntModel scalarL,scalarH;
 scalarL.load("work/four.q16");scalarH.load("work/shift.q16");
 ofstream f("tables/avx.csv");f<<"part,i,n,four,shift,starts,zero\n";
 for(string part:{"select","check"}){
  ifstream src("work/"+part+".txt");Meta m;long count=0;
  while(m.next(src)){
   Input v(m);Extra x(m);uint64_t d1=0,d2=0;State ref[2],s[2];int starts=0,n0=0;
   for(unsigned i=0;i<v.n;i++){
    if(!i||v[i].seq!=v[i-1].seq){starts++;for(int j=0;j<2;j++){s[j].reset();ref[j].reset();}}
    Atom event{};event.set(v[i],x[i]);int lo=low.read(s[0],event),high=hi.read(s[1],event);
    assert(lo==scalarL.row(ref[0],event)&&high==scalarH.row(ref[1],event));
    d1=d1*11400714819323198485ULL+lo;d2=d2*11400714819323198485ULL+high;
    int b=v[i].y;low.update(s[0],event,b);hi.update(s[1],event,b);
    scalarL.commit(ref[0],event,b);scalarH.commit(ref[1],event,b);assert(!memcmp(s,ref,sizeof s));
    n0+=event.pass();
   }
   assert(starts==m.frames);f<<part<<','<<m.id<<','<<v.n<<','<<d1<<','<<d2<<','<<starts<<','<<n0<<'\n';
   count+=v.n;
  }
  cout<<part<<' '<<count<<endl;
 }
}
