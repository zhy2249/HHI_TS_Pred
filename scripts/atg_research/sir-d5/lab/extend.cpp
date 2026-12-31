#include "context.hpp"
int main(int argc,char**argv){
 setup5();assert(argc==5);string name=argv[1];int omit=stoi(argv[2]);int passes=stoi(argv[3]);int cap=stoi(argv[4]);
 Engine engine;mt19937 rng(3119);vector<unique_ptr<Buffer>>buf(64);
 struct Span{int i,offset,len,b;float w;};
 vector<Span>rows0;
 for(auto&s:panel)if(s.title<4&&s.title!=omit){
  buf[s.id]=make_unique<Buffer>("work/"+s.key+".rich");
  for(auto [pos,n]:buf[s.id]->spans){
   for(int j=0;j<n;j+=96){
    int len=min(n-j,96),b=min(j,24);
    float w=clamp(powf(1.e6f/s.bits,.27f),.5f,1.8f);
    rows0.push_back(Span{s.id,pos+j-b,len+b,b,w});
   }
  }
 }
 cerr<<name<<" "<<rows0.size()<<" segments"<<endl;
 int t=0;
 for(int epoch=1;epoch<=passes;epoch++){
  shuffle(rows0.begin(),rows0.end(),rng);int idx=0;
  auto n=cap?min(int(rows0.size()),cap):int(rows0.size());
  for(auto&s:rows0){
   engine.data=buf[s.i].get();engine.train(buf[s.i]->p+s.offset,s.len,s.b,s.w);
   idx++;
   if(idx%20==0||idx==n)engine.step(.00185f*min(1.f,.1f+t++/450.f)*powf(.68f,float(epoch-1)));
   if(idx%50000==0)cerr<<epoch<<" "<<idx<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
   if(idx==n)break;
  }
  engine.store(name+to_string(epoch));cerr<<"saved "<<name<<epoch<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
 }
}
