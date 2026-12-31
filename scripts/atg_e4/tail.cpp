// E4.2 independent encoder. Each lane codes a complete counterfactual path.
// Only after ordinary CABAC termination do we choose the terminal representative.
#include "transport.hpp"
#include <random>
using namespace std;
Bytes readBytes(const string& name){
  ifstream f(name,ios::binary);
  if(!f)throw runtime_error(name);
  return Bytes((istreambuf_iterator<char>(f)),{});
}
void store(const string& name,const void* ptr,size_t size){
  ofstream f(name,ios::binary); f.write((const char*)ptr,size);f.close();require(bool(f),name);
}
unsigned suffixTag(const Bytes& b){
  U n=unsigned(b.size());require(n>=2&&b.back(),"invalid aligned tail");
  return ((b[n-2]*256u+b[n-1])>>(1+__builtin_ctz(unsigned(b.back()))))&15;
}
// Independent specification, using individual bit columns and borrow from the left.
void lower(Bytes& b,U mask){
  U p=__builtin_ctz(unsigned(b.back())),g=(suffixTag(b)+16-mask)&15;
  for(U k=0;k<4;k++){
    if((g>>k)&1){
      U j=p+1+k;
      while(j<8*b.size()){
        auto& t=b[b.size()-1-j/8];
        U bit=1u<<(j&7u);t^=bit;
        if(!(t&bit))break;
        j++;
      }
      require(j<8*b.size(),"borrow");
    }
  }
  require(suffixTag(b)==mask&&unsigned(__builtin_ctz(unsigned(b.back())))==p,"tag");
}
U onWire(const Bytes& b){return AtgE4::onWire(b.data(),unsigned(b.size()));}
void tests(){
  // Include carry into earlier bytes, even when two or more trailing bytes borrow.
  W checked=0, grew=0, shrank=0;
  for(U t=1;t<=65535;t++){
    if((t&255)==0)continue;
    Bytes a={0x43,0,0,uint8_t(t>>8),uint8_t(t)};
    for(U m=0;m<16;m++){
      Bytes b=a,c=a;lower(b,m);
      require(AtgE4::mark(c.data(),unsigned(c.size()),m)&&b==c,"bit and byte implementations");
      require(onWire(b)<=onWire(a)+1,"escaping bound");
      grew+=onWire(b)>onWire(a);shrank+=onWire(b)<onWire(a);
      checked++;
    }
  }
  cout<<"marked byte cases "<<checked<<"\n";
  require(grew>0 && shrank>0,"missing boundary counterexample");
  cout<<"escaped longer "<<grew<<" shorter "<<shrank<<'\n';
  W total=0;
  for(U v=64;v<=511;v++)for(U lo=0;lo<32;lo++)for(U m=0;m<16;m++){
    U q=(lo+v-2)|1;
    U t=q-2*(((q>>1)+16-m)&15);
    require(t>=lo+v-32&&t<lo+v&&t%32==2*m+1,"terminal representatives");
    ++total;
  }
  cout<<"legal terminal bands "<<total<<"\n";
}
int main(int argc,char**argv){
  if(argc==1){tests();return 0;}
  require(argc==5||argc==6,"tail original_dir e41_dir frames dest [force all]");
  string src=argv[1],base4=argv[2],dest=argv[4];
  int count=stoi(argv[3]);
  ofstream h(dest+"/lane.csv");
  h<<"index,mask,width,k0,k4,k5,rbsp0,rbsp4,rbsp5,wire0,wire4,wire5,tag_delta,min_payload,full_tag_delta,off_tag_delta";
  for(U j=0;j<16;j++)h<<",mask"<<j;
  h<<'\n';
  for(int i=0;i<count;i++){
    string key="/"+to_string(i);
    ifstream f(src+key+".ev",ios::binary|ios::ate);
    require(f&&f.tellg()>0&&f.tellg()%8==0,key);
    vector<Raw> ev(f.tellg()/8);
    f.seekg(0);f.read((char*)ev.data(),ev.size()*8);
    require(bool(f)&&ev.back().ctx==END&&ev.back().x==1,"events");
    array<Writer,16> w;
    W history=0;
    for(auto& e:ev){
      if(e.ctx==EP){for(auto& t:w)t.bypassBit(e.x);continue;}
      if(e.ctx==END){require(&e==&ev.back(),"single terminal");continue;}
      if(e.ctx>=C||e.state>=32768||e.x>1)throw runtime_error("event");
      U r=e.state>>6,q=AtgE4::row(r,e.ctx,history,4),family=AtgE4::family(e.ctx);
      for(U mask=0;mask<16;mask++){
        auto& a=w[mask];U p=(mask&family)?r:q;
        a.regular(e.x,p,AtgE4::lps(a.width,p));
      }
      history=AtgE4::advance(history,e.ctx,e.x);
    }
    array<U,16> wire{},original{},last{};
    U winner=0,minimum=~0u;
    for(U j=0;j<16;j++){
      auto& a=w[j];last[j]=a.width;a.terminate();
      if(j==0)require(a.out==readBytes(base4+key+".rbsp"),"E4.1 endpoint");
      if(j==15)require(a.out==readBytes(src+key+".rbsp"),"Current endpoint");
      original[j]=onWire(a.out);
      lower(a.out,j);wire[j]=onWire(a.out);
      require(wire[j]<=original[j]+1,"escaped increment");
      minimum=min(minimum,U(a.out.size()));
      if(wire[j]<wire[winner])winner=j;
    }
    if(argc==6)winner=i%16;
    auto& selected=w[winner];
    h<<i<<','<<winner<<','<<last[winner]<<','<<w[15].shifts<<','<<w[0].shifts<<','<<selected.shifts
     <<','<<w[15].out.size()<<','<<w[0].out.size()<<','<<selected.out.size()<<','<<original[15]<<','<<original[0]
     <<','<<wire[winner]<<','<<int(wire[winner])-int(original[winner])<<','<<minimum
     <<','<<int(wire[0])-int(original[0])<<','<<int(wire[15])-int(original[15]);
    for(auto x:wire)h<<','<<x;
    h<<'\n';
    Writer verify;
    history=0;
    for(auto& e:ev){
      if(e.ctx==EP){verify.bypassBit(e.x);continue;}
      e.range=verify.width;
      if(e.ctx==END){e.lps=32;verify.terminate();continue;}
      U p=e.state>>6;
      if(!(AtgE4::family(e.ctx)&winner))p=AtgE4::row(p,e.ctx,history,4);
      e.lps=AtgE4::lps(e.range,p);
      verify.regular(e.x,p,e.lps);
      history=AtgE4::advance(history,e.ctx,e.x);
    }
    require(AtgE4::mark(verify.out.data(),unsigned(verify.out.size()),winner)&&verify.out==selected.out,"marker cross-check");
    store(dest+key+".rbsp",selected.out.data(),selected.out.size());
    store(dest+key+".ev",ev.data(),ev.size()*sizeof(Raw));
  }
  return !h;
}
