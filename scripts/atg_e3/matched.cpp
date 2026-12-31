// Replay the observable object stream with the exact law of the two local
// integer paths. No cumulative table is serialized. Independent decoder.
#define main research_video_main
#include "video.cpp"
#undef main
#include <sstream>

namespace {
using I=__int128_t;
// floor(L(a2^g+b)/(c2^g+d)), using 128 bits even for unbounded g.
// After division of L*a by c only the remainder is shifted. If g>=67,
// L*b and q*d are below 2^65, and changing g cannot move any threshold.
W ratio(W L,U a,U b,U c,U d,int gap) {
  check(c && a<=c && b<=d,"invalid fraction");
  int g=std::min(67,gap);
  Wide v=Wide(L)*a;
  if(!d)return W(v/c);
  if(L==0)return 0;
  if(g<=61)return W((Wide(L)*((Wide(a)<<g)+b))/((Wide(c)<<g)+d));
  W q=W(v/c),r=W(v%c);
  I rest=(I(r)<<g)+I(L)*b-I(q)*d;
  I norm=(I(c)<<g)+d;
  I correction=rest>=0?rest/norm:-((-rest+norm-1)/norm);
  return W(I(q)+correction);
}

struct Sink{
  int prec;
  W top,half,quarter,lo=0,hi,code=0;
  IO tape;
  bool read;
  Sink(int bits,bool dec,Data input={}):prec(bits),top(W(1)<<prec),half(top/2),quarter(top/4),hi(top-1),read(dec){
    if(read){
      tape.bytes=std::move(input);
      for(int j=0;j<prec;j++)code=code*2+tape.get();
    }
  }
  W vol() const{return hi-lo+1;}
  void commit(W a,W b){
    check(a<b && b<=vol(),"inconsistent cdf");
    lo+=a;hi=lo+(b-a-1);
    if(read)check(lo<=code && code<=hi,"invalid symbol");
    for(;;){
      if(hi<half||lo>=half) {
        if(!read)tape.emit(lo>=half);
      }else if(lo>=quarter && hi<quarter+half) {
        lo-=quarter;hi-=quarter;
        if(read)code-=quarter;
        else ++tape.pending;
      }else break;
      lo=lo*2&(top-1);hi=(hi*2+1)&(top-1);
      if(read)code=(code*2+tape.get())&(top-1);
    }
  }
  void close(){
    if(read){check(tape.ptr<=tape.bytes.size()*8+prec,"short frame");return;}
    ++tape.pending;tape.emit(lo>=quarter);
  }
  // Integrate over the same open transducers as Fibre::walk, on the fly.
  int marginal(const State& m,Rule rule,Decision& x){
    Fibre::Leg a[2];
    bool one=m.s.same;
    if(!one){
      U mid=Fibre::prior_edge(m.prior);
      a[0].put(0,mid);a[1].put(mid,1u<<Fibre::B);
    }
    for(int j=0;j<16;j++){
      int first=!one && a[0].h>a[1].h;
      auto& s=a[first];auto& t=a[1-first];
      U v=s.vol,w=one?0:t.vol;
      int gap=one?0:t.h-s.h;
      auto edge=[&](int h,int q){
        return Distribution{m.law(j),h?m.s.shift[j]:0,0,1}.edge(a[h].vol,q);
      };
      auto mix=[&](int q){
        U f=edge(first,q),g=one?0:edge(1-first,q);
        return W(q)+ratio(vol()-N,f,g,v,w,gap);
      };
      int idx=x.y[j]&Mask;
      if(read){
        int low=0,high=N;
        while(low+1<high){
          int mid=(low+high)/2;
          if(mix(mid)<=code-lo)low=mid;else high=mid;
        }
        idx=low;
        x.y[j]=canonical(idx);
      }
      commit(mix(idx),mix(idx+1));
      for(int h=0;h<(one?1:2);h++){
        U l=edge(h,idx),r=edge(h,idx+1);a[h].put(l,r);
      }
    }
    int odds=m.odds(x.y);
    if(one)x.path=0;
    else if(separate(rule)||m.split(rule,odds,x.y)){
      int h=a[0].h>a[1].h;
      U v=a[h].vol,w=a[1-h].vol;
      int gap=a[1-h].h-a[h].h;
      W cut=1+ratio(vol()-2,h?0:v,h?w:0,v,w,gap);
      if(read)x.path=code-lo>=cut;
      if(x.path)commit(cut,vol());else commit(0,cut);
    }else x.path=odds<0;
    return odds;
  }
};

void run(bool read,int prec,const std::string& inputPath,const std::string& outputPath){
  std::ifstream src(inputPath,std::ios::binary);std::ofstream output(outputPath,std::ios::binary);
  check(src && output,"open file");
  Header hdr{};
  if(read){
    char tag[4];
    src.read(tag,4);
    check(src&&std::string(tag,4)==(prec==32?"MX32":"MX40"),"precision tag");
    std::string head="E3V1";
    char rest[12];src.read(rest,12);check(src.good(),"header");
    head.append(rest,12);
    std::istringstream in(head);hdr.read(in);
  }else hdr.read(src);
  check(hdr.rule==Rule::ffreeze,"expected frozen input");
  // The reserved, distinct magic changes the version without adding bits.
  if(!read){hdr.write(output);output.seekp(0);output.write(prec==32?"MX32":"MX40",4);output.seekp(16);}
  auto [w,h,fps,n,qp,profile]=hdr;
  Plane planes[]={Plane(w,h),Plane(w/2,h/2),Plane(w/2,h/2)};
  W blocks=0;
  long double info=0;
  for(int i=0;i<n;i++){
    W l=0;
    for(int j=0;j<4;j++){
      int a=src.get();check(a>=0,"frame length");l=l*256+a;
    }
    Data frame(l);src.read(reinterpret_cast<char*>(frame.data()),l);check(src.good(),"frame payload");
    Fibre::Reader f;
    Sink ac(prec,read,read?std::move(frame):Data{});
    if(!read)f.start(std::move(frame));
    for(int c=0;c<3;c++){
      auto& p=planes[c];Rule rule=c?Rule::pair:Rule::meet;
      for(int y=0;y<p.h;y+=4)for(int x=0;x<p.w;x+=4){
        auto s=p.prepare(x,y,steps[(qp-22)/5],i==0);
        State m(s,p.ctx[s.ctx]);
        Decision a;
        if(!read)f.decode(m,rule,a);
        int d=ac.marginal(m,rule,a);
        Fibre::Plan plan;
        Fibre::make(m,rule,a,d,1,plan);
        info+=plan.exact();
        auto block=m.render(rule,a,d);
        writeblock(p.cur,p.w,x,y,block);
        m.update(rule,a,d);++blocks;
      }
      if(read)output.write(reinterpret_cast<const char*>(p.cur.data()),p.cur.size());
      p.finish();
    }
    ac.close();
    if(!read){
      f.finish();
      W size=ac.tape.bytes.size();
      for(int j=3;j>=0;j--)output.put(char(size>>(8*j)));
      output.write(reinterpret_cast<const char*>(ac.tape.bytes.data()),size);
    }
  }
  check(src.get()==EOF,"unused bytes");
  output.close();check(output.good(),"write error");
  std::cout<<std::setprecision(20)<<blocks<<" "<<info<<"\n";
}
}
int main(int argc,char**argv)try{
  init();
  check(argc==5,"encode|decode 32|40 src dest");
  int prec=std::stoi(argv[2]);
  check(prec==32||prec==40,"precision");
  bool read=std::string(argv[1])=="decode";
  run(read,prec,argv[3],argv[4]);return 0;
}catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
