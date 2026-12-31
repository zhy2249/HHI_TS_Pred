#include "ma_solver.inc"
#include "E10Probability.h"
#include <chrono>
using namespace cabacmodel;
using namespace std;
int main(int argc,char**argv){
 require(argc==4,"group list dest");unsigned g=stoi(argv[1]);string dest=argv[3];
 Settings cfg;cfg.group=g;cfg.passes=6;cfg.integerPasses=1;cfg.ridge=2.;cfg.smooth=180.;
 const Layout layout(g);const Scores zero=neutralWeights(g);fill_n(keep,tables(g),63u);
 ifstream ls(argv[2]);unsigned first,n,kept;double w;string path;
 struct Shard {string file;unsigned n,kept;double weight;};
 map<unsigned,vector<Shard>> parts;
 while(ls>>first>>n>>kept>>w>>path)parts[first].push_back({path,n,kept,w});
 require(ls.eof()&&!parts.empty(),"empty manifest");
 Scores final=zero;
 ofstream detail(dest+".csv");
 detail<<"first,tables,events,sample,loss_neutral,loss_fit\n";
 unsigned seen=0;
 for(const auto&[j,jobs]:parts){
  Load data(layout,zero);unsigned long long pop=0;
  for(auto&item:jobs){
    ifstream f(item.file,ios::binary);
    require(bool(f),"missing input");pop+=item.n;
    data.weight=item.weight*item.n/item.kept;
    for(unsigned i=0;i<item.kept;i++){
      uint16_t word=0;f.read((char*)&word,2);
      Bin b{};b.raw=word&511;b.truth=(word>>9)&1;b.size=word>>10;
      require(b.size>0&&b.size<=32&&j+b.size<=tables(g),"unsupported");
      for(unsigned k=0;k<b.size;++k){
        int a=f.get();if(a<0||a>63)throw runtime_error("bad address");
        b.hits[k].index=(j+k)*64+a;b.hits[k].scale=layout.scale[j+k];
        b.bias-=b.hits[k].scale*zero[b.hits[k].index];
      }
      data.regular(b);
    }
    require(f.peek()==EOF,"trailing data");
  }
  ColdSolver model(cfg,layout,data);
  auto loss=[&](){
    double v=0;
    for(auto&row:data.family[j].samples){
      double p=1./(1.+model.odds[row.raw]*exp(-row.sum));
      v-=row.weight*log2(row.y?p:1-p);
    }
    return v;
  };
  double init=loss();
  for(unsigned i=0;i<cfg.passes;i++)model.sweep(i,false);
  model.project();model.sweep(cfg.passes,true);auto scores=model.rounded();
  unsigned count=data.family[j].addresses.size();double out=loss();
  for(const auto&seg:layout.segments)if(seg.first>=j&&seg.first<j+count)require(seg.first+strlen(seg.steps)<=j+count,"offset crosses family");
  for(unsigned i=j;i<j+count;i++){
   require(data.owner[i]==int(j),"bad owners");
   copy_n(scores.data()+i*64,64,final.data()+i*64);seen++;
  }
  detail<<j<<','<<count<<','<<pop<<','<<data.bins<<','<<setprecision(15)<<init<<','<<out<<endl;
  cerr<<time(nullptr)<<" G"<<g<<" first "<<j<<" seen "<<seen<<" sampled "<<data.bins<<endl;
 }
 Model z;z.weights(g)=final;
 ofstream f(dest);f<<z.serialize();f.close();require(bool(f),"output");
 auto back=Model::read(dest);require(back.weights(g)==final,"roundtrip");
 cout<<g<<" "<<seen<<" "<<hexId(z.fingerprint(g))<<"\n";
}
