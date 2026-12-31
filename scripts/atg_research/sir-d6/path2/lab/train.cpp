#include "project.hpp"
#include <omp.h>
struct Chunk{int pos,len,burn;};
int main(int argc,char**argv){
 assert(argc==2);int epochs=stoi(argv[1]);setup();
 cerr<<"H "<<H<<" F "<<F<<" N "<<D6N<<endl;
 vector<Item>v;v.reserve(3400*77*128);
 vector<Chunk>all;vector<unique_ptr<Learn>>model;
 for(int mode=0;mode<4;mode++)model.emplace_back(make_unique<Learn>(mode));
 ofstream log("path2/tables/Ptrain"+to_string(H)+".csv");log<<"epoch,id,segments,scored,prelude,skipped\n";
 double t0=omp_get_wtime();
 for(int epoch=1;epoch<=epochs;epoch++){
  v.clear();all.clear();ifstream src("work/train.txt");Meta m;int nfile=0;
  mt19937 rnd(1084+epoch);
  while(m.next(src)){
   Input z(m);Extra w(m);vector<Chunk>rows; vector<Item>items(z.n);Suffix h;
   for(int j=0;j<int(z.n);j++){h.begin(w[j].flag);items[j].init(z[j],w[j],h);h.finish(z[j],w[j]);}

   for(int a=0;a<int(z.n);){
    int end=a+1;while(end<int(z.n)&&z[end].seq==z[a].seq)end++;
    for(int i=a;i<end;i+=96){int burn=min(i-a,32);rows.push_back({i-burn,burn+min(96,end-i),burn});}
    a=end;
   }
   shuffle(rows.begin(),rows.end(),rnd);if(rows.size()>3400)rows.resize(3400);
   sort(rows.begin(),rows.end(),[](Chunk a,Chunk b){return a.pos<b.pos;});
   int hist=0,count=0,skipped=0;
   for(auto a:rows){
    all.push_back({int(v.size()),a.len,a.burn});
    for(int j=0;j<a.len;j++){
     int i=j+a.pos;
     auto&f=items[i];
     if(f.pass()){skipped++;continue;}
     if(j<a.burn)hist++;else count++;
     v.push_back(f);
    }
    auto&r=all.back();r.len=v.size()-r.pos;r.burn=0;
    for(int j=0;j<a.burn;j++){auto&e=z[a.pos+j];auto line=w[a.pos+j].line;r.burn+=!(e.role==37&&(line==4160||line==4648));}
    assert(r.burn<=r.len);
   }
   log<<epoch<<','<<m.id<<','<<rows.size()<<','<<count<<','<<hist<<','<<skipped<<'\n';nfile++;
  }
  assert(nfile==77);shuffle(all.begin(),all.end(),rnd);log.flush();
  cerr<<"epoch "<<epoch<<" "<<all.size()<<" segments "<<v.size()<<" events "<<omp_get_wtime()-t0<<endl;
  #pragma omp parallel for num_threads(2) schedule(static)
  for(int h=0;h<4;h++){
   auto&q=*model[h];int j=0;
   for(auto&seg:all){
    if(seg.len)q.train(v.data()+seg.pos,seg.len,seg.burn);
    if(++j%20==0||j==int(all.size()))q.apply(.0028f*min(1.f,.1f+q.it/400.f)*powf(.76f,epoch-1));
    if(!h&&j%90000==0)cerr<<"epoch "<<epoch<<" segments "<<j<<" time "<<omp_get_wtime()-t0<<endl;
   }
   q.store("P"+to_string(H)+"_"+to_string(h)+"_"+to_string(epoch));
  }
  cerr<<"saved "<<epoch<<" "<<omp_get_wtime()-t0<<endl;
 }
}
