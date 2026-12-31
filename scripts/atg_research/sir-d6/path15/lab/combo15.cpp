#include "source15.hpp"
namespace read15{
struct Code{
 string label;
 int mode;
 vector<uint16_t> ids;
 vector<int8_t> weights;
 vector<uint8_t> exp;
 int width;
 void read(string tag){
  label=tag;auto b=tag.rfind('_');int k=stoi(tag.substr(tag.rfind('_',b-1)+1));
  vector<string>v={"shared","signal","state","blend","later","marginal","double","full","physical","cover"};
  for(mode=0;mode<10&&tag.find("_"+v[mode]+"_")==string::npos;mode++){}
  assert(mode<10);width=mode==9?32:mode==8?24:mode==1?8:mode>=6?8*(mode-2):16;
  ifstream f("path15/work/"+tag+".head",ios::binary);
  ids.resize(1424);weights.resize((k+1)*width);exp.resize(k+1);
  if(k<256){for(auto&t:ids)t=f.get();}else f.read((char*)ids.data(),2848);
  f.read((char*)exp.data(),k+1);f.read((char*)weights.data(),weights.size());
  assert(f&&f.peek()==EOF&&*max_element(ids.begin(),ids.end())<=k);
 }
 inline int update(int n,const int16_t*a,int sum,int record)const{
  int id=ids[n];const int8_t*w=weights.data()+id*width;int dst=0;
  auto dot=[](const int8_t*w,const int16_t*u,int k){int s=0;for(int i=0;i<k;i++)s+=int(w[i])*u[i];return s;};
  switch(mode){
  case 0:dst=dot(w,a,16);break;
  case 1:dst=dot(w,a+32,8);break;
  case 2:dst=dot(w,a+16,16);break;
  case 3:dst=dot(w,a+32,8)+dot(w+8,a+16,8);break;
  case 4:dst=dot(w,a+32,8)+dot(w+8,a+24,8);break;
  case 5:dst=dot(w,a+32,8)+dot(w+8,a+8,8);break;
  case 8:dst=dot(w,a+32,8)+dot(w+8,a+16,16);break;
  case 9:dst=dot(w,a+32,8)+dot(w+8,a+8,8)+dot(w+16,a+16,16);break;
  default:dst=dot(w,a,width);break;
  }
  int64_t total=sum+int64_t(dst)*(1<<exp[id]);
  int pred=clamp(int((total+128)>>8),-4096,4096);
  return forecast11::project11(record,pred);
 }
};
template<int F>void test(string file,string name,const vector<Code>&heads){
 auto a=files("select");vector<string>txt(a.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int j=0;j<int(a.size());j++){
  auto&m=a[j];Input d(m);Engine<F>p;p.load(name);
  vector<double>fees(heads.size()),ep(heads.size());vector<uint64_t>hash(heads.size());
  double bits=0,ep0=0;
  auto digest=d.flow(p,[&](auto&u,const Event&e,const Side&s,int q,int y,int){
   alignas(32)int16_t z[40]{};int sum=0;
   if(!u.word.pass()){
    auto g=u.adapt.slots[0];sum=correction(u,g);
    _mm256_store_si256((__m256i*)z,g);_mm256_store_si256((__m256i*)(z+16),coords(u));
    _mm_store_si128((__m128i*)(z+32),_mm256_castsi256_si128(current(u,e)));
   }
   bits+=price[q][y];if(e.role==37)ep0+=price[q][y];
   for(int k=0;k<int(heads.size());k++){
    int r=u.word.pass()?q:heads[k].update(u.word.id,z,sum,u.record);
    hash[k]=hash[k]*11400714819323198485ULL+r;
    fees[k]+=price[r][y];if(e.role==37)ep[k]+=price[r][y];
   }
  });
  ostringstream out;out<<setprecision(16);
  for(int k=0;k<int(heads.size());k++)
   out<<m.id<<','<<heads[k].label<<','<<bits<<','<<digest<<','<<ep0<<','<<fees[k]<<','<<ep[k]<<','<<hash[k]<<'\n';
  txt[j]=out.str();
 }
 string r="i,tag,base,basehash,ep0,bits,ep,hash\n";for(auto&l:txt)r+=l;
 p5::save5("path15/tables/"+file+".csv",r.data(),r.size());
}
}
int main(int argc,char**argv){
 setup();assert(argc>=4);
 string tag=argv[2];vector<read15::Code>h(argc-3);for(int j=3;j<argc;j++){string code=argv[j];assert(code.find(tag+"_")==0);h[j-3].read(code);}
 string name=tag.substr(0,tag.find('_'));int f=stoi(tag.substr(tag.find('_')+1));
 if(f==8)read15::test<8>(argv[1],name,h);
 else if(f==40)read15::test<40>(argv[1],name,h);
 else {assert(!f);read15::test<0>(argv[1],name,h);}
}
