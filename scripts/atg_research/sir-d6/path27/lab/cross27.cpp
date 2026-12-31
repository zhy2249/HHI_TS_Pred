#include "step27.hpp"
namespace dwell27 {
constexpr int dim=80,capacity=24,ns=384;
constexpr int np=12;
struct Acc {double a[3][np]{};};
static double dx[np][ns][dim];
struct Ring {
 Step slot[capacity];
 int size=0,head=0;
 int keys[capacity+1],mask[ns]{};alignas(64)double vec[ns][dim]{};
 double bins[5][4]{};
 long long probes=0,simultaneous=0,cross=0,hit=0,until=0;
 int n=0;
 void arm(int j,int bit,int p,int width){
  if(!mask[j])keys[n++]=j;
  if(!(mask[j]&bit)){fill_n(vec[j]+p,width,0.);mask[j]|=bit;}
  else hit++;
 }
 inline void pay(Reference&u,int q,int y,Acc*dst,double rate){
  double beta=derivative(u),p=prior27(q),v=p*(1-p);
  if(!beta)return;
  double w=rate*v*beta*beta*.5/M_LN2,e=rate*(y-p)*beta/M_LN2;
  probes++;int ix=u.token&511;
  n=0;arm(ix,1,0,16);
  auto d=u.readvec();int16_t dr[16],x[16];memcpy(x,&u.xx,32);memcpy(dr,&d,32);
  double a[16];
  for(int j=0;j<16;j++){
   vec[ix][j]=double(x[j])*(1<<((u.token>>9)&7));a[j]=dr[j];
  }
  for(int m=0;m<size;m++){
   const Step&z=slot[(head+capacity-m-1)%capacity];
   int j=z.slot,b=16+32*z.y;int band=m?m<3?1:m<7?2:m<15?3:4:0;
   if(j==ix){simultaneous++;if(u.word.id!=z.context)cross++;}
   arm(j,2<<z.y,b,32);
   double sum=0;
   for(int l=0;l<16;l++){
    double s=a[l];vec[j][b+l]+=s*8;vec[j][b+l+16]+=s*z.anchor[l];sum+=s*s;a[l]*=z.keep[l];
   }
   bins[band][0]+=w*sum;bins[band][1]+=w*sum*(j==ix);bins[band][2]+=w*sum*(u.t==z.group);bins[band][3]+=w*sum*(z.context==u.word.id);
   until++;
  }
  double impulse[np]{},per[np]{};
  for(int j=0;j<n;j++){
   int id=keys[j],flags=mask[id];
   for(int p0=0;p0<np;p0++){
    auto x=dx[p0][id];
    auto a=vec[id];double v=0;
    for(int part=0;part<3;part++){
     if(!(flags&(1<<part)))continue;
     int pos=part==0?0:part*32-16,len=part==0?16:32;
     #pragma omp simd reduction(+:v)
     for(int c=pos;c<pos+len;c++)v+=x[c]*a[c];
    }
    impulse[p0]+=v;per[p0]+=v*v;
   }
   mask[id]=0;
  }
  for(int j=0;j<np;j++){
   dst->a[0][j]+=w*per[j];
   dst->a[1][j]+=w*impulse[j]*impulse[j];
   dst->a[2][j]+=e*impulse[j];
  }
 }
 void push(Reference&u,int y){
  auto&z=slot[head];z.observe(u,y);auto v=u.apply(y);
  for(int i=0;i<16;i++)assert(z.check(u,i)==v.h[i]);
  head=(head+1)%capacity;size=min(capacity,size+1);
 }
};
void collect(const string&part,int stride){
 auto list=files(part);vector<string>output(list.size());double init=omp_get_wtime();
 auto bank=make_unique<Acc[]>(list.size());
 double weights[256];ifstream fin("path26/work/prices.f64",ios::binary);fin.read((char*)weights,sizeof weights);assert(fin);
 #pragma omp parallel for num_threads(2) schedule(static,1)
 for(int i=0;i<int(list.size());i++){
  auto&m=list[i];Source src(m,part);Reference p;p.init(src);Ring r;long long n=0,count=0;
  double scale=part=="train"?weights[m.id]*stride/96.:100.*stride/m.bits;
  assert(scale>0);
  int frame=0;
  auto h=src.visit(p,[&](Reference&u,const Event&e,const Side&s,int f,int q,int y){
   if(f!=frame){r.head=r.size=0;frame=f;}
   auto t=n++;
   if(u.writing)return;
   if(ticket(t+784131,m.id)%stride==0)r.pay(u,q,y,bank.get()+i,scale);
   if(u.permitted(y)){r.push(u,y);count++;}
  });
  assert(n==src.x.n&&p.j==src.x.n);
  ostringstream text;text<<setprecision(17);
  for(int j=0;j<np;j++)text<<m.id<<','<<h<<','<<r.probes<<','<<j<<','<<bank[i].a[0][j]<<','<<bank[i].a[1][j]<<','<<bank[i].a[2][j]<<'\n';
  output[i]=text.str();
  if(!(i%6))cerr<<part<<" "<<m.id<<" "<<omp_get_wtime()-init<<endl;
 }
 string s="i,digest,samples,j,separated,whole,slope\n";
 for(auto&v:output)s+=v;save27("cross_"+part,s);
}
}
int main(){ifstream f("path27/work/compare.f64",ios::binary);f.read((char*)dwell27::dx,sizeof dwell27::dx);assert(f&&f.peek()==EOF);setup();dwell27::collect("select",96);dwell27::collect("train",160);}
