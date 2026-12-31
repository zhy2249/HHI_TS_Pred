#include "step27.hpp"
namespace dwell27 {
constexpr int modes=2;
struct Record {
 int16_t slot,step,branch,t;
 int16_t f[16],d[16],a[16],u[16],tap[16];
 double truth,slope;
 void capture(Reference&r,int y,int q){
  slot=r.token&511;step=1<<((r.token>>9)&7);branch=r.permitted(y)?y:-1;t=r.t;
  auto v=r.readvec();memcpy(f,&r.xx,32);memcpy(d,&v,32);
  truth=(y-prior27(q))/M_LN2;slope=derivative(r);
  if(branch<0)return;
  Step z;z.observe(r,y);
  int act=r.role==37?0:r.amount;int drive=addr14::rd(355*(act+4*r.stage),9);
  for(int j=0;j<16;j++){
   a[j]=lrintf(z.keep[j]*256);u[j]=lrintf(z.anchor[j]*256);
   tap[j]=abs(drive)<128?int(nibble(r.net.matrix[0][z.group*2+y],j))-8:0;
  }
 }
};
struct Aggregate{
 double rhs[modes][384][80]{};
 double squares[modes][384][80]{};
 double sums[modes][49][2]{};
};
void backward(const vector<Record>&v,double w,Aggregate&all){
 for(int mode=0;mode<modes;mode++){
  double r[16]{};
  for(int i=int(v.size());i-->0;){
   const auto&e=v[i];double*score=all.rhs[mode][e.slot],*power=all.squares[mode][e.slot];
   double future=0;
   if(e.branch>=0){
    int b=16+32*e.branch;
    for(int j=0;j<16;j++){
     double prev=r[j],g=e.a[j]/256.,a=prev*8,bias=prev*e.u[j]/256.;
     score[b+j]+=w*a;score[b+16+j]+=w*bias;
     power[b+j]+=w*a*a;power[b+16+j]+=w*bias*bias;
     if(mode)future+=prev*(1.-g)*(355./64.)*e.tap[j]*(16./M_LN2);
     r[j]=prev*g;
    }
   }
   double z=e.slope*(e.truth+future);
   all.sums[mode][e.t][0]+=w*z*z;all.sums[mode][e.t][1]+=w*e.slope*e.slope*e.truth*e.truth;
   for(int j=0;j<16;j++){
    double term=e.step*double(e.f[j])*z;
    score[j]+=w*term;power[j]+=w*term*term;
    r[j]+=e.d[j]*z;
    assert(isfinite(r[j])&&abs(r[j])<1.e6);
   }
  }
 }
}
void run(){
 double weights[256];ifstream fin("path26/work/prices.f64",ios::binary);fin.read((char*)weights,sizeof weights);assert(fin);
 auto list=files("train");vector<string>out(list.size());
 double t=omp_get_wtime();auto agg=make_unique<Aggregate[]>(2);
 #pragma omp parallel for num_threads(2)schedule(static,1)
 for(int i=0;i<list.size();i++){
  auto&m=list[i];Source d(m,"train");Reference z;z.init(d);int prev=-1,peak=0;
  vector<Record> bag;int n=0,updates=0;double weight=weights[m.id]/96.;assert(weight>0);
  auto end=[&](){
   if(!bag.empty()){
    peak=max(peak,int(bag.size()));
    backward(bag,weight,agg[omp_get_thread_num()]);
    bag.clear();
   }
  };
  auto h=d.visit(z,[&](Reference&u,const Event&e,const Side&s,int f,int q,int y){
   if(f!=prev){end();prev=f;}
   if(u.writing)return;
   bag.emplace_back().capture(u,y,q);n++;updates+=u.permitted(y);
  });end();assert(z.j==d.x.n);
  ostringstream o;o<<m.id<<','<<h<<','<<n<<','<<updates<<','<<peak<<'\n';out[i]=o.str();
  if(i%8==0)cerr<<m.id<<" "<<omp_get_wtime()-t<<endl;
 }
 for(int k=0;k<modes;k++){
  for(int j=0;j<384;j++)for(int l=0;l<80;l++){
   agg[0].rhs[k][j][l]+=agg[1].rhs[k][j][l];agg[0].squares[k][j][l]+=agg[1].squares[k][j][l];
  }
  for(int j=0;j<49;j++)for(int l=0;l<2;l++)agg[0].sums[k][j][l]+=agg[1].sums[k][j][l];
 }
 p5::save5("path27/work/true.f64",agg.get(),sizeof(Aggregate));
 string s="i,digest,active,writes,peak\n";for(auto&r:out)s+=r;save27("adjoint",s);
}
}
int main(){setup();dwell27::run();}
