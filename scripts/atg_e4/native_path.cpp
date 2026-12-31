// Re-enter HHI's own BinEncoder at every observed regular decision.
// The stored state is externally imposed. We never claim to repeat the full search here.
#include "EncoderLib/BinEncoder.h"
#include "CommonLib/BitStream.h"
#include "paths.hpp"
#include <ctime>
#include <iomanip>
#include <iostream>
using namespace std;
using namespace e4;
struct PictureTrace {
  vector<Raw> events;
  vector<uint8_t> ref;
};
static double cpu(){
  timespec t{};clock_gettime(CLOCK_THREAD_CPUTIME_ID,&t);
  return t.tv_sec+1e-9*t.tv_nsec;
}
int main(int argc,char**argv){
  if(argc!=6)throw runtime_error("native_path original_dir target_dir depth frames loops");
  const int depth=stoi(argv[3]),n=stoi(argv[4]),loops=stoi(argv[5]);
  if(depth<0||depth>(JVET_BJUT_ATG_E4==5?5:4)||(!JVET_BJUT_ATG_E4&&depth)||n<1||loops<1)throw runtime_error("args");
  vector<PictureTrace> pics(n);
  W regular=0,ep=0,bytes=0;
  for(int i=0;i<n;i++){
    auto& z=pics[i];
    ifstream f(string(argv[1])+"/"+to_string(i)+".ev",ios::binary|ios::ate);
    if(!f||f.tellg()<=0||f.tellg()%8)throw runtime_error("invalid input");
    z.events.resize(f.tellg()/8);
    f.seekg(0);f.read(reinterpret_cast<char*>(z.events.data()),z.events.size()*8);
    if(!f||z.events.back().ctx!=END||z.events.back().x!=1)throw runtime_error("truncated events");
    for(const auto& e:z.events){
      if(e.ctx<C){regular++;if(e.state>=32768)throw runtime_error("bad probability");}
      else if(e.ctx==EP)ep++;
      else if(e.ctx!=END)throw runtime_error("unknown event");
    }
    ifstream h(string(argv[2])+"/"+to_string(i)+".rbsp",ios::binary);
    z.ref=vector<uint8_t>((istreambuf_iterator<char>(h)),{});
    if(z.ref.empty())throw runtime_error("missing payload");
    bytes+=z.ref.size();
  }
  BinEncoder_Std encoder;
  auto& models=static_cast<CtxStore<BinProbModel_Std>&>(static_cast<Ctx&>(encoder));
  if(Ctx::NumberOfContexts!=C)throw runtime_error("context layout");
  // Equal weights 16+16 make the observed state exact, independently of the inherited rates.
  for(U c=0;c<C;c++)models[c].setAdaptRateWeight(18);
#if JVET_BJUT_ATG_E4
  encoder.setE4(depth);
#endif
  double before=0;
  for(int k=-1;k<loops;k++){
    if(k==0)before=cpu();
    for(const auto &z:pics){
      OutputBitstream stream;
      encoder.init(&stream);
      encoder.start();
      for(const auto &e:z.events){
        if(e.ctx<C){
          auto &model=models[e.ctx];
          model.setStateUsed({e.state,e.state});
          if(k<0&&model.state()!=e.state)throw runtime_error("probability did not restore");
          encoder.encodeBin(e.x,e.ctx);
        } else if(e.ctx==EP)encoder.encodeBinEP(e.x);
        else encoder.encodeBinTrm(e.x);
      }
      encoder.finish();
      stream.writeByteAlignment();
#if JVET_BJUT_ATG_E4 == 5
      if(depth==5)encoder.selectE42(stream);
#endif
      encoder.uninit();
      if(stream.getByteStreamLength()!=z.ref.size()||
         !equal(z.ref.begin(),z.ref.end(),stream.getByteStream()))throw runtime_error("HHI payload differs");
    }
  }
  double used=cpu()-before;
  cout<<n<<' '<<regular<<' '<<ep<<' '<<bytes<<' '<<depth<<' '<<loops<<' '<<setprecision(14)<<used<<'\n';
}
