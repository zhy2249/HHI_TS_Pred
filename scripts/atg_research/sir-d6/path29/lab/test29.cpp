#include "affine28.hpp"
#include "label28.hpp"
#include "sse28.hpp"
namespace profiles29{
using namespace quick28;
struct Book{
 unsigned axis,ex,k;
 vector<int8_t> offsets;vector<uint8_t> key;
};
struct Event{
 int score=0,u=512,s=0,slot=0,y=0;
 int at(int a,int d)const{return u==512?512:step28::row(u,score+(a?4*s:256)*d);}
};
void run(){
 const string part="select";auto ls=files(part);
 step28::Table<160,8,true>model;model.load("path28/work/Lite28.bin",7783827563618779414ULL);
 ifstream in("path29/work/mode.i8",ios::binary);assert(in);
 vector<Book>bks;
 while(in.peek()!=EOF){
  auto&b=bks.emplace_back();b.axis=in.get();b.ex=in.get();b.k=in.get();
  assert(b.axis<2&&b.ex<2&&b.k>0&&b.k<=9&&(!b.ex||!(b.k&(b.k-1))));
  b.offsets.resize(b.k*160);in.read((char*)b.offsets.data(),b.offsets.size());
  if(!b.ex){b.key.resize(587);in.read((char*)b.key.data(),b.key.size());for(int t:b.key)assert(t<b.k);}
  assert(in);
  for(int t=0;t<b.k*160;t++){int v=model.items[t%160].correction[b.axis]+4*b.offsets[t];assert(-128<=v&&v<=127);}
 }
 assert(bks.size()==36);
 vector<int>offset(ls.size()+1);string line;
 ifstream fd("path29/tables/select_meta.csv");getline(fd,line);
 int pos=-1,previous=-1,frame=0;
 while(getline(fd,line)){int i,f;assert(sscanf(line.c_str(),"%d,%d",&i,&f)==2);
  if(i!=previous){pos++;assert(pos<ls.size()&&ls[pos].id==i);previous=i;offset[pos+1]=offset[pos];frame=0;}
  assert(f==frame++);offset[pos+1]++;
 }
 assert(pos+1==ls.size()&&offset.back()==587);
 vector<string>all(ls.size());double start=omp_get_wtime();
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<ls.size();i++){
  auto&m=ls[i];Source d(m,part);step28::Chain<8,true>h;int frame=0;
  ostringstream out;out<<setprecision(14);
  for(int j=0;j<int(d.x.n);){
   auto&v=d.x[j];int k=j+1;while(k<d.x.n&&d.x[k].seq==v.seq)k++;
   assert(int(v.seq)==frame);h.reset();vector<Event>rows;rows.reserve(k-j);Measure base;
   for(int t=j;t<k;t++){
    auto&e=d.x[t];auto&x=rows.emplace_back();x.y=e.y;
    if(e.role!=37){
     x.u=e.u;x.s=d.score[t];x.slot=model.slot[e.c];auto&r=model.get(e.c);int side=d.signedSum[t];
     quick28::Input f;f.set(e.u,x.s,side,e.extra.quality,e.lw,e.lh,e.depth,e.phase,e.mode,e.plane,e.skip,e.merge);
     int16_t state[8];memcpy(state,h.h,16);x.score=64*x.s;
     for(int z=0;z<8;z++)x.score+=((state[z]+4)>>3)*r.w[z]+int(f.x[z])*r.correction[z];
     auto backup=h;unsigned q=h.predict(r,e.u,x.s,side,e.extra.quality,e.lw,e.lh,e.depth);
     assert(q==x.at(0,0));h.apply(r,e.y,x.s);
     if((t&255)==0){for(auto&b:bks){
      int p=b.ex?(t/256%b.k):b.key[offset[i]+frame];int off=b.offsets[p*160+x.slot];
      auto tmp=backup;auto r1=r;r1.correction[b.axis]+=4*off;
      unsigned v1=tmp.predict(r1,e.u,x.s,side,e.extra.quality,e.lw,e.lh,e.depth);
      tmp.apply(r1,e.y,x.s);assert(x.at(b.axis,off)==v1&&!memcmp(h.h,tmp.h,16));
     }}
    }
    base.post(x.at(0,0),x.y,j==0,x.u==512);
   }
   base.flush();
   int id=0;
   for(auto&b:bks){
    int p=b.ex?0:b.key[offset[i]+frame],last=b.ex?b.k:p+1;
    long long best=LLONG_MAX;double minCost=1.e30,grossCost=0;int which=-1;
    for(int s=p;s<last;s++){
     Measure w;auto a=&b.offsets[s*160];
     for(auto&x:rows)w.post(x.at(b.axis,a[x.slot]),x.y,j==0,x.u==512);
     w.flush();minCost=min(minCost,w.cost);
     if(w.total<best){best=w.total;which=s;grossCost=base.cost-w.cost;}
    }
    const int price=b.ex?__builtin_ctz(b.k):0;
    bool fallback=b.ex&&best+price>=base.total;
    out<<m.id<<','<<frame<<','<<id++<<','<<which<<','<<base.total<<','<<best<<','<<(fallback?base.total:best)<<','<<(b.ex?1+(!fallback)*price:0)<<','<<price<<','<<base.cost-minCost<<','<<grossCost<<'\n';
   }
   frame++;j=k;
  }
  assert(offset[i]+frame==offset[i+1]);all[i]=out.str();if(i%4==0)cerr<<i<<' '<<omp_get_wtime()-start<<endl;
 }
 string res="i,frame,id,choice,base,best,payload,header,index,ideal,realChoiceNominal\n";for(auto&s:all)res+=s;
 p5::save5("path29/tables/ticket.csv",res.data(),res.size());
}
}
int main(){setup();profiles29::run();}
