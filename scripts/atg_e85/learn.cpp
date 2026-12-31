#include "observed.hpp"
#include <map>
using namespace exp85;
struct Obs {
 unsigned char label,domain;
 uint16_t r,b,e4,u,f;
};
struct Factor {int a,b,nb,n;};
struct Data {
 vector<Obs> obs;
 vector<vector<uint16_t>> x;
};
array<Data,20> bins85;
vector<string> names85;
vector<int> size85;
map<string,int> id;
void add(Data& a, const Witness&w,const States&st,int domain){
 const auto &p=w.p;const auto &e=p.evidence;const auto &v=p.a;
 const unsigned c=w.c,g=w.g,r=w.r,q=w.e4;const int d=w.d;
 int j=0;
 auto put=[&](const char *name,int dim,unsigned value){
    if (value>=unsigned(dim))throw runtime_error(string("range ")+name+" "+to_string(value)+" >= "+to_string(dim));
    if (j==int(names85.size())){id[name]=j;names85.push_back(name);size85.push_back(dim);}
    if (j==int(a.x.size()))a.x.emplace_back();
    a.x[j++].push_back(value);
 };
 {
 const auto &a=v;
 #include "fields.inc"
 }
 a.obs.push_back(Obs{uint8_t(w.y),uint8_t(domain),uint16_t(r),uint16_t(w.b),uint16_t(q),uint16_t(w.u),uint16_t(w.f)});
}
void trainIn(const string&root){
 for (auto &z:cases(root,"fit")){
    verify(z.role=="fit","invalid role");
    auto name=z.key.substr(0,z.key.find('_'));
    const map<string,int> dom={{"BasketballDrill",0},{"KristenAndSara",1},{"PartyScene",2},{"Johnny",3}};
    int d=dom.at(name);
    for(int i=0;i<z.frames;++i){
      Picture f(root,z.key,i);Witness w;size_t j=0;
      for(Raw x:f.events){
        if (x.ctx==65535)continue;
        if(x.ctx==65534){w.p.ep(x.x,1);continue;}
        w.before(f,j,x);add(bins85[w.g],w,f.sts[j++],d);w.after();
      }
    }
    cout<<z.key<<endl;
 }
}
struct Node {
 double g[4]{},h[4]{};
 int n=0;
 inline void add(double score,double info,int d){g[d]+=score;h[d]+=info;++n;}
};
struct Price {double g,h;unsigned d;};
vector<string> words(string s){
 stringstream q(s);vector<string> v;string k;while(q>>k)v.push_back(k);return v;
}
double deltaEst(double g,double h,double prior){
 return clamp(g/(h+prior),-0.75,0.75);
}
int correction(double g,double h,double lambda){
 double x=deltaEst(g,h,lambda);
 return int(round(23.083120654*x));
}
double value(const Node *set,int n,int*pred,double lambda){
 double net=0;
 for(int k=0;k<n;++k){
    const auto &z=set[k];
    double g=z.g[0]+z.g[1]+z.g[2]+z.g[3],h=z.h[0]+z.h[1]+z.h[2]+z.h[3];
    pred[k]=correction(g,h,lambda);
    if(z.n<4)continue;
    for(unsigned j=0;j<4;++j){
        double p=deltaEst(g-z.g[j],h-z.h[j],lambda);
        net+=p*(z.g[j]-.5*z.h[j]*p);
    }
 }
 return net/0.6931471805599453;
}
string base="q p prior fold side part dir d swing swing4 drift pull pull2 rate window wgt maxGap fast slow bits prev prevSide kind src run alt exit entered age0 age1 gap zero gt root mis mass rank phase node intra qp layer size w h depth shape qt bt allowed branch stripe left above intras cutX cutY cross plane component mode prediction same motion spatial chroma pair support pieces bands peak center density smooth energy narrow power tilt axis hx hy progress raster dominant pos nz pass state ptr end chromaEnd infer sigaxis round";
vector<Factor> proposals(int group){
 vector<Factor> candidates;
 auto pair=[&](int i,int j){
     if(i==j)return;
     int n=size85[i]*(j<0?1:size85[j]);
     if((j>=0 && n>256)||n>1500)return;
     candidates.push_back({i,j,j<0?1:size85[j],n});
 };
 for(int j=0;j<97;++j)pair(j,-1);
 auto cross=[&](string a,string b){
   for(auto &u:words(a))for(auto &v:words(b)){
     int i=id.at(u),j=id.at(v);
     if(j<i)swap(i,j);
     pair(i,j);
   }
 };
 cross("p side","swing drift pull wgt rate dir bits gt gap run layer size power plane cutX cutY node");
 cross("swing4","wgt window rate fold intra side layer p dir prior");
 cross("pull2","window wgt side swing4 dir");
 cross("dir","p intra state mode plane gap age1 run layer size");
 cross("intra","age0 age1 kind zero gt p q run window rate node power energy bits rank");
 cross("layer","p shape depth w h energy power state prior");
 if(group==12 || group==13){
   cross("pos nz raster plane","p size intra energy swing4 dir cutX cutY rank gt zero mass layer state");
   cross("sigaxis state gt","p fold prior layer dir mis raster mass age1");
   cross("pass","p dir plane layer power energy cutX cutY state component entered");
 }else if(group==10){
   cross("axis hx hy","prior p size w h plane shape power density energy gt layer");
   cross("power energy","shape plane component cutX cutY size w h side");
 }else if(group==9 || group==14 || group==15 || group==16 || group==6){
   cross("energy power spatial","intra phase size dir plane intras cutX cutY tilt narrow component same motion");
   cross("gt entered","prev layer dir size side");
 }else{
   cross("cutX cutY intras","p size depth layer branch prior left above energy narrow bits");
   cross("pieces energy","size depth qt bt cutX cutY intras");
 }
 sort(candidates.begin(),candidates.end(),[](const Factor&x,const Factor&y){return tie(x.a,x.b)<tie(y.a,y.b);});
 candidates.erase(unique(candidates.begin(),candidates.end(),[](const Factor&x,const Factor&y){return x.a==y.a&&x.b==y.b;}),candidates.end());
 return candidates;
}
void train(const string &root,int group,string family,ostream&out,ostream&log){
 auto &a=bins85[group];int n=a.obs.size();
 if(!n)return;
 const auto options=proposals(group);
 const bool residual=family=="tail";
 const double blend=family=="blend"?0.42:0.;
 const double lambda=residual?14.:9.;
 vector<Price> prices(n);vector<int> d(n);
 vector<Node> cells(1500);
 int pred[1500];
 for(int it=0;it<(residual?5:9);it++){
   for(int i=0;i<n;++i){
     const auto &v=a.obs[i];
     const double z=prob(row(residual?v.u:v.e4,d[i]));
     prices[i]={(1-blend)*v.label+blend*prob(v.u)-z,z*(1.-z),v.domain};
   }
   double best=2.75;Factor selected{};vector<int> weights;
   for(const auto &op:options){
      const uint16_t *a0=a.x[op.a].data();
      const uint16_t *a1=op.b<0?nullptr:a.x[op.b].data();
      fill_n(cells.begin(),op.n,Node{});
      if(a1)for(int i=0;i<n;++i){auto w=prices[i];cells[a0[i]*op.nb+a1[i]].add(w.g,w.h,w.d);}
      else for(int i=0;i<n;++i){auto w=prices[i];cells[a0[i]].add(w.g,w.h,w.d);}
      double score=value(cells.data(),op.n,pred,lambda)-0.006*op.n;
      if(score>best){
        best=score;selected=op;weights.assign(pred,pred+op.n);
      }
   }
   if(weights.empty())break;
   const auto &op=selected;
   string f=names85[op.a],h=op.b<0?"_":names85[op.b];
   out<<family<<' '<<group<<' '<<it<<' '<<f<<' '<<h<<' '<<op.n;for(int z:weights)out<<' '<<z;out<<'\n';
   log<<family<<','<<group<<','<<names[group]<<','<<it<<','<<n<<','<<f<<','<<h<<','<<best<<','<<op.n<<'\n';
   for(int i=0;i<n;++i)d[i]+=weights[a.x[op.a][i]*op.nb+(op.b<0?0:a.x[op.b][i])];
 }
}
int main(int argc,char**argv){
  string root=argv[1];trainIn(root);
  cout<<"features "<<names85.size()<<endl;
  vector<string> params(20),lines(20);
  #pragma omp parallel for schedule(dynamic,1)
  for(int k=0;k<20;++k){
     ostringstream table,csv;
     for(string g:{"raw","blend","tail"})train(root,k,g,table,csv);
     params[k]=table.str();lines[k]=csv.str();
     #pragma omp critical
     cout<<"trained "<<names[k]<<' '<<bins85[k].obs.size()<<endl;
  }
  ofstream table(root+"/factors.txt"),log(root+"/learn.csv");
  log<<"family,id,group,it,n,a,b,score,bytes\n";
  for(int k=0;k<20;++k){table<<params[k];log<<lines[k];}
  return 0;
}
