#include "training.hpp"
using L=uint64_t;
int bits(int a){return __builtin_popcount(unsigned(a));}
L grow(L a,int u){L old=a;while(old){int k=__builtin_ctzll(old);a|=L(1)<<(k^u);old&=old-1;}return a;}
struct Map{
 int kind=0,supp=0,ops=0,N=0,bits0=0,basis[6]{},pop=0,neg=0,loc[64]{};
 string desc()const{
  ostringstream s;s<<kind<<" "<<supp<<" "<<ops<<" "<<N<<" "<<bits0;
  for(int k=0;k<bits0;k++)s<<" "<<basis[k];
  s<<" "<<pop<<" "<<neg;
  return s.str();
 }
 void init(){
  N=(bits(pop)+1)<<bits0;
  for(int j=0;j<bits0;j++)supp|=basis[j],ops+=bits(basis[j])-1;
  supp|=pop;
  for(int a=0;a<64;a++){
   int z=bits((a^neg)&pop)<<bits0;
   for(int i=0;i<bits0;i++)z|=__builtin_parity(unsigned(a&basis[i]))<<i;
   loc[a]=z;
  }
  assert(N<=64);
 }
};
int fc[20][32][6],id0[64];double cap0[20],hits[20][32];vector<pair<unsigned,double>> calls[20];
vector<Map> pool;
void prep(){
 base0();ifstream fs("meta/pred.txt"),log("meta/traffic.txt"),mass("meta/masses.txt");int g,k;unsigned flag;double a,b,c;
 while(log>>g>>k>>flag>>a>>b>>c){calls[g].push_back({flag,a});cap0[g]=b;}
 for(int g=0;g<20;g++)for(int j=0;j<width[g];j++){
  for(int&u:fc[g][j])fs>>u;mass>>hits[g][j];assert(fs&&mass);
 }
 set<L> seen;vector<L> vec={1};seen.insert(1);
 for(unsigned i=0;i<vec.size();i++)for(int j=1;j<64;j++)if(!(vec[i]>>j&1)){
  L v=grow(vec[i],j);
  if(seen.insert(v).second)vec.push_back(v);
 }
 assert(vec.size()==2825);
 vector<int> order;
 for(int i=1;i<=6;i++)for(int j=1;j<64;j++)if(bits(j)==i)order.push_back(j);
 for(auto sub:vec){
  Map m;L span=1;
  for(int v:order)if((sub>>v&1)&&!(span>>v&1)){
   span=grow(span,v);m.basis[m.bits0++]=v;
  }
  assert(span==sub);
  m.init();if(m.ops)m.kind=1;else id0[m.supp]=pool.size();
  pool.push_back(m);
 }
 for(int m=1;m<64;m++)if(bits(m)>1){
  for(int gate=0;gate<64;gate++)if(!(gate&m))for(int neg=0;neg<64;neg++)if((neg&m)==neg&&neg<(neg^m)){
   Map v;v.kind=2;v.pop=m;v.neg=neg;
   for(int i=1;i<=32;i*=2)if(i&gate)v.basis[v.bits0++]=i;
   v.init();pool.push_back(v);
  }
 }
 ofstream o("work/checkspace.csv");o<<"id,kind,support,ops,levels,extra,count,flip,words\n";
 for(size_t i=0;i<pool.size();i++){auto&p=pool[i];o<<i<<","<<p.kind<<","<<p.supp<<","<<p.ops<<","<<p.N<<","<<p.bits0<<","<<p.pop<<","<<p.neg<<",";
 for(int j=0;j<p.bits0;j++)o<<(j?" ":"")<<p.basis[j];o<<'\n';}
 cerr<<pool.size()<<" projections\n";
}
struct Opt{
 string name;int rule0,maxk;double qprice,storage,rate,parity,smooth,mix;int passes;
};
struct Item{
 int key=0,bit=-1;double beta=0;double values[64]{},mass[64]{};
};
struct Fit{
 Train&s;int g,w,n;vector<double>err;Item item[32];const Opt&o;vector<int> cand;
 Fit(Train&xx,const Opt&cfg):s(xx),g(xx.g),w(width[g]),n(xx.y.size()),err(xx.y),o(cfg){
  for(int i=0;i<n;i++)err[i]-=xx.teacher[i];
  for(int i=0;i<w;i++){
   item[i].key=id0[63];for(int j=0;j<64;j++)item[i].values[j]=rule[g][i].w[j];
  }
  for(unsigned v=0;v<pool.size();v++)if((!pool[v].kind||(pool[v].kind&o.rule0))&&pool[v].N<=o.maxk)cand.push_back(v);
 }
 void step(int j,bool lock){
  auto&r=item[j];auto&old=rule[g][j];const auto&prior=pool[r.key];double A[64]{},B[64]{};
  for(int v=0;v<64;v++){A[v]=o.smooth*old.w[v];B[v]=o.smooth;}
  for(int i=0;i<n;i++){
   int a=s.k[i][j];if(a==255)continue;
   int m=old.m[s.task[i]];double y=err[i]+m*(r.values[prior.loc[a]]+((r.bit>=0&&(a>>r.bit&1))?r.beta:0));
   A[a]+=y*s.w[i]*m;B[a]+=s.w[i]*m*m;err[i]=y;
  }
  double import[6]{},pr[64]{};
  for(auto [mask,p]:calls[g])if(mask>>j&1){
   bool has[1500]{};
   for(int k=0;k<w;k++)if(k!=j&&(mask>>k&1)){
    int f=pool[item[k].key].supp;if(item[k].bit>=0)f|=1<<item[k].bit;
    for(int t=0;t<6;t++)if(f>>t&1)has[fc[g][k][t]]=true;
   }
   for(int t=0;t<6;t++)if(!has[fc[g][j][t]])import[t]+=p;
  }
  for(int v=1;v<64;v++)pr[v]=pr[v&(v-1)]+import[__builtin_ctz(v)];
  double mult=o.rate*2*n*log(2.)/(unit*unit),use=hits[g][j]/cap0[g];
  double top=-1e300;Item best;
  auto assess=[&](int id){
   auto&q=pool[id];int K=q.N;
   double S[64]{},H[64]{},score=0;
   for(int b=0;b<64;b++){int x=q.loc[b];S[x]+=A[b];H[x]+=B[b];}
   for(int i=0;i<K;i++)score+=S[i]*S[i]/H[i];
   double aux=o.parity*(q.ops+(q.kind==2?1+(q.neg!=0):0));
   double rd=K==1?0:K==2?.35:K<=8?o.qprice*.67:K<=16?o.qprice*.82:o.qprice;
   double fee=pr[q.supp]+use*(aux+rd)+o.storage*(K==1?0:K+2*(q.kind>0))/cap0[g];
   score-=mult*fee;
   auto keep=[&](double ss,int z,double coef,const double*hw){
    if(ss>top+1.e-8){
     top=ss;best.key=id;best.bit=z;best.beta=coef;
     for(int i=0;i<K;i++){best.values[i]=(S[i]-(z<0?0:coef*hw[i]))/H[i];best.mass[i]=H[i];}
    }
   };
   keep(score,-1,0,nullptr);
   if(o.rule0>=4){
    for(int k=0;k<6;k++)if(!(q.supp>>k&1)||q.kind){
     if(lock&&k!=r.bit)continue;
     double hw[64]{},L=0,X=0;
     for(int u=0;u<64;u++)if(u>>k&1){hw[q.loc[u]]+=B[u];L+=A[u];X+=B[u];}
     for(int i=0;i<K;i++){double p=hw[i]/H[i];L-=S[i]*p;X-=hw[i]*p;}
     if(X<1.e-7)continue;
     double extra=(q.supp>>k&1?0:import[k])+.48*use+o.storage*2/cap0[g];
     double bb=clamp(round(L/X),-127.,127.);
     if(bb!=0.)keep(score+bb*(2*L-bb*X)-mult*extra,k,bb,hw);
    }
   }
  };
  if(!lock)for(int id:cand)assess(id);else assess(r.key);
  r=best;auto&next=pool[r.key];
  for(int i=0;i<n;i++){
   int a=s.k[i][j];if(a!=255)err[i]-=old.m[s.task[i]]*(r.values[next.loc[a]]+((r.bit>=0&&(a>>r.bit&1))?r.beta:0));
  }
 }
 void train(ostream&out){
  for(int i=0;i<o.passes;i++)for(int k=0;k<w;k++)step(i%2?w-1-k:k,i>=o.passes-2);
  for(int j=0;j<w;j++){
   auto&r=item[j];auto&h=pool[r.key];out<<g<<' '<<j<<' '<<r.key<<' '<<r.bit<<' '<<r.beta;
   for(int i=0;i<h.N;i++)out<<' '<<r.values[i];
   for(int i=0;i<h.N;i++)out<<' '<<r.mass[i];
   out<<'\n';
  }
 }
};
int main(int argc,char**argv){
 prep();ifstream lst(argv[1]);Opt v;int cap;vector<int> groups;
 for(int j=2;j<argc;j++)groups.push_back(stoi(argv[j]));
 while(lst>>v.name>>v.rule0>>v.maxk>>v.qprice>>v.storage>>v.rate>>v.parity>>v.smooth>>v.mix>>v.passes>>cap){
  ofstream out("models/"+v.name+".fit");out<<setprecision(12);
  for(int g:groups){
   Train data;data.read(g,false,cap,v.mix);Fit fit(data,v);fit.train(out);
  }
  cerr<<v.name<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
 }
}
