from eighteen import *
def pop(v,s,e,new):
 i=v.index(s);j=v.index(e,i);return v[:i]+new+v[j:]
def gen():
 s=(lab17/'small17.hpp').read_text().replace('namespace pack17','namespace test18')
 s=s.replace(' int token=',' int token=') # retain legacy order before comparing
 s=s.replace('template<bool Lite>struct ArcCore',r'''struct Carrier{
  alignas(32)int16_t V[1536][16]{};
  inline __m256i expand(int i)const{return _mm256_load_si256((const __m256i*)V[i]);}
  template<class Net>void init(const Net&p){for(int i=0;i<1536;i++)_mm256_store_si256((__m256i*)V[i],p.expand(i));}
  void take(const string&key){
   if(key[0]=='V'){ifstream z("path18/work/"+key+".exp",ios::binary);z.read((char*)V,sizeof V);assert(z&&z.peek()==EOF);return;}
   ifstream f("path18/work/"+key+".map",ios::binary);
   int n=stoi(key.substr(1)),scale=stoi(key.substr(key.find("_")+1));
   vector<int>v(1536);
   for(int&x:v){x=f.get();if(n>256)x+=256*f.get();assert(x>=0&&x<n);}
   vector<int8_t>t(n*16);f.read((char*)t.data(),n*16);assert(f&&f.peek()==EOF);
   for(int i=0;i<1536;i++)for(int j=0;j<16;j++)V[i][j]=int16_t(scale*t[v[i]*16+j]);
  }
};
template<bool Lite>struct ArcCore''')
 s=s.replace(' ArcData<Lite> net;',' ArcData<Lite> net;\n Carrier carrier;').replace('net.expand(word.in','carrier.expand(word.in')
 s=s.replace('  map.load(root,edgecheck);','  this->carrier.init(this->net);\n  map.load(root,edgecheck);')
 s=s.replace(' void enter(const Spot&s)',r''' void action(string key){
  stringstream fp(key);string s;
  while(getline(fp,s,'+')){
   if(s=="ref")continue;
   if(s[0]=='I'||s[0]=='V')this->carrier.take(s);
   else{
    ArcData<true>dat{};dat.read9("path18/work/"+s+".dat",0);
    if(s[0]=='W'||s[0]=='Q')
     for(int i=0;i<384;i++)memcpy(this->net.records[i].write,dat.records[i].write,32);
    else if(s[0]=='P'){
     for(int i=0;i<384;i++)memcpy(this->net.records[i].prior,dat.records[i].prior,16);
     for(int i=0;i<1424;i++)this->net.alias[i]=(this->net.alias[i]&8191)|(dat.alias[i]&~8191);
    }
    else if(s[0]=='L')this->net.lift=dat.lift;
    else if(s[0]=='C')memcpy(this->net.code,dat.code,3072);
    else if(s[0]=='M')memcpy(this->net.move,dat.move,2304);
    else if(s[0]=='T'){
     memcpy(this->net.rest,dat.rest,sizeof dat.rest);memcpy(this->net.exp,dat.exp,sizeof dat.exp);
    }
    else assert(false);
   }
  }
 }
 void enter(const Spot&s)''')
 put(lab18/'probe18.hpp',s)
 head=(lab17/'active17.cpp').read_text().split('struct Slot{')[0]
 head=head.replace('clock17.hpp','flows17.hpp')
 put(lab18/'measure18.hpp','#pragma once\n'+head)
if __name__=='__main__':gen()
