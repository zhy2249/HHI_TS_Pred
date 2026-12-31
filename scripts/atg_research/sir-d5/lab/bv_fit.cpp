#include "bv_engine.hpp"
struct Piece{int id,pos,len,burn;};
int main(int argc,char**argv){
 assert(argc==3);setup5();
 bool direct=stoi(argv[1]);int epochs=stoi(argv[2]);assert(epochs>=1);
 string name=direct?"BV_D":"BV_A";Engine model(direct);
 vector<unique_ptr<Buffer>> pool(137);vector<vector<Piece>>bags(137);
 ifstream f("meta/bv_fit.list");
 int id,frames;string path;int nfiles=0;long events=0;
 while(f>>id>>path>>frames){
  assert(id>=0&&id<137&&!pool[id]&&path.find("bvi/")==0);
  pool[id]=make_unique<Buffer>(path);
  auto &b=*pool[id];assert(int(b.spans.size())==frames);
  madvise((void*)b.file.start,b.file.size,MADV_RANDOM);madvise((void*)b.addr.start,b.addr.size,MADV_RANDOM);
  for(auto[pos,count]:b.spans)for(int i=0;i<count;i+=96){
    int len=min(96,count-i),burn=min(24,i);
    bags[id].push_back({id,pos+i-burn,len+burn,burn});
  }
  nfiles++;events+=b.n;
 }
 assert(nfiles==102);
 ofstream stats("tables/"+name+"_fit.csv");stats<<"epoch,id,blocks,charged,history\n";
 mt19937 rng(3119);int step=0;
 cerr<<name<<" fit "<<nfiles<<" events "<<events<<endl;
 for(int epoch=1;epoch<=epochs;epoch++){
  vector<Piece> rows;
  for(int i=0;i<137;i++)if(pool[i]){
   auto&bag=bags[i];shuffle(bag.begin(),bag.end(),rng);int n=min(4800,int(bag.size())),charged=0,burn=0;
   for(int j=0;j<n;j++){rows.push_back(bag[j]);charged+=bag[j].len-bag[j].burn;burn+=bag[j].burn;}
   stats<<epoch<<','<<i<<','<<n<<','<<charged<<','<<burn<<'\n';
  }
  stats.flush();shuffle(rows.begin(),rows.end(),rng);int idx=0;
  for(auto&s:rows){
   model.data=pool[s.id].get();model.train(model.data->p+s.pos,s.len,s.burn,1.f);idx++;
   if(idx%20==0||idx==int(rows.size()))model.step(.00185f*min(1.f,.1f+step++/450.f)*powf(.73f,epoch-1));
   if(idx%50000==0)cerr<<epoch<<" "<<idx<<"/"<<rows.size()<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
  }
  auto tag=name+to_string(epoch);model.store(tag);
  int fd=open(("models/"+tag+".net").c_str(),O_RDONLY);assert(fd!=-1);int rc=fsync(fd);assert(!rc);close(fd);
  cerr<<"saved "<<tag<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
 }
}
