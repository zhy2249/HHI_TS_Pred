#include "extra.hpp"
struct Model {
 double pos=1,neg=1,zero=2,charge=0,ideal=0;uint64_t runs=0;int n=0;
 double update(double value){
  double z=pos+neg+zero;
  assert(z>0&&isfinite(z)&&abs(value)<=.5);
  double k=(pos-neg)/z;double x=1+value*k;
  double p1=pos*(1+value),p2=neg*(1-value);
  double scale=(p1+p2+zero);
  assert(abs(scale/z-x)<1.e-13);
  double g=log2(x);charge+=g;ideal+=log2(scale/z);
  double h=4/scale;pos=p1*h;neg=p2*h;zero*=h;n++;return g;
 }
 void clear(){runs+=n>0;n=0;pos=neg=1;zero=2;}
};
struct System {
 int scope; double strength;int count=0;
 Model joint,alone[3],flip;
 double gain[3]{},anti[3]{},err2=0;
 System(int s,double d):scope(s),strength(d){}
 void end(){joint.clear();flip.clear();for(auto&v:alone)v.clear();count=0;}
 void step(int k,double x){
  if(scope>0&&count==scope)end();
  double v=strength*x;
  gain[k]+=joint.update(v);alone[k].update(v);anti[k]+=flip.update(k==2?-v:v);
  err2+=x*x;count++;
 }
 void output(ostream&o,int id){
  end();assert(abs(joint.charge-joint.ideal)<.0001);
  assert(joint.charge>=-double(joint.runs)-.001);
  o<<id<<','<<scope<<','<<strength<<','<<joint.runs<<','<<joint.charge<<','<<flip.charge<<','<<alone[0].charge+alone[1].charge+alone[2].charge;
  for(int k=0;k<3;k++)o<<','<<gain[k]<<','<<alone[k].charge<<','<<anti[k];
  o<<'\n';
 }
};
int main(int argc,char**argv){
 assert(argc==2);string part=argv[1];assert(part=="train"||part=="select");
 ifstream list("work/"+part+".txt");Meta m;
 ofstream summary("tables/aligned_"+part+".csv"),population("tables/aligned_count_"+part+".csv");
 summary<<setprecision(15)<<"i,span,scale,segments,joint,negative,solo,skip_j,skip_s,skip_f,cbf_j,cbf_s,cbf_f,coef_j,coef_s,coef_f\n";
 population<<"i,frames,starts,root_flags,skip,cbf,coef,paired,raw_gain,eligible_cost,total_cost\n"<<setprecision(15);
 int nr=0;
 while(m.next(list)){
  Input f(m);Extra side(m);vector<System>systems;
  for(int d:{-2,-3})for(double s:{.5,.125,.03125})systems.emplace_back(d,s);
  int seq=-1,roots=0,flags=0,seen[3]{},gt=0,reg=0;bool pr=false;
  double cost=0,raw=0,eligible=0;bool pending=false;
  for(int i=0;i<int(f.n);i++){
   auto&e=f[i];assert(e.role<=37&&e.r<512&&e.u<512&&e.y<2&&e.c<=1362);
   bool open=seq!=e.seq;bool v=rootObserved(e);
   if(open){assert(seq+1==e.seq);seq=e.seq;pr=false;assert(!pending);}
   bool boundary=v&&!pr;pr=v;roots+=boundary;flags+=v&&e.role==0;
   for(auto&sys:systems)if(open||(side[i].flag&(sys.scope==-2?1:3)))sys.end();
   if(e.role<37)reg++;
   double prior=p0(e),b=e.role==37?.5:(e.u+.5)/512;
   double eventCost=-log2(e.y?prior:1-prior);
   cost+=eventCost;raw+=-log2(e.y?b:1-b);
   if(pending){assert(e.role==13);pending=false;eligible+=eventCost;continue;}
   int k=type(e);if(k<0)continue;
   eligible+=eventCost;double x=err(e);seen[k]++;
   if(k==0)x=-x;
   if(k==2){
    if(e.y){
     assert(i+1<int(f.n)&&f[i+1].role==13&&f[i+1].seq==seq);
     x+=err(f[i+1]);gt++;pending=true;
    }
    x*=.5;
   }
   for(auto&sys:systems)sys.step(k,x);
  }
  assert(seq+1==m.frames&&!pending&&reg==m.n);
  for(auto&sys:systems)sys.output(summary,m.id);
  population<<m.id<<','<<seq+1<<','<<roots<<','<<flags<<','<<seen[0]<<','<<seen[1]<<','<<seen[2]<<','<<gt<<','<<raw-cost<<','<<eligible<<','<<cost<<'\n';
  if(++nr%10==0)cerr<<nr<<" files"<<endl;
 }
 cerr<<"done "<<nr<<" files"<<endl;
}
