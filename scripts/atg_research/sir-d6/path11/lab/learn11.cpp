#include "teacher11.hpp"
#include <omp.h>
string checkpoint10(int index,int epoch){
 return "path11/work/teacher/opt"+to_string(H)+"_"+to_string(index)+"_"+to_string(epoch)+".state";
}
void persist10(Learn&q,int k,int epoch,bool writing){
 string name=checkpoint10(k,epoch),tmp=name+".part";
 FILE*f=fopen((writing?tmp:name).c_str(),writing?"wb":"rb");assert(f);
 auto bytes=[&](void*d,size_t n){size_t r=writing?fwrite(d,1,n,f):fread(d,1,n,f);assert(n==r);};
 int header[6]={10,H,k,epoch,Extended,0};bytes(header,sizeof header);
 assert(header[0]==10&&header[1]==H&&header[2]==k&&header[3]==epoch&&header[4]==Extended);
 bytes(&q.it,sizeof q.it);
 for(auto*set:{&q.x,&q.vel,&q.root})bytes(set->data(),set->size()*sizeof(Vec));
 bytes(q.step.data(),q.step.size()*sizeof(int));assert(q.touched.empty());
 if(writing){assert(!fflush(f));assert(!fsync(fileno(f)));}else{assert(fgetc(f)==EOF);}
 assert(!fclose(f));
 if(writing){assert(!rename(tmp.c_str(),name.c_str()));int fd=open("path11/work/teacher",O_RDONLY|O_DIRECTORY);assert(fd>=0&&fsync(fd)==0&&!close(fd));}
}
struct Chunk{int pos,len,burn;};
int main(int argc,char**argv){
 assert(argc==5);int resume=stoi(argv[4]);int first=stoi(argv[2]),last=stoi(argv[3]);int epochs=stoi(argv[1]);setup();
 cerr<<"H "<<H<<" F "<<F<<" N "<<D6N<<endl;
 vector<NodeEvent>v;v.reserve(3400*77*128);
 vector<Chunk>all;vector<unique_ptr<Learn>>model;
 for(int mode=0;mode<8;mode++)model.emplace_back(make_unique<Learn>(mode));
 if(resume)for(int k=first;k<last;k++)persist10(*model[k],k,resume,false);
 ofstream log("path11/tables/Strain"+to_string(H)+"_"+to_string(first)+"_"+to_string(resume)+".csv");log<<"epoch,id,segments,scored,prelude,skipped\n";
 double t0=omp_get_wtime();
 for(int epoch=resume+1;epoch<=epochs;epoch++){
  v.clear();all.clear();observed.resize(1);ifstream src("work/train.txt");Meta m;int nfile=0;
  mt19937 rnd(1084+epoch);
  while(m.next(src)){
   vector<float>shadow(m.n+m.ep);
   {
    ifstream ff("path11/work/"+to_string(m.id)+".rec",ios::binary);assert(ff);
    struct H{uint16_t q,b;int8_t local,adj,path,edge;};static_assert(sizeof(H)==8);
    vector<H>buf(65536);for(size_t off=0;off<shadow.size();){
     size_t n=min(shadow.size()-off,buf.size());ff.read((char*)buf.data(),n*sizeof(H));assert(ff);
     for(size_t p=0;p<n;p++){
      auto&u=buf[p];shadow[off+p]=prior[u.q]-float(u.local)*(float(M_LN2)/16.f);
      // s = logit of deployed response less logit of frozen single-vector row
     }
     off+=n;
    }
    assert(ff.peek()==EOF);
   }
   Input z(m);Extra w(m);vector<uint32_t>pos;node5::hintList(m,observed,pos);vector<Chunk>rows;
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
     NodeEvent f{};f.source(z[i],w[i],&z[i],&w[i],i);f.where=pos[i];
     f.residual=clamp(shadow[i]-prior[f.r],-1.5f,1.5f);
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
  for(int h=first;h<last;h++){
   auto&q=*model[h];int j=0;
   for(auto&seg:all){
    if(seg.len)q.train(v.data()+seg.pos,seg.len,seg.burn);
    if(++j%20==0||j==int(all.size()))q.apply(.0028f*min(1.f,.1f+q.it/400.f)*powf(.76f,epoch-1));
    if(h==first&&j%90000==0)cerr<<"epoch "<<epoch<<" segments "<<j<<" time "<<omp_get_wtime()-t0<<endl;
   }
   q.store("C"+to_string(H)+"_"+to_string(h)+"_"+to_string(epoch));
  }
  for(int k=first;k<last;k++)persist10(*model[k],k,epoch,true);
  cerr<<"saved "<<epoch<<" "<<omp_get_wtime()-t0<<endl;
 }
}
