#include "label28.hpp"
#include "affine28.hpp"
namespace quick28{
struct AR{Trans data[Slots*2];};
struct Head {
 int16_t weight[Slots][32];
 inline int predict(int g,const State28<16>&h,const Input&x,int u,bool coarse)const{
  Design d;d.set(h,x);int score=64*x.x[1];
  #pragma omp simd reduction(+:score)
  for(int j=0;j<32;j++)score+=int(weight[g][j])*d.z[j];
  score=clamp(score,-96*256,96*256);
  int nearest=(score+128)>>8;
  int a=unit24::interval(u,nearest);
  return coarse?a:forecast11::project11(a,score-256*nearest);
 }
};
void run(){
 auto ar=make_unique<AR[]>(8);vector<Head>heads(71);
 uint16_t slot[1362];ifstream file("path24/work/Joint24.bin",ios::binary);file.seekg(6400);file.read((char*)slot,sizeof slot);assert(file);for(auto&v:slot)v&=511;
 auto load=[](const string&name,void*x,size_t size){ifstream f("path28/work/"+name,ios::binary);f.read((char*)x,size);assert(f&&f.peek()==EOF);};
 load("evolution.i16",ar.get(),8*sizeof(AR));load("heads.i16",heads.data(),heads.size()*sizeof(Head));
 vector<tuple<int,int,bool>>plan{{-3,0,false},{-2,0,false},{-1,0,false},{-1,0,true}};
 for(int id:{0,1,5,14,19,23,26,27,28,29,30,32,33,34,37,41,46,50,55,59,62,63,64,65,66,68,69,70}){
  int key=(id+1)/9;
  plan.emplace_back(id,key,false);
  if(id==19||id==27||id==28||id==64||id==68)plan.emplace_back(id,key,true);
 }
 auto ls=files("select");vector<string>out(ls.size());double start=omp_get_wtime();
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int i=0;i<int(ls.size());i++){
  auto&m=ls[i];Source d(m,"select");ostringstream text;text<<setprecision(17);
  for(auto [id,key,coarse]:plan){
   State28<16>h{};int frame=-1;Measure w;
   for(size_t j=0;j<d.x.n;j++){
    const auto&e=d.x[j];
    if(frame!=e.seq){
     if(frame!=-1)w.flush();
     h={};frame=e.seq;
    }
    bool ep=e.role==37;
    if(ep){w.post(512,e.y,frame==0,true);continue;}
    int q=e.u,g=slot[e.c],s=d.score[j];
    Input x;
    if(id==-2)q=e.r;
    else if(id==-1){
     if(coarse)q=prior16::predict(e.u,s);
     else{
      int score=s*64,nearest=(score+128)>>8;
      int a=unit24::interval(e.u,nearest);
      q=forecast11::project11(a,score-256*nearest);
     }
    }else if(id>=0){
     x.set(e.u,s,d.signedSum[j],e.extra.quality,e.lw,e.lh,e.depth,e.phase,e.mode,e.plane,e.skip,e.merge);
     q=heads[id].predict(g,h,x,e.u,coarse);
    }
    w.post(q,e.y,frame==0,false);
    if(key){
     auto&t=ar[key].data[2*g+e.y];
     if(key>=4)t.advance<4>(h,x.x);else t.advance<1>(h,x.x);
    }
   }
   w.flush();assert(frame==m.frames-1);
   text<<m.id<<','<<id<<','<<key<<','<<coarse<<','<<w.total<<','<<w.cost<<','<<w.first<<','<<w.digest<<'\n';
  }
  out[i]=text.str();if(i%4==0)cerr<<m.id<<" "<<omp_get_wtime()-start<<endl;
 }
 string s="i,id,ar,coarse,payload,cost,first,digest\n";for(auto&v:out)s+=v;send28("pilot",s);
}
}
int main(){setup();quick28::run();}
