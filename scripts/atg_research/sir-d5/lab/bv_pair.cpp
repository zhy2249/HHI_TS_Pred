#include "bv_engine.hpp"
#include <omp.h>
struct Piece{unsigned pos,start;int len,burn;};
struct PairSet{
 vector<Token2> tokens;
 vector<U> addresses;
 vector<Piece> inputs;
};
void drop(string path){
 int fd=open(path.c_str(),O_RDONLY);assert(fd!=-1);
 posix_fadvise(fd,0,0,POSIX_FADV_DONTNEED);close(fd);
}
void syncFile(string path){
 int fd=open(path.c_str(),O_RDONLY);assert(fd!=-1);int rc=fsync(fd);assert(!rc);close(fd);
}
void gather(PairSet&set,int epoch){
 constexpr int cap=3600;
 ifstream f("meta/bv_fit.list");
 string fn="tables/bv_fit_"+to_string(epoch)+".csv";ofstream stats(fn);
 stats<<"epoch,id,blocks,charged,history,available\n";
 mt19937 rng(3119+epoch);int id,frames;string path;std::set<int> seen;
 set.tokens.clear();set.addresses.clear();set.inputs.clear();
 int64_t n=int64_t(cap)*102*120;
 set.tokens.reserve(n);set.addresses.reserve(n*16);
 while(f>>id>>path>>frames){
  assert(id>=0&&id<137&&seen.insert(id).second&&path.find("bvi/")==0);
  {
   Buffer b(path);assert(int(b.spans.size())==frames);
   vector<Piece>bag;
   for(auto[pos,count]:b.spans)for(int i=0;i<count;i+=96){
    int len=min(96,count-i),burn=min(24,i);
    bag.push_back({unsigned(pos+i-burn),0,len+burn,burn});
   }
   shuffle(bag.begin(),bag.end(),rng);int m=min(cap,int(bag.size()));bag.resize(m);
   sort(bag.begin(),bag.end(),[](auto&a,auto&b){return a.pos<b.pos;});
   int charged=0,history=0;
   for(auto&v:bag){
    auto p=v.pos;auto e=p+v.len;unsigned used=e==unsigned(b.n)?b.addr.size:b.off[e];
    v.pos=set.tokens.size();v.start=set.addresses.size();
    set.tokens.insert(set.tokens.end(),b.p+p,b.p+e);
    set.addresses.insert(set.addresses.end(),b.addr.start+b.off[p],b.addr.start+used);
    set.inputs.push_back(v);charged+=v.len-v.burn;history+=v.burn;
   }
   stats<<epoch<<','<<id<<','<<m<<','<<charged<<','<<history<<','<<b.n<<'\n';
  }
  drop(path);drop(path.substr(0,path.size()-5)+".extra");
 }
 stats.close();syncFile(fn);assert(seen.size()==102);
 shuffle(set.inputs.begin(),set.inputs.end(),rng);
 cerr<<"packed "<<epoch<<" examples "<<set.inputs.size()<<" events incl prefix "<<set.tokens.size()<<" addresses "<<set.addresses.size()<<endl;
}
void state(Engine&m,string fn,int&steps,bool writing){
 assert(m.touched.empty());
 string h=writing?fn+".partial":fn;
 FILE*f=fopen(h.c_str(),writing?"wb":"rb");assert(f);
 auto block=[&](void*p,size_t n){size_t nr=writing?fwrite(p,1,n,f):fread(p,1,n,f);assert(nr==n);};
 block(&steps,sizeof steps);block(&m.stamp,sizeof m.stamp);
 block(m.x.data(),m.x.size()*sizeof(Parameter));block(m.recur,sizeof m.recur);
 if(!writing)assert(fgetc(f)==EOF);
 fclose(f);if(writing){syncFile(h);int rc=rename(h.c_str(),fn.c_str());assert(!rc);}
}
int main(int argc,char**argv){
 assert(argc==3);setup5();int start=stoi(argv[1]),epochs=stoi(argv[2]);
 assert(start>=0&&start<epochs&&epochs<=6);
 PairSet data;Engine a(false),b(true);int clock0[2]={};double begin=omp_get_wtime();
 if(start>0)for(int k=0;k<2;k++)state(k?b:a,"bvi/"+to_string(start)+"_"+to_string(k)+".adam",clock0[k],false);
 for(int epoch=start+1;epoch<=epochs;epoch++){
  gather(data,epoch);
  #pragma omp parallel for num_threads(2) schedule(static)
  for(int k=0;k<2;k++){
   Engine&m=k?b:a;int&step=clock0[k];int idx=0;
   for(auto&s:data.inputs){
    m.streamAd=&data.addresses[s.start];m.train(&data.tokens[s.pos],s.len,s.burn,1.f);idx++;
    if(idx%20==0||idx==int(data.inputs.size()))m.step(.00185f*min(1.f,.1f+step++/450.f)*powf(.73f,epoch-1));
    if(!k&&idx%50000==0)cerr<<epoch<<" "<<idx<<"/"<<data.inputs.size()<<" "<<omp_get_wtime()-begin<<endl;
   }
   string tag=string("BV_")+(k?"D":"A")+to_string(epoch);
   m.store(tag);syncFile("models/"+tag+".net");
   state(m,"bvi/"+to_string(epoch)+"_"+to_string(k)+".adam",step,true);
  }
  cerr<<"saved both "<<epoch<<" seconds "<<omp_get_wtime()-begin<<endl;
 }
}
