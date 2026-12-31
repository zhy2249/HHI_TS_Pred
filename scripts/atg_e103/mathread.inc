namespace pricecheck {
struct Read {
 int policy=0;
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
   unsigned lps=split103(range,p,policy);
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
}



