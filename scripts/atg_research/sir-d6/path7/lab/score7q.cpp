#include "pool7.hpp"
using namespace path7;
struct Fees7{
 double save=0;int n=0,touched=0,clamp=0;int64_t mov=0;
};
int main(){
 setup();Pool7 proj;auto v=files("select");auto heads=get7<Head7>("path7/work/out7q.s8",Types);
 auto shifts=get7<U>("path7/work/out7q.u8",Types*Tasks);vector<string>chunks(v.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<int(v.size());i++){
  auto&m=v[i];Source s(m);vector<Code7>memo(s.v.size());int x[V][2*K];
  int8_t d[Tasks][Types];Fees7 fee[Types][Tasks]{};
  for(int j=0;j<int(s.v.size());j++){
   if(!s.v[j].w)continue;
   proj.visit(s,j,memo,x);
   for(unsigned k=s.offset[j];k<s.offset[j+1];k++){
    int t=s.flat[k].t;
    for(int n=0;n<Types;n++){
     const int*b=x[n/24];auto&a=heads[n].v[t];
     int z=0;for(int r=0;r<2*K;r++)z+=b[r]*a[r];
     int ix=fix3::roundi(z,shifts[n*Tasks+t]);
     if(abs(ix)>48)fee[n][t].clamp+=s.flat[k].n;
     d[t][n]=int8_t(clamp(ix,-48,48));
    }
   }
   for(unsigned k=s.v[j].at;k<s.end(j);k++){
    auto&e=s.data[k];auto*row=table0[e.r];double p=price[e.r][e.y];
    for(int n=0;n<Types;n++){
     auto&f=fee[n][e.tag];f.n++;
     int z=d[e.tag][n];
     if(z){
      int q=row[z+48];f.save+=p-price[q][e.y];f.touched+=q!=e.r;f.mov+=abs(z);
     }
    }
   }
   proj.publish(s,j,memo);
  }
  ostringstream b;b<<setprecision(16);
  for(int n=0;n<Types;n++)for(int t=0;t<Tasks;t++){
   auto&u=fee[n][t];b<<m.id<<','<<n<<','<<t<<','<<u.n<<','<<u.touched<<','<<u.clamp<<','<<u.mov<<','<<u.save<<'\n';
  }
  chunks[i]=b.str();if(i%4==0)cerr<<i<<' '<<omp_get_wtime()<<'\n';
 }
 ofstream out("path7/tables/joint_rawq.csv");out<<"i,model,task,n,touched,clipped,ticks,saved\n";for(auto&v0:chunks)out<<v0;
}
