namespace pricecheck {
struct Read {
 const vector<uint8_t>& bytes;
 uint32_t value=0,range=510;
 unsigned cur=0;
 int shift=-8;
 explicit Read(const vector<uint8_t>&src):bytes(src){
    value=uint32_t(bytes.at(cur++))<<8;
    value+=bytes.at(cur++);
 }
 void consume(unsigned n){
   value<<=n;
   shift+=int(n);
   if(shift>=0){value+=uint32_t(bytes.at(cur++))<<shift;shift-=8;}
 }
 unsigned bypass(){
   consume(1);
   if(value<(range<<7))return 0;
   value-=range<<7;return 1;
 }
 unsigned fixed(int n){
   unsigned k=0;
   while(n-->0)k=2*k+bypass();
   return k;
 }
 unsigned regular(unsigned p){
   unsigned lps=1+(range*min(p,511-p))/512;
   unsigned top=range-lps;
   bool rare=value>=(top<<7);
   if(rare)value-=top<<7;
   unsigned block=rare?lps:top;
   unsigned n=0;
   if(rare){while(block<256&&n<6){block*=2;++n;}}else if(block<256){block*=2;n=1;}
   range=block;
   consume(n);
   return (p>>8)^unsigned(rare);
 }
 void end()const{
    verify(value>=((range-2)<<7),"terminal bit");
    verify(cur==bytes.size(),"unconsumed bytes");
    verify(((unsigned(bytes.at(cur-1))<<(8+shift))&255u)==128u,"terminal padding");
 }
};
inline int transform(unsigned q,unsigned r,int code){
 if(code<0)return int(q);
 if(code<8)return row(q,(code%2?1:-1)*(2<<(code/2)));
 if(code<14)return clamp(int(q)+((int(q)-256)*((code%2?1:-1)*(1<<((code-8)/2))))/8,0,511);
 if(code==14)return int(r);
 return clamp(2*int(q)-int(r),0,511);
}
inline void test(const vector<slice11::Event>&events,const string&root,const string&name,int frame,ofstream&log){
 for(std::string id:{"empty","bias","syntax","width","context","checked"}){
   auto bytes=take<uint8_t>(root+"/active11_"+id+"/"+name+"/"+to_string(frame)+".rbsp");
   Read b(bytes);
   unsigned count=0;
   while(b.bypass()){++count;verify(count<=20,"too many choices");}
   const int m=id=="context"?1362:20;
   vector<int> options(m,-1);int last=-1;
   for(unsigned p=0;p<count;++p){
      int group=int(b.fixed(m==20?5:11));
      verify(group>last&&group<m,"invalid order");
      options[group]=b.fixed(id=="bias"?3:4);last=group;
   }
   unsigned symbols=0;
   for(const auto&e:events){
      unsigned y=0;
      if(e.c==65534)y=b.bypass();
      else{
         int k=options[m==20?e.g:e.c];
         y=b.regular(transform(e.q,e.r,k));++symbols;
      }
      if(y!=e.y)throw runtime_error(id+" truth mismatch "+name+" "+to_string(frame));
   }
   b.end();
   log<<name<<','<<frame<<','<<id<<','<<count<<','<<symbols<<','<<events.size()-symbols<<','<<bytes.size()*8<<'\n';
 }
}
}
