#include "decision.hpp"
#include <ctime>
#include <fstream>
#include <iostream>
#include <iomanip>
#include <string>

using namespace e3;

struct Header {
  int w,h,fps,frames,qp;
  Rule rule;
  void validate()const{
    check(w>=8 && w<=8192 && h>=8 && h<=8192 && w%8==0 && h%8==0,"dimensions");
    check(fps>0 && fps<1024 && frames>0 && frames<=10000,"count");
    check(qp>=22 && qp<=37 && (qp-22)%5==0 && U(rule)<std::size(names),"profile");
  }
  void write(std::ostream& out)const{
    validate();
    out.write("E3V1",4);
    for(int a:{w,h,fps,frames,qp,int(rule)}){out.put(a&255);out.put(a>>8);}
  }
  void read(std::istream& in){
    char magic[4];
    in.read(magic,4);check(in && !std::memcmp(magic,"E3V1",4),"not E3V1");
    int id;
    for(int* p:{&w,&h,&fps,&frames,&qp,&id}){
      int a=in.get(),b=in.get();check(a>=0 && b>=0,"short header");
      *p=a+256*b;
    }
    rule=Rule(id);validate();
  }
};

template<bool encoding>
int process(Header hdr,const std::string& source,const std::string& coded,const std::string& rec){
  IO io;
  Range coder,shadow;
  std::ifstream input(encoding?source:coded,std::ios::binary);
  check(bool(input),"input unavailable");
  if constexpr(!encoding){
    hdr.read(input);
    Data data((std::istreambuf_iterator<char>(input)),std::istreambuf_iterator<char>());
    check(!data.empty(),"empty payload");
    if(hdr.rule<Rule::apair)io.open(std::move(data));
    else io.bytes=std::move(data);
  }
  hdr.validate();
  auto [w,h,fps,frames,qp,id]=hdr;
  bool framed=id>=Rule::apair;
  bool fibre=id>=Rule::fpair && id<=Rule::fendpoint;
  bool onlyY=id==Rule::aluma||id==Rule::fluma||id==Rule::ffreeze||id==Rule::acLight;
  bool freeze=id==Rule::freplay||id==Rule::ffreeze;
  Data sequence;
  if(framed&&!encoding)sequence.swap(io.bytes);
  size_t readPos=0;
  Fibre bank;
  Fibre::Reader reader;
  double rate=0; W priorFrontier=0;
  std::ofstream file(rec,std::ios::binary);
  check(bool(file),"reconstruction output");
  Plane planes[]={Plane(w,h),Plane(w/2,h/2),Plane(w/2,h/2)};
  CountStats stats;
  double psnr[3]={};
  W sums[3]={};
  int step=steps[(qp-22)/5];
  double start=double(std::clock());
  for(int frame=0;frame<frames;frame++){
    if(framed){
      coder=Range{};io=IO{};
      if constexpr(encoding){
        if(fibre)bank.begin(size_t(w)*h*3/32);
      }else{
        check(readPos+4<=sequence.size(),"truncated frame");
        W n=0;
        for(int j=0;j<4;j++)n=(n<<8)|sequence[readPos++];
        check(n>0 && readPos+n<=sequence.size(),"invalid frame size");
        Data payload(sequence.begin()+readPos,sequence.begin()+readPos+n);
        readPos+=n;
        if(fibre)reader.start(std::move(payload));
        else io.open(std::move(payload));
      }
    }
    for(int c=0;c<3;c++){
      Rule r=id==Rule::replay?Rule::quotient:(id==Rule::collapse?Rule::onlyExact:id);
      if(framed)r=(id==Rule::apair||id==Rule::fpair||(c&&onlyY))?Rule::pair:
                 (id==Rule::fendpoint||id==Rule::acFast||id==Rule::acLight)?Rule::endpoint:Rule::meet;
      Plane& plane=planes[c];
      Data original(plane.cur.size());
      if constexpr(encoding){
        input.read(reinterpret_cast<char*>(original.data()),original.size());
        check(bool(input),"truncated input");
      }
      W distortion=0;
      for(int y=0;y<plane.h;y+=4)for(int x=0;x<plane.w;x+=4){
        Side side=plane.prepare(x,y,step,frame==0);
        State state(side,plane.ctx[side.ctx]);
        Decision a;int d;
        if constexpr(encoding){
          V target=fetch(original,plane.w,x,y);
          if(id==Rule::replay||id==Rule::collapse){
            Rule sourceRule=id==Rule::replay?Rule::aligned:Rule::pair;
            Solver select(state,target,shadow,sourceRule,stats);
            a=select.solve();
            state.transact<Op::Trial>(sourceRule,shadow,nullptr,a);
          }else{
            Solver select(state,target,coder,r,stats,(fibre&&!freeze)?bank.D:0);
            a=select.solve();
          }
          if(fibre){
            d=state.odds(a.y);
            if(freeze)state.transact<Op::Trial>(r,coder,nullptr,a);
            bank.append(state,r,a,d);
            if(!separate(r)&&!state.split(r,d,a.y))a.path=(d<0);
          }else d=state.transact<Op::Write>(r,coder,&io,a);
          state.observe(r,a,d,stats);
          V out=state.render(r,a,d);
          distortion+=sse(target,out);
          writeblock(plane.cur,plane.w,x,y,out);
        }else{
          if(fibre)d=reader.decode(state,r,a);
          else d=state.transact<Op::Read>(r,coder,&io,a);
          writeblock(plane.cur,plane.w,x,y,state.render(r,a,d));
        }
        state.update(r,a,d);
      }
      file.write(reinterpret_cast<const char*>(plane.cur.data()),plane.cur.size());
      check(bool(file),"reconstruction write");
      if constexpr(encoding){
        sums[c]+=distortion;
        psnr[c]+=10*std::log10(65025.*plane.cur.size()/std::max(1.0,double(distortion)));
      }
      plane.finish();
    }
    if(framed){
      if constexpr(encoding){
        if(fibre)io.bytes=bank.assemble();
        else coder.close(io);
        W n=io.bytes.size();
        check(n>0 && n<=UINT32_MAX,"frame too large");
        for(int j=3;j>=0;j--)sequence.push_back(Byte(n>>(8*j)));
        sequence.insert(sequence.end(),io.bytes.begin(),io.bytes.end());
      }else if(fibre)reader.finish();
      else check(coder.lo<=io.code && io.code<=coder.hi && io.ptr<=io.bytes.size()*8+32,"arithmetic end");
      rate+=fibre?(encoding?double(bank.total.frontier-priorFrontier):double(reader.pos)):coder.bits();
      priorFrontier=bank.total.frontier;
    }
  }
  if(framed){
    if(!encoding)check(readPos==sequence.size(),"unused data");
    io.bytes.swap(sequence);
  }else rate=coder.bits();
  if constexpr(encoding){
    if(!framed)coder.close(io);
    std::ofstream out(coded,std::ios::binary);
    hdr.write(out);
    out.write(reinterpret_cast<const char*>(io.bytes.data()),io.bytes.size());
    out.close();check(bool(out),"payload write");
  }else if(!framed){
    check(coder.lo<=io.code && io.code<=coder.hi,"end of interval");
    check(io.ptr<=io.bytes.size()*8+32,"truncated bitstream");
  }
  file.close();check(bool(file),"reconstruction close");
  auto cpu=(double(std::clock())-start)/CLOCKS_PER_SEC;
  std::cout<<std::setprecision(16)<<"{\"method\":\""<<names[U(id)]<<"\",\"cpu\":"<<cpu
           <<",\"qp\":"<<qp<<",\"frames\":"<<frames<<",\"bytes\":"<<io.bytes.size()+16
           <<",\"fractional_bits\":"<<rate;
  if constexpr(encoding){
    if(fibre){
      auto& t=bank.total;
      std::cout<<",\"local_bits\":"<<t.exact<<",\"floor_cost\":"<<t.rounding
               <<",\"transfer_cost\":"<<t.transfer<<",\"priced_bits\":"<<t.price
               <<",\"shared\":"<<t.shared<<",\"discarded\":"<<t.discarded
               <<",\"uneven\":"<<t.uneven<<",\"route1\":"<<t.second<<",\"max_gap\":"<<t.maxgap;
    }
    std::cout<<",\"rate_kbps\":"<<(io.bytes.size()+16)*8.*fps/frames/1000
             <<",\"ideal\":"<<stats.ideal<<",\"alias_bits\":"<<stats.recover
             <<",\"blocks\":"<<stats.blocks<<",\"active\":"<<stats.active<<",\"exact\":"<<stats.identity
             <<",\"disclosed\":"<<stats.splits<<",\"alt\":"<<stats.alt<<",\"vertices\":"<<stats.vertices
             <<",\"inner\":"<<stats.novel;
    for(int c=0;c<3;c++){
      char p="yuv"[c];
      std::cout<<",\"psnr_"<<p<<"_db\":"<<psnr[c]/frames<<",\"sse_"<<p<<"\":"<<sums[c];
    }
  }
  std::cout<<"}\n";
  return 0;
}
int main(int argc,char** argv)try{
  init();
  if(argc==5 && std::string(argv[1])=="decode" && std::string(argv[2])=="-b")
    return process<false>({},"",argv[3],argv[4]);
  if(argc!=11 || std::string(argv[1])!="encode")throw std::runtime_error(
    "encode profile width height fps frames QP input.yuv code.e3 rec.yuv | decode -b code.e3 dec.yuv");
  U id=0;while(id<std::size(names) && names[id]!=std::string(argv[2]))++id;
  Header cfg{std::stoi(argv[3]),std::stoi(argv[4]),std::stoi(argv[5]),std::stoi(argv[6]),std::stoi(argv[7]),Rule(id)};
  return process<true>(cfg,argv[8],argv[9],argv[10]);
}catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
