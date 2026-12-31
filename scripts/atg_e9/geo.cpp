#include "spatial.hpp"
struct Split {
 uint16_t attr; uint8_t left,right;
 uint16_t v;
 int16_t value;
};
static_assert(sizeof(Split)==8);
struct Ensemble{
 vector<vector<Split>> trees;
 void load(ifstream &in){
  auto number=[&](){int n=0;in.read((char*)&n,4);verify(in.good()&&n>0&&n<1000,"invalid model");return n;};
  int n=number();trees.resize(n);
  for(auto &tree:trees){
   int len=number();tree.resize(len);in.read((char*)tree.data(),8*len);
   verify(in.good()&&len<256,"model length");
   for(auto&s:tree)if(s.attr!=65535)verify(s.left<len&&s.right<len&&s.attr<482,"key");
  }
 }
 int apply(const Record&f,const More&u)const{
   int score=0;
   for(auto &tree:trees){
    const auto* p=tree.data();
    while(p->attr!=65535)p=tree.data()+((p->attr<235?f.u[p->attr]:u.u[p->attr-235])<=p->v?p->left:p->right);
    score+=p->value;
   }
   return score;
 }
};
static Ensemble forest[20];
static uint16_t lut[1025][512];
int main(int argc,char**argv){
 string dir=argv[1],dst=dir+"/"+argv[4];auto samples=split(dir,argv[2]);
 ifstream in(dir+"/"+argv[3]+".bin",ios::binary);
 for(auto &h:forest)h.load(in);
 for(int i=-512;i<=512;i++)for(int j=0;j<512;j++)
    lut[512+i][j]=min(511.,floor(512./(1.+(511.5-j)/(j+.5)*exp(-i/128.))));
 #pragma omp parallel for schedule(dynamic)
 for(int h=0;h<int(samples.size());h++){
  auto v=samples[h];
  auto block=take<Packet>(dir+"/land/"+v.key+"/nodes.bin");size_t pos=0;Map now,past;string folder=dst+"/"+v.key;fs::create_directories(folder);
  ofstream out(folder+"/audit.csv");out<<setprecision(14)<<"frame,group,n,nominal,integer\n";
  for(int i=0;i<v.count;i++){
   Picture f(v.path,v.key,i);auto ms=take<uint16_t>(keyfile(dir,v,i)+".m");
   Geo geo{}; Trace z{};size_t j=0;Out ref,a;double ideal[NUM]{},exact[NUM]{};unsigned count[NUM]{};
   for(auto x:f.events){
    if(x.ctx==65535)break;
    if(x.ctx==65534){ref.bypass(x.x);a.bypass(x.x);z.epword=2*z.epword+x.x;++z.epn;continue;}
    unsigned c=x.ctx,g=Atg82::families[c],r=x.st>>6,y=x.x,m=ms.at(j);
    while(pos<block.size()&&block[pos].frame==unsigned(i+1)&&block[pos].tick<=j)geo.enter(block[pos++],now,past);
    const auto&view=f.view[j];z.begin(view);
    More u;u.make(geo,view,g,r,m,f.sts[j]);Record rec;rec.make(c,g,r,m,f.sts[j],view,f.ev[j],z);
    const int score=forest[g].apply(rec,u);
    int step=clamp(int(round(score/64.)),-512,512);
    const unsigned q=lut[512+step][m];
    ideal[g]+=ll(m,y)-ll(q,y);exact[g]+=ref.regular(y,m,nullptr)-a.regular(y,q,nullptr);
    ++count[g];++j;z.update(c,g,r,y,view);geo.update(g,m,y,view);
   }
   while(pos<block.size()&&block[pos].frame==unsigned(i+1)){verify(block[pos].tick==j,"end tick");geo.enter(block[pos++],now,past);}
   now.assign(geo.node,geo.cur);swap(now,past);now.clear();
   finish(ref,f.events);finish(a,f.events);
   verify(j==ms.size()&&ref.buf==take<uint8_t>(keyfile(dir,v,i)+".rbsp"),"M parity");
   store(folder+"/"+to_string(i)+".rbsp",a.buf);
   for(unsigned g=0;g<NUM;g++)out<<i<<','<<names[g]<<','<<count[g]<<','<<ideal[g]<<','<<exact[g]<<'\n';
  }
  #pragma omp critical
  cout<<v.key<<" complete"<<endl;
 }
}
