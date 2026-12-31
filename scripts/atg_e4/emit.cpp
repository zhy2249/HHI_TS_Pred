#include "transport.hpp"
Bytes read(const string& name){
  ifstream f(name,ios::binary|ios::ate);require(f&&f.tellg()>0,name);
  Bytes b(f.tellg());f.seekg(0);f.read((char*)b.data(),b.size());require(bool(f),name);
  return b;
}
void write(const string& name,const void* ptr,size_t size){
  ofstream f(name,ios::binary); f.write((const char*)ptr,size);f.close();require(bool(f),name);
}
double loss[512][2];
U q15[512][2];
int main(int argc,char** argv){
  require(argc==5||argc==6,"emit capture_dir frames depth dest [E4END]");
  string src=argv[1],dest=argv[4];
  int n=stoi(argv[2]),dep=stoi(argv[3]);
  require(n>0&&dep>=0&&dep<=4,"arguments");
  for(U i=0;i<512;i++) for(U x=0;x<2;x++){
    loss[i][x]=-log2(probability(x?i:511-i));
    q15[i][x]=lround(32768*loss[i][x]);
  }
  struct Cut {int poc,ctu;size_t end;double lambda;};
  vector<vector<Cut>> cuts;
  if(argc>5){
    ifstream f(argv[5]); string line;
    while(getline(f,line)){
      if(line.rfind("E4END ",0))continue;
      istringstream s(line.substr(6));Cut c;
      require(bool(s>>c.poc>>c.ctu>>c.end>>c.lambda),"bad CTU");
      if(cuts.empty()||cuts.back().back().poc!=c.poc)cuts.emplace_back();
      cuts.back().push_back(c);
    }
    require(int(cuts.size())==n,"wrong CTU log length");
  }
  ofstream g(dest+"/frames.csv");
  ofstream h(dest+"/cuts.csv");
  h<<"index,poc,ctu,end,lambda,q15_0,q15_t,k0,kt,v0,vt,bits0,bitst\n"<<setprecision(17);
  g<<"index,bins,regular,ep,changes,mps_flip,q15_0,q15_t,nll0,nllt,k0,kt,payload0,payloadt\n"<<setprecision(17);
  for(int i=0;i<n;i++){
    string key="/"+to_string(i);
    ifstream f(src+key+".ev",ios::binary|ios::ate);
    require(f&&f.tellg()>0&&f.tellg()%8==0,key);
    vector<Raw> events(f.tellg()/8);
    f.seekg(0);f.read((char*)events.data(),events.size()*8); require(bool(f),key);
    require(events.back().ctx==END,"missing stop");
    Writer a,b;W hist=0;
    size_t j=0,ct=0;
    for(auto &e:events){
      ++j;
      if(e.x>1)throw runtime_error("invalid bit");
      if(e.ctx==EP){a.bypassBit(e.x);b.bypassBit(e.x);}
      else if(e.ctx==END){
        require(j==events.size()&&e.x==1&&e.range==a.width&&e.lps==2,"unsupported stop");
        e.range=b.width;
        a.terminate();b.terminate();
      }else{
        if(e.ctx>=C||e.state>=32768||a.width!=e.range) throw runtime_error("divergent source state");
        U p=e.state>>6, u=dep?AtgE4::row(p,e.ctx,hist,dep):p;
        U la=AtgE4::lps(a.width,p),lb=AtgE4::lps(b.width,u);
        if(la!=e.lps)throw runtime_error("divergent source LPS");
        e.range=b.width;e.lps=lb;
        a.nll+=loss[p][e.x];b.nll+=loss[u][e.x];
        a.q15+=q15[p][e.x];b.q15+=q15[u][e.x];
        a.regular(e.x,p,la);b.regular(e.x,u,lb);
        b.changed+=u!=p;b.reversed+=(u>>8)!=(p>>8);
        hist=AtgE4::advance(hist,e.ctx,e.x);
      }
      if(!cuts.empty()&&ct<cuts[i].size()&&j==cuts[i][ct].end){
        const auto& z=cuts[i][ct++];
        h<<i<<','<<z.poc<<','<<z.ctu<<','<<j<<','<<z.lambda<<','<<a.q15<<','<<b.q15<<','<<a.shifts<<','
         <<b.shifts<<','<<a.width<<','<<b.width<<','<<a.interval()<<','<<b.interval()<<'\n';
      }
    }
    if(!cuts.empty())require(ct==cuts[i].size()&&cuts[i].back().end+1==j,"last CTU before Trm");
    require(a.out==read(src+key+".rbsp"),"Current byte check failed"+key);
    write(dest+key+".rbsp",b.out.data(),b.out.size());
    write(dest+key+".ev",events.data(),events.size()*8);
    g<<i<<','<<events.size()<<','<<a.symbols<<','<<a.bypass<<','<<b.changed<<','<<b.reversed<<','
     <<a.q15<<','<<b.q15<<','<<a.nll<<','<<b.nll<<','<<a.shifts<<','<<b.shifts<<','
     <<8*a.out.size()<<','<<8*b.out.size()<<'\n';
  }
  return !g||!h;
}
