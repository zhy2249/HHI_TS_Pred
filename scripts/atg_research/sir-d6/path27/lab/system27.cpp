#include "step27.hpp"
namespace dwell27{
struct Code{
 int slot[384][16];
 float delta[384][80];
 float rd[2][384][16];
};
struct History{
 Step steps[24];int n=0,m=0;
 void restart(){n=m=0;}
 void push(Reference&r,int y){
  auto&v=steps[n];v.observe(r,y);n=(n+1)%24;m=min(24,m+1);
 }
 void probe(Reference&u,const Code&code,float*line,int d,int q,double price){
  const int ix=u.token&511,step=1<<((u.token>>9)&7);
  int16_t x[16],v[16];memcpy(x,&u.xx,32);auto z=u.readvec();memcpy(v,&z,32);
  double dir[16];double base=0,read[2]{};
  for(int j=0;j<16;j++){
   dir[j]=v[j];for(int k=0;k<2;k++)read[k]+=x[j]*step*code.rd[k][ix][j];
  }
  double p=prior27(q),gain=derivative(u)*sqrt(.5*price*p*(1.-p)/M_LN2);
  fill_n(line,d+3,0.f);
  for(int k=0;k<m;k++){
   auto&v=steps[(n+23-k)%24];
   for(int j=0;j<16;j++){
    double a=dir[j]*8,b=dir[j]*v.anchor[j];int ptr=code.slot[v.slot][j]+v.y*32;
    assert(ptr>=0&&ptr+16<d);
    line[ptr]+=a*gain;line[ptr+16]+=b*gain;
    int t0=16+32*v.y+j;
    base+=a*code.delta[v.slot][t0]+b*code.delta[v.slot][t0+16];
    dir[j]*=v.keep[j];
   }
  }
  line[d]=base*gain;line[d+1]=(base+read[0])*gain;line[d+2]=(base+read[1])*gain;
 }
};
void run(int K,int stride){
 const int dim=64*K;
 ifstream f("path27/work/codes"+to_string(K)+".blob",ios::binary);Code c;f.read((char*)&c,sizeof(c));assert(f&&f.peek()==EOF);
 ifstream fp("path26/work/prices.f64",ios::binary);double weights[256];fp.read((char*)weights,sizeof weights);assert(fp);
 vector<float>vec(dim+3,0.f);auto ls=files("train");int cnt=0;double st=omp_get_wtime();
 string text="i,digest,n,stride,samples\n";
 for(auto&m:ls){
  Source src(m,"train");Reference z;z.init(src);History hist;int old=-1,n=0,take=0;
  auto hash=src.visit(z,[&](Reference&r,const Event&e,const Side&s,int t,int q,int y){
   if(old!=t){old=t;hist.restart();}
   int i=n++;if(r.writing)return;
   if(ticket(i+784131,m.id)%stride==0&&derivative(r)){
    hist.probe(r,c,vec.data(),dim,q,weights[m.id]*stride/96.);
    if(fwrite(vec.data(),sizeof(float),vec.size(),stdout)!=vec.size())abort();
    take++;
   }
   if(r.permitted(y))hist.push(r,y);
  });
  text+=to_string(m.id)+","+to_string(hash)+","+to_string(n)+","+to_string(stride)+","+to_string(take)+"\n";
  if(++cnt%8==0)cerr<<K<<" "<<m.id<<" "<<omp_get_wtime()-st<<endl;
 }
 fflush(stdout);save27("system"+to_string(K),text);
}
}
int main(int argc,char**argv){
 assert(argc==3);setup();dwell27::run(stoi(argv[1]),stoi(argv[2]));
}
