#include "measure18.hpp"
#include "run18.hpp"
using namespace direct18;
struct Skip : Wave{
 int mode=0;
 U high[49]{};
 bool on=false,opening=false,chain=false;
 uint64_t acted=0,saved=0,inside=0;
 const Event* ev=nullptr;const Side* node=nullptr;
 void reset(){
  Wave::reset();on=false;opening=false;chain=false;
 }
 int query(const Event&e,const Side&s){
  assert(!ev);ev=&e;node=&s;
  int t=e.role!=37?e.role:37+epkind(s.line);
  int b=e.role==37?7:max(0,len(min(int(e.r),511-e.r))-1);assert(b<=7);
  opening=!hist.ongoing&&!chain;
  on=opening&&(high[t]>>b&1);
  if(!on&&!chain)return Wave::query(e,s);
  acted+=on;inside+=chain;
  if(mode==1){assert(!chain);Wave::query(e,s);}
  return e.role==37?512:e.r;
 }
 void cheap_update(int y){
  auto&e=*ev;auto&s=*node;
  int id=e.role==37?1363+ep_site(s.line):e.c;
  int j=net.alias[id]&511;
  // Keep a first-order approximation to the reset. No current input, drive or model tap is read.
  int a=(net.palette[j]>>(4*y))&15;
  auto m=Instance<false>::get4(net.event[2*j+y]);
  auto v=_mm_shuffle_epi8(_mm_loadu_si128((const __m128i*)net.lut[a][0]),m);
  auto w=_mm_shuffle_epi8(_mm_loadu_si128((const __m128i*)net.lut[a][1]),m);
  auto u=_mm256_slli_epi16(_mm256_cvtepi8_epi16(v),3);
  auto z=_mm256_slli_epi16(_mm256_cvtepu8_epi16(w),7);
  auto d=_mm256_sub_epi16(_mm256_loadu_si256((const __m256i*)state.h),u);
  _mm256_storeu_si256((__m256i*)state.h,_mm256_add_epi16(u,_mm256_mulhrs_epi16(z,d)));
 }
 void commit(int y){
  if((!on&&!chain)||mode==1){Wave::commit(y);ev=nullptr;return;}
  auto&e=*ev;auto&s=*node;
  bool cont=which(e)>=0&&y&&s.val[12]<7;
  bool surprised=e.role==37||((e.r>>8)!=y);
  if(mode==2){chain=cont;saved++;ev=nullptr;return;}
  assert(on&&!chain&&opening);
  if(mode==5||mode==6||cont||surprised){
   Wave::query(e,s);
   if(mode==5&&!cont)Wave::Base::commit(y);
   else if(mode==6&&!cont){filter.write(row,record,y,false);adapt.observe(t,y);edge.push<0>(t,record,y);}
   else Wave::commit(y);
  }else{
   saved++;
   if(mode==4)cheap_update(y);
   if(mode==7)edge.push<0>(e.role,e.r,y);
  }
  ev=nullptr;
 }
};
int main(int argc,char**argv){
 assert(argc>=3);setup();auto ss=files("select");
 string name=argv[1];vector<array<U,49>>masks(5);
 ifstream in("path19/work/rules.dat",ios::binary);in.read((char*)masks.data(),49*masks.size());assert(in&&in.peek()==EOF);
 vector<string>lines(ss.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int k=0;k<int(ss.size());k++){
  Study d(ss[k],"select");ostringstream o;o<<setprecision(17);
  for(int n=1;n<argc;n++){
   int code=n==1?0:stoi(argv[n]);int mask=code/10,mode=code%10;
   Skip p;p.prepare(".");p.mode=mode;
   if(code)std::copy(masks.at(mask).begin(),masks.at(mask).end(),p.high);
   Measure m;int fr=0;
   auto h=d.visit(p,[&](auto&u,const Event&e,const Side&,int frame,int q,int y){
    if(frame!=fr){if(fr)m.flush();fr=frame;}
    m.post(q,y,frame==1,e.role==37);
   });
   m.flush();assert(!p.chain&&!p.hist.ongoing);
   o<<ss[k].id<<','<<code<<','<<d.x.n<<','<<p.acted<<','<<p.inside<<','<<p.saved<<','<<h<<','<<m.cost<<','<<m.total<<','<<m.first<<','<<m.ep<<'\n';
  }
  lines[k]=o.str();cerr<<k<<endl;
 }
 string s="i,code,n,acted,inside,saved,hash,cost,payload,first,ep\n";
 for(auto&v:lines)s+=v;p5::save5("path19/tables/"+name+".csv",s.data(),s.size());
}
