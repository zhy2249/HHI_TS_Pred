// Q2 shared-address induction, used only on BVI-DVC screening sources.
#include <bits/stdc++.h>
using namespace std;
using Dir=array<int,4>;
static void require(bool a){if(!a)throw runtime_error("Q2 data");}
static int u16(const uint8_t *p){return int(p[0])+256*int(p[1]);}
struct Event{int task,flag;double w0,logit,y;};
struct Block{string name;int dev,ra;int cnt[4],kept[4];double weight;};
struct Cell{double g=0,h=0;};
constexpr int levels=32;
int main(int argc,char**argv){
 require(argc==10);
 string folder=argv[1];int id=stoi(argv[2]),offs=stoi(argv[3])+8,V=stoi(argv[4]),every=stoi(argv[5]),trees=stoi(argv[6]),mode=stoi(argv[7]);double L=stod(argv[8]);ofstream out(argv[9]);
 ifstream in("metadata/bvi"+to_string(id)+".list");int row=offs+2*V;
 vector<Block>cases;double mass[2]={},overall=0;
 for(Block a;in>>a.name>>a.dev>>a.ra;){
  int n=0;for(int i=0;i<4;i++){in>>a.cnt[i]>>a.kept[i];n+=a.cnt[i];}
  if(a.dev||!n)continue;
  a.weight=clamp(sqrt(120000./n),.4,2.5);
  cases.push_back(a);mass[a.ra]+=n*a.weight;overall+=n;
 }
 require(cases.size()>=80);vector<Event>z;vector<vector<uint16_t>>raw(V);
 mt19937 rg(7219+id*101+mode*203);
 for(auto&a:cases){
  ifstream f(folder+"/"+a.name+"/g"+to_string(id)+".dat",ios::binary);
  vector<uint8_t>d(row*accumulate(a.kept,a.kept+4,0));require(bool(f.read((char*)d.data(),d.size())));
  for(size_t j=0;j<d.size();j+=row){
   if(rg()%every)continue;
   auto p=d.data()+j;int t=p[6];double pr=(2.*u16(p+2)+1)/1024;
   double s=a.weight*overall/(2*mass[a.ra])*a.cnt[t]/a.kept[t];
   if(mode==3&&t>1)s*=1.6;
   z.push_back({t,int(p[7]),s,log(pr/(1-pr)),double(u16(p)>>11)});
   for(int k=0;k<V;k++)raw[k].push_back(u16(p+offs+2*k));
  }
 }
 size_t n=z.size();require(n>50000);
 cerr<<n<<" subsample; "<<V<<" features; "<<trees<<" proposals"<<endl;
 vector<vector<int>>edges(V);vector<vector<uint8_t>>col(V);
 for(int i=0;i<V;i++){
  auto t=raw[i];sort(t.begin(),t.end());set<int>u;
  for(int j=1;j<=24;j++)u.insert(t[(n*j)/25]);
  for(int j:{3,10,25,975,990,997})u.insert(t[(n*j)/1000]);
  u.insert(t.front());u.erase(t.back());auto&e=edges[i];e.assign(u.begin(),u.end());
  require(e.size()<levels);col[i].resize(n);
  vector<unsigned>lookup(65536);for(size_t k=0;k<lookup.size();k++)lookup[k]=int(lower_bound(e.begin(),e.end(),int(k))-e.begin());
  for(size_t k=0;k<n;k++)col[i][k]=lookup[raw[i][k]];
  vector<uint16_t>().swap(raw[i]);
 }
 vector<Dir>dirs;
 for(int i=0;i<625;i++){
  int v=i,first=0,d=0,lo=2,hi=-2;Dir m{};
  for(auto&t:m){t=v%5-2;v/=5;lo=min(lo,t);hi=max(hi,t);d=gcd(abs(t),d);if(!first&&t)first=t;}
  if(first<0||d!=1)continue;
  if(mode==1&&(lo!=1||hi!=1))continue;
  if(mode==2&&(m[0]!=m[1]||m[2]!=m[3]))continue;
  dirs.push_back(m);
 }
 vector<double>g(n),h(n),y(n);
 vector<uint8_t>idx(n);
 auto score=[](double x,double y){return x*x/y;};
 for(int step=0;step<trees;step++){
  fill(idx.begin(),idx.end(),0);Cell head[4]{};
  for(size_t i=0;i<n;i++){
   double p=1/(1+exp(-(z[i].logit+y[i])));double w=z[i].w0;
   if(id==2&&step>=6&&mode!=2&&bool(z[i].flag&2))w=0;
   g[i]=w*(z[i].y-p);h[i]=w*p*(1-p);
   head[z[i].task].g+=g[i];head[z[i].task].h+=h[i];
  }
  Dir best{};int a0=-1,t0=-1;double max0=-1;
  for(int j=0;j<V;j++){
   Cell hist[levels][4]{},cl[4]{};
   for(size_t i=0;i<n;i++){auto&a=hist[col[j][i]][z[i].task];a.g+=g[i];a.h+=h[i];}
   for(int k=0;k<int(edges[j].size());k++){
    for(int u=0;u<4;u++){cl[u].g+=hist[k][u].g;cl[u].h+=hist[k][u].h;}
    for(auto &m:dirs){
     double x=0,v=0,X=0,H=0,S=0;
     for(int u=0;u<4;u++){int d=m[u],s=d*d;x+=d*cl[u].g;v+=s*cl[u].h;X+=d*head[u].g;H+=s*head[u].h;S+=s;}
     double k0=score(x,v+L*S/4)+score(X-x,H-v+L*S/4);
     if(k0>max0){max0=k0;best=m;a0=j;t0=k;}
    }
   }
  }
  require(a0>=0);double scale=L*inner_product(best.begin(),best.end(),best.begin(),0.)/4;
  vector<pair<int,int>>tree{{a0,t0}};
  for(size_t i=0;i<n;i++){int k=best[z[i].task];g[i]*=k;h[i]*=k*k;idx[i]=col[a0][i]<=t0;}
  for(int depth=1;depth<6;depth++){
   Cell node[32]{};int dim=1<<depth;
   for(size_t i=0;i<n;i++){node[idx[i]].g+=g[i];node[idx[i]].h+=h[i];}
   int a=-1,b=-1;double bestgain=-1;
   for(int j=0;j<V;j++){
    if(edges[j].empty())continue;
    Cell hist[levels][32]{},cl[32]{};
    for(size_t i=0;i<n;i++){auto&s=hist[col[j][i]][idx[i]];s.g+=g[i];s.h+=h[i];}
    for(int k=0;k<int(edges[j].size());k++){
     bool used=find(tree.begin(),tree.end(),make_pair(j,k))!=tree.end();
     double gain=0;
     for(int u=0;u<dim;u++){
      auto&l=cl[u];l.g+=hist[k][u].g;l.h+=hist[k][u].h;
      gain+=score(l.g,l.h+scale)+score(node[u].g-l.g,node[u].h-l.h+scale);
     }
     if(!used&&gain>bestgain){bestgain=gain;a=j;b=k;}
    }
   }
   require(a>=0);tree.emplace_back(a,b);
   for(size_t i=0;i<n;i++)idx[i]|=uint8_t((col[a][i]<=b)<<depth);
  }
  Cell cells[64]{};
  for(size_t i=0;i<n;i++){auto&l=cells[idx[i]];l.g+=g[i];l.h+=h[i];}
  for(size_t i=0;i<n;i++){auto&l=cells[idx[i]];y[i]+=.75*best[z[i].task]*clamp(l.g/(l.h+scale),-1.,1.);}
  for(auto v:best)out<<v<<' ';
  for(auto v:tree)out<<v.first<<' '<<edges[v.first][v.second]<<' ';
  out<<endl;
 }
}
