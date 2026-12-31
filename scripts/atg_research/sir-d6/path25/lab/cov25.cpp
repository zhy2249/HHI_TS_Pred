#include "field25.hpp"
namespace span25{
struct Frame{
 vector<Sample> data[8];int count=0;
};
struct Acc{
 double rhs[3][N]{},scale[4]{};
};
void collect(const string&part,int stride){
 auto meta=files(part);
 vector<Frame>frames(meta.size());vector<string>msg(meta.size());double init=omp_get_wtime();
 #pragma omp parallel for schedule(dynamic)num_threads(2)
 for(int i=0;i<int(meta.size());i++){
  auto&m=meta[i];Source d(m,part);Full z;z.init(d);Stream r;Entry word;
  bool take=false;int paths=0;
  auto h=d.visit(z,[&](Full&u,const Event&e,const Side&s,int f,int q,int y){
   if(!r.capture(e,s,u.amount,f))return;
   if(r.expected==r.row.start){
    take=ticket(paths++,m.id)%stride==0;word.capture(u);
   }
   if(take){
    Sample v;Ctl c;c.describe(word,e,r.row,s,u);
    memcpy(v.x,r.row.x,sizeof v.x);memcpy(v.f,c.x,sizeof v.f);
    double p=(q+.5)/512,a=prior[q]-prior[e.u];assert(q<512);
    v.w=p*(1-p);v.l=a;v.err=y-p;v.diff=prior[e.r]-prior[e.u];
    frames[i].data[r.expected].push_back(v);frames[i].count++;
   }
   r.post(y);
  });
  ostringstream w;w<<m.id<<','<<h<<','<<paths<<','<<stride<<','<<frames[i].count<<'\n';msg[i]=w.str();
  if(i%12==0)cerr<<"sample "<<m.id<<' '<<omp_get_wtime()-init<<endl;
 }
 string s="i,digest,paths,stride,drawn\n";for(auto&v:msg)s+=v;store25("sample_cov_"+part,s);
 cerr<<"begin coverage "<<omp_get_wtime()-init<<endl;
 auto rhs=make_unique<Acc[]>(8);
 for(int stage=0;stage<8;stage++){
  vector<Sample>cur;size_t k=0;
  for(auto&v:frames)k+=v.data[stage].size();cur.reserve(k);
  for(auto&v:frames){auto&data=v.data[stage];cur.insert(cur.end(),data.begin(),data.end());vector<Sample>().swap(data);}
  auto&b=rhs[stage];for(const auto&v:cur){
   b.scale[0]+=v.w*v.l*v.l;b.scale[1]+=v.err*v.l;b.scale[2]+=v.w;b.scale[3]++;
   for(int j=0;j<64;j++){
    int p=j*32+v.x[j];b.rhs[0][p]+=v.l*v.w;b.rhs[1][p]+=v.err;b.rhs[2][p]+=v.diff*v.w;
   }
   for(int i=0;i<Controls;i++){
    int p=64*32+i;b.rhs[0][p]+=v.l*v.w*v.f[i];b.rhs[1][p]+=v.err*v.f[i];b.rhs[2][p]+=v.diff*v.w*v.f[i];
   }
  }
  auto m=make_unique<double[]>(N*N);
  #pragma omp parallel for schedule(dynamic,1)num_threads(2)
  for(int i=0;i<=NF;i++){
   if(i==NF){
    for(const auto&v:cur){
     for(int j=0;j<Controls;j++){
      auto*row=m.get()+(i*32+j)*N+NF*32;double z=v.f[j]*v.w;
      #pragma omp simd
      for(int r=0;r<Controls;r++)row[r]+=v.f[r]*z;
     }
    }
    continue;
   }
   constexpr int B=2048;
   auto row=make_unique<float[]>(32*N);
   for(size_t x=0;x<k;x+=B){
    size_t last=min(k,x+B);
    for(size_t j=x;j<last;j++){
     const auto&v=cur[j];auto*p=row.get()+v.x[i]*N;
     for(int b=i;b<64;b++)p[b*32+v.x[b]]+=v.w;
     #pragma omp simd
     for(int r=0;r<Controls;r++)p[64*32+r]+=v.w*v.f[r];
    }
    for(int j=0;j<32;j++){
     auto*q=m.get()+(i*32+j)*N;auto*p=row.get()+j*N;
     #pragma omp simd
     for(int l=i*32;l<N;l++){q[l]+=p[l];p[l]=0;}
    }
   }
  }
  vector<double>b1;b1.reserve(N*(N+1)/2);
  for(int j=0;j<N;j++)b1.insert(b1.end(),m.get()+N*j+j,m.get()+(j+1)*N);
  p5::save5("path25/work/"+part+to_string(stage)+".upper",b1.data(),b1.size()*8);
  cerr<<part<<" coverage "<<stage<<" "<<k<<" "<<omp_get_wtime()-init<<endl;
 }
 p5::save5("path25/work/"+part+".rhs",rhs.get(),sizeof(Acc)*8);
}
}
int main(int argc,char**argv){setup();assert(argc==3);span25::collect(argv[1],stoi(argv[2]));}
