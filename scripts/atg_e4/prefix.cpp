// Independent price for a reversible four-bit prefix. Match the same mask set,
// including its EBSP costs. The two encoders are allowed to choose different masks.
#include "transport.hpp"
#include <sstream>
using namespace e4;
using namespace std;
static Bytes put(const Bytes& input,U mask){
  Bytes out;out.reserve(input.size()+1);
  U top=mask;
  for(U v:input){out.push_back(uint8_t((top<<4)|(v>>4)));top=v&15;}
  if(top)out.push_back(uint8_t(top<<4));
  return out;
}
static Bytes get(const Bytes& packet,U &mask){
  mask=packet.at(0)>>4;Bytes out;out.reserve(packet.size());
  for(size_t j=0;j<packet.size();j++){
    U low=(j+1<packet.size())?packet[j+1]>>4:0;
    out.push_back(uint8_t((packet[j]<<4)|low));
  }
  if(out.back()==0)out.pop_back();
  return out;
}
static int ebsp(const Bytes& b){return int(AtgE4::onWire(b.data(),unsigned(b.size())));}
static Bytes load(const string& fn){
  ifstream f(fn,ios::binary);require(bool(f),"cannot read "+fn);
  return Bytes((istreambuf_iterator<char>(f)),{});
}
int main(int argc,char**argv){
  require(argc==4,"prefix original_dir reference_data_dir frames");
  string orig=argv[1],dest=argv[2];int n=stoi(argv[3]);
  ofstream out(dest+"/prefix.csv");
  out<<"index,tail_mask,prefix_mask,best_tail,best_prefix,matched_prefix,matched_ordinary,raw_extra_bits,min_prefix_rbsp,min_tail_rbsp\n";
  for(int i=0;i<n;i++){
    auto tag="/"+to_string(i);
    auto full=load(dest+"/expected"+tag+".rbsp");
    auto sel=AtgE4::tag(full.data(),full.size());
    ifstream f(orig+tag+".ev",ios::ate|ios::binary);
    require(f&&f.tellg()>0&&f.tellg()%8==0,"missing events");
    vector<Raw> ev(f.tellg()/8);
    f.seekg(0);f.read(reinterpret_cast<char*>(ev.data()),ev.size()*8);
    require(bool(f)&&ev.back().ctx==END&&ev.back().x==1,"events");
    W hist=0;
    array<Writer,16> trial;
    for(const auto& e:ev){
      if(e.ctx==END)continue;
      if(e.ctx==EP){for(auto& w:trial)w.bypassBit(e.x);continue;}
      if(e.ctx>=C||e.state>=32768||e.x>1)throw runtime_error("bad trace");
      U a=e.state>>6,b=AtgE4::row(a,e.ctx,hist,4),g=AtgE4::family(e.ctx);
      for(U k=0;k<16;k++){
        U row=(k&g)?a:b;
        auto& w=trial[k];
        w.regular(e.x,row,AtgE4::lps(w.width,row));
      }
      hist=AtgE4::advance(hist,e.ctx,e.x);
    }
    int best=0,alt=0,plain=0,extra=0,bestMask=-1;
    size_t shortestP=size_t(-1),shortestT=size_t(-1);
    for(U k=0;k<16;k++){
      auto& w=trial[k];w.terminate();
      auto packet=put(w.out,k);
      U mask=16;
      if(get(packet,mask)!=w.out||mask!=k||packet.size()!=(w.shifts+13)/8)
        throw runtime_error("inverse prefix or alignment");
      int bytes=ebsp(packet);
      if(k==sel){
        alt=bytes;plain=ebsp(w.out);extra=8*int(packet.size()-w.out.size());
      }
      if(k==0||bytes<best){best=bytes;bestMask=k;}
      shortestP=min(shortestP,packet.size());shortestT=min(shortestT,w.out.size());
      require(AtgE4::mark(w.out.data(),unsigned(w.out.size()),k),"tag");
      require(ebsp(w.out)>=ebsp(full)&&((k!=sel)||full==w.out),"wrong winner");
    }
    require(shortestT<=shortestP&&shortestP<=shortestT+1,"size bound");
    out<<i<<','<<sel<<','<<bestMask<<','<<ebsp(full)<<','<<best<<','<<alt<<','<<plain<<','
       <<extra<<','<<shortestP<<','<<shortestT<<'\n';
  }
}
