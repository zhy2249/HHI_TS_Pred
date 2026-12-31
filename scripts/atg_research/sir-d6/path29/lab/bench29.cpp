#include "joint29.hpp"
namespace pull29 {
struct Case{
 string title;Model model;Value table;All net;
 template<class R>void get(string f,R&x){ifstream in(dir+f,ios::binary);in.read((char*)&x,sizeof x);assert(in&&in.peek()==EOF);}
 void init(string name){
  title=name;model=lite;table=base;net.init();
  if(title!="Lite28"){
   get(title+".model",model);get(title+".values",table);get(title+".f32",net);
  }
  Model ref;Value test;net.pack(ref,test);assert(!memcmp(&ref,&model,sizeof model)&&!memcmp(&test,&table,sizeof table));
 }
};
void run(vector<Case>&alts,string output){
 auto ls=files("select");double t=omp_get_wtime();vector<string>report(ls.size());
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int i=0;i<ls.size();i++){
  auto&m=ls[i];::Input x(m);run16::Tape data;data.load(".",m,x,"path16/work/keys/"+pad(m.id));ostringstream out;out<<setprecision(15);
  for(auto&b:alts){
   step28::Chain<8,true> state;auto h=_mm256_setzero_ps();int last=-1;long long first=0;double continuous=0;Measure w;
   for(int j=0;j<x.n;j++){
    auto&e=x[j];if(e.seq!=last){
     if(last>=0){w.flush();if(last==0)first=w.total;}
     state.reset();h=_mm256_setzero_ps();assert(int(e.seq)==last+1);last=e.seq;
    }
    if(e.role==37){w.post(512,e.y,!last,true);continuous+=1;continue;}
    int g=st2::family[e.c];auto&u=maps[4*g+prior16::task(g,e.role)];int s=0,c=0;float sf=0,cf=0;
    auto*a=(prior16::obtain[g]?data.data->extra:data.data->kept).v.data()+data.offset[j];
    for(int r=0;r<u.n;r++){
     int q=a[r];if(q==255)continue;
     int k=u.idx[r];int v=u.add[r]+u.mul[r]*b.table.w[k][q];s+=v;c+=u.sign[r]*v;
     float z=u.add[r]+u.mul[r]*b.net.w[k][q&desc[k].mask];sf+=z;cf+=u.sign[r]*z;
    }
    s=clamp(s,-192,192);c=clamp(c,-192,192);sf=clamp(sf,-192.f,192.f)/64;cf=clamp(cf,-192.f,192.f)/64;
    auto&slot=b.model.get(e.c);unsigned row=state.predict(slot,e.u,s,c,e.extra.quality,e.lw,e.lh,e.depth);state.apply(slot,e.y,s);
    w.post(row,e.y,!last,false);
    auto&v=b.net.vec[lite.slot[e.c]];
    auto obs=_mm256_setr_ps(1,sf,cf,float((e.u>>1)-128)/64,(int(e.extra.quality)-32)/64.f,(int(e.lw)+e.lh-8)/8.f,(int(e.lw)-e.lh)/8.f,(int(e.depth)-3)/4.f);
    float l=prior[e.u]+sf*float(M_LN2)+sum8(muladd(v.v,obs,_mm256_mul_ps(_mm256_load_ps(v.r),h)));
    continuous+=std::log1p(std::exp((e.y?-1.:1.)*double(l)))/M_LN2;
    auto add=muladd(v.k,_mm256_set1_ps(sf),_mm256_load_ps(v.b[e.y]));
    h=_mm256_max_ps(_mm256_set1_ps(-24),_mm256_min_ps(_mm256_set1_ps(24),muladd(v.a,h,add)));
   }
   w.flush();if(last==0)first=w.total;assert(last+1==m.frames);
   out<<m.id<<','<<b.title<<','<<w.digest<<','<<w.total<<','<<first<<','<<w.cost<<','<<continuous<<'\n';
  }
  report[i]=out.str();if(i%4==0)cerr<<i<<" "<<omp_get_wtime()-t<<endl;
 }
 string res="i,name,digest,payload,first,nominal,continuum\n";for(auto&r:report)res+=r;
 p5::save5("path29/tables/"+output+".csv",res.data(),res.size());
}
}
int main(int argc,char**argv){
 using namespace pull29;
 setup();load();vector<Case>cases(argc-1);cases[0].init("Lite28");
 for(int i=2;i<argc;i++)cases[i-1].init(argv[i]);
 run(cases,argv[1]);
}
