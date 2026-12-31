struct Out {
 int policy=0;
 unsigned low=0,v=510,cached=255,queue=0;int left=23;long long k=0;
 vector<uint8_t> buf;
 void bits(unsigned n){
   k+=n;left-=int(n);
   if(left>=12)return;
   unsigned lead=low>>(24-left);
   left+=8; low&=(~0u)>>left;
   if(lead==255){queue++;return;}
   if(queue){
     unsigned carry=lead>>8;
     buf.push_back(uint8_t(cached+carry));
     while(queue>1){buf.push_back(uint8_t(255+carry));queue--;}
   }
   cached=lead&255;queue=1;
 }
 void bypass(int x){low=2*low+x*v;bits(1);}
 double regular(int x,unsigned row,Raw *z){
   unsigned lp=split103(v,row,policy),save=v;
   if(z){z->v=v;z->lps=lp;}
   unsigned u=0;
   if(unsigned(x)==(row>>8)){u=v-lp;unsigned n=u<256;v=u<<n;low<<=n;bits(n);}
   else{u=lp;unsigned n=min(6u,8u-(31u-__builtin_clz(lp)));low=(low+v-lp)<<n;v=u<<n;bits(n);}
   if(v<64||v>510)throw runtime_error("width closure");
   return log2(double(save)/u);
 }
 void finish(){
   low=(low+v-2)<<7;v=256;bits(7);
   unsigned carry=low>>(32-left);
   if(carry>1||(!queue&&carry))throw runtime_error("carry");
   if(queue)buf.push_back(uint8_t(cached+carry));
   while(queue>1){buf.push_back(uint8_t(255+carry));queue--;}
   if(carry)low-=1u<<(32-left);
   int n=25-left,p=(8-n%8)%8;
   unsigned w=(((low>>8)<<1)|1)<<p;
   for(int i=n+p;i;i-=8)buf.push_back(uint8_t(w>>(i-8)));
   if((long long)buf.size()!=(k+9)/8)throw runtime_error("size");
 }
};
template<class T>void store(const string& path,const vector<T>&x){
 ofstream f(path,ios::binary);f.write((char*)x.data(),sizeof(T)*x.size());if(!f)throw runtime_error("write error");
}



