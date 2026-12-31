// Standalone C++17 validation of monotone inverse cuts and the whole F2 state transition.
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <type_traits>
#define JVET_BJUT_ATG_E83 1
#include "Atg84.h"
struct Event { uint16_t ctx,st,range; uint8_t lps,y; };
static_assert(sizeof(Event)==8 && sizeof(AtgPath::View)==88 && sizeof(Atg83::Evidence)==148);
static_assert(std::is_trivially_copyable<AtgPath::State>::value);
static void require(bool test,const char *detail)
{
  if (!test) throw std::runtime_error(detail);
}
static uint64_t countChecks=0;
static void verify(int cut,const int8_t (&threshold)[512])
{
  for (int q=0;q<512;++q)
  {
    for (int k=-48;k<=48;++k)
    {
      require((AtgE4::odds[(48+k)*512+q]<cut)==(k<threshold[q]),"inverse disagreement");
      ++countChecks;
    }
    require(AtgE4::odds[48*512+q]==q,"zero shift is not an identity");
  }
}
static void observed(const std::string &root,const std::string &cohort)
{
  std::ifstream list(root+"/"+cohort+".txt");
  require(bool(list),"missing input manifest");
  std::string role,n;
  unsigned count;
  while (list>>role>>n>>count)
  {
    uint64_t bins=0,ep=0,feedback=0,checksum=0;
    for (unsigned i=0;i<count;++i)
    {
      const std::string pre=root+"/data/"+n+"/"+std::to_string(i);
      std::ifstream raw(pre+".ev",std::ios::binary),view(pre+".view",std::ios::binary),evidence(pre+".extra",std::ios::binary);
      AtgPath::State a{},b{};
      a.mode=5;
      a.start();
      std::memcpy(&b,&a,sizeof(a));
      Event x{};
      while (raw.read(reinterpret_cast<char *>(&x),sizeof x))
      {
        if (x.ctx==65535) continue;
        if (x.ctx==65534) { a.ep(x.y,1); b.ep(x.y,1); ++ep; continue; }
        require(x.ctx<1362 && x.y<=1,"invalid event");
        require(bool(view.read(reinterpret_cast<char *>(&a.a),sizeof a.a)),"missing view");
        require(bool(evidence.read(reinterpret_cast<char *>(&a.evidence),sizeof a.evidence)),"missing evidence");
        b.a=a.a;b.evidence=a.evidence;
        const unsigned q=x.st>>6,g=Atg82::families[x.ctx];
        Atg83Direct::Pending old{},fast{};
        const unsigned u=Atg83Direct::row83(a,x.ctx,q,g,old);
        const unsigned v=Atg84::row84(b,x.ctx,q,g,fast);
        require(u==v && v<=511,"probability row mismatch");
        require(old.uncalibrated==fast.uncalibrated,"forecast mismatch");
        require(bool(old.selected)==bool(fast.selected),"feedback flag mismatch");
        if (old.selected)
        {
          require(reinterpret_cast<uintptr_t>(old.selected)-reinterpret_cast<uintptr_t>(&a)==
                  reinterpret_cast<uintptr_t>(fast.selected)-reinterpret_cast<uintptr_t>(&b),"cell mismatch");
          ++feedback;
        }
        old.finish(x.y);fast.finish(x.y);
        Atg82::push(a,x.ctx,q,x.y,g);Atg82::push(b,x.ctx,q,x.y,g);
        require(std::memcmp(&a,&b,sizeof(a))==0,"state mismatch");
        checksum=checksum*1099511628211ULL+(x.ctx<<10)+v*2+x.y;
        ++bins;
      }
      require(x.ctx==65535 && x.y && view.peek()==EOF && evidence.peek()==EOF,"invalid termination");
    }
    std::cout<<cohort<<','<<n<<','<<count<<','<<bins<<','<<ep<<','<<feedback<<','<<checksum<<'\n';
  }
}
int main(int argc,char **argv)
{
#include "verify_cuts.inc"
  std::cerr<<countChecks<<" exact threshold decisions, 512 identity rows, state "<<sizeof(AtgPath::State)<<" bytes\n";
  require(countChecks==42ull*97*512,"wrong cut count");
  std::cout<<"cohort,case,frames,regular,bypass,calibrated,row_hash\n";
  if(argc>1)for(int i=2;i<argc;++i)observed(argv[1],argv[i]);
}
