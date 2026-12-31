#pragma once
// Reading a table of labeled observations only. No bitstream operations.
#include <bits/stdc++.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <fcntl.h>
#include <unistd.h>
using namespace std;
#define CM_TRAINER 1
#include "../meta/E10Probability.h"
#include "../meta/family.h"
namespace old_ { 
#include "../meta/q1_data.h"
}
namespace new_ {
#include "../meta/data.h"
}
inline uint16_t word(const unsigned char*p){uint16_t v;memcpy(&v,p,2);return v;}
inline unsigned project(int raw,int v){return e10::oddsRow(raw,clamp(v+194,0,384)>>2);}
#include "../meta/m30.h"
struct File {
 size_t size,pos=0;
 const unsigned char *start;
 explicit File(string p){
  int fd=open(p.c_str(),O_RDONLY);if(fd<0)throw runtime_error(p);
  struct stat st;int r=fstat(fd,&st);assert(!r&&st.st_size>=0);size=st.st_size;
  start=size?(const unsigned char*)mmap(nullptr,size,PROT_READ,MAP_PRIVATE,fd,0):nullptr;
  assert(start!=MAP_FAILED);close(fd);if(size)madvise((void*)start,size,MADV_SEQUENTIAL);
 }
 const unsigned char* next(size_t k){assert(k+pos<=size);pos+=k;return start+pos-k;}
 unsigned byte(){return *next(1);}
 bool end()const{return pos==size;}
 ~File(){if(size)munmap((void*)start,size);}
};
struct Table{
 int g,cap,bits,n;int col[18],score[18][4][64];bool pre[18],active[18][4];
 void init(string file,bool alt){
  ifstream f("meta/"+file);f>>g>>cap>>bits>>n;assert(f&&n<=18);
  for(int j=0;j<n;j++){
   int dir[4],step,z;f>>col[j]>>dir[0]>>dir[1]>>dir[2]>>dir[3]>>step>>z;
   assert(col[j]>=0&&col[j]<(alt?new_::W[g]:old_::W[g]));
   pre[j]=(alt?new_::kind[g][col[j]]:old_::kind[g][col[j]])==0;
   for(int b=0;b<64;b++){int q;f>>q;assert(f&&q>=0&&q<(1<<bits));
    for(int k=0;k<4;k++){score[j][k][b]=dir[k]*step*(q-z);active[j][k]=dir[k]!=0;}
   }
  }
 }
 int row(const unsigned char*x,int raw,int &reads,int *scale=nullptr)const{
  int s=0;int task=x[6],flags=x[7],mx=flags&2?cap:n;
  reads=0;assert(task<4);
  for(int j=0;j<mx;j++){
   if(!active[j][task]||(!(flags&1)&&pre[j]))continue;
   int b=x[col[j]+8];assert(b<64);s+=score[j][task][b];++reads;
  }
  if(scale)*scale=clamp(s+194,0,384)/4-48;
  return int(project(raw,s));
 }
};
static Table n4,n5,qs[2],qv[2];
static int8_t W4[1362][4][2726];
static uint16_t probs[97][512];
static double price[2][512];
inline int odds(int base,int delta){return probs[clamp(delta+48,0,96)][base];}
inline int cut(int delta,int d){return delta<0?-((-delta+d/2)/d):(delta+d/2)/d;}
inline double paid(int y,int row){return price[y][row];}
void init(){
 n4.init("N4_final_Wide",false);n5.init("N5_final_Free",false);
 qs[0].init("Q06_final_Fine",true);qs[1].init("Q14_final_Balance",true);qv[0].init("Q06_final_Positive",true);qv[1].init("Q14_final_Positive",true);
 ifstream w("meta/edges.txt");int i,j,k,v,n=0;
 while(w>>i>>j>>k>>v){assert(v&&abs(v)<=48&&i>=0&&i<1362&&j>=0&&j<4&&k>=0&&k<2726);W4[i][j][k]=v;++n;}
 assert(n==4608);
 for(int r=0;r<512;r++){
  price[1][r]=-log2((2.*r+1)/1024);price[0][r]=-log2((1023.-2*r)/1024);
  for(int x=0;x<97;x++)probs[x][r]=e10::oddsRow(r,x);
 }
}
struct Case{
 string name;int frames,bits;array<string,7>file;
 bool read(istream&f){if(!(f>>name>>frames>>bits))return false;for(auto&x:file)f>>x;assert(f);return true;}
};
struct Event {
 int c,y,raw,g,part,ref,row[2],h[4],taps[4],delta,position;
};
struct Check{long long n=0,loads=0,changed=0;};
static Check check[2][8];
struct Record {uint16_t t,r,a,b;uint8_t stage,task;};
static_assert(sizeof(Record)==10);
void extract(const Case&k,ostream&out){
 File seq(k.file[0]),bank(k.file[1]),n1(k.file[2]),ax(k.file[3]),gt(k.file[4]),luma(k.file[5]),lfnst(k.file[6]);
 int frame=0;
 while(!seq.end()){
  assert(seq.byte()==255);int pos=0;++frame;
  while(true){
   int type=seq.byte();if(type==254)break;
   if(type>=1&&type<=3){seq.next(type==1?48:type==2?42:32);continue;}
   if(type>=64&&type<=96){seq.next((type-64+7)/8);continue;}
   assert(type==0);auto*s=seq.next(4),*q=bank.next(14);
   uint16_t code=word(s);int c=code&2047,raw=word(s+2),old=word(q+8),role=q[13];
   assert(code==word(q)&&raw==word(q+2)&&c<1362&&raw<512&&old<512&&role<=20&&(code>>11)<=1);
   int g=st2::family[c],y=old,z=old,task=role;
   if(role<4){
    N1Row r;memcpy(&r,n1.next(92),92);assert(r.code==code&&r.raw==raw);
    y=z=priorScore(r,role);
   }else if(role>=10&&role<=16){
    int id=role<13?4:5,reads=0;auto*x=(id==4?ax:gt).next(old_::W[id]+8);
    assert(word(x)==code&&word(x+2)==raw&&word(x+4)==old&&x[6]+(id==4?10:13)==role);
    y=z=(id==4?n4:n5).row(x,raw,reads);
   }else if(g==6||g==14){
    int d=g==14;auto*x=(d?lfnst:luma).next(new_::W[d+2]+8);
    assert(role==20&&word(x)==code&&word(x+2)==raw&&word(x+4)==old&&x[6]<4);
    int j=4*d+x[6],r1,r2;y=qs[d].row(x,raw,r1);z=qv[d].row(x,raw,r2);task=20+j;
    for(int m=0;m<2;m++){auto &a=check[m][j];a.n++;a.loads+=(m?r2:r1);a.changed+=((m?z:y)!=raw);}
   }else if(role==20){
    static int rem[20]={-1,-1,-1,-1,-1,-1,-1,28,29,-1,-1,30,31,-1,-1,32,33,34,35,36};
    task=rem[g];assert(task>=0);if(g==12)assert(y==raw&&z==raw);
   }
   Record v{code,uint16_t(raw),uint16_t(y),uint16_t(z),uint8_t(pos<4?pos:4),uint8_t(task)};
   out.write((char*)&v,sizeof v);++pos;
  }
  assert(pos);
 }
 assert(frame==k.frames&&bank.end()&&n1.end()&&ax.end()&&gt.end()&&luma.end()&&lfnst.end()&&out);
}
template<class F> void visit(const Case&k,F&&fn){
 File stream("work/"+k.name+".obs");
 int hist[4]={},pos=-1,frames=0;
 while(!stream.end()){
  Record x;memcpy(&x,stream.next(sizeof x),sizeof x);
  if(!x.stage){fill_n(hist,4,0);pos=0;frames++;}
  assert(x.stage==min(4,pos));
  Event e{};e.c=x.t&2047;e.y=x.t>>11;e.raw=x.r;e.row[0]=x.a;e.row[1]=x.b;e.g=st2::family[e.c];e.part=x.task;e.position=pos++;
  for(int j=0;j<4;j++){e.h[j]=hist[j];e.taps[j]=W4[e.c][j][hist[j]];e.delta+=e.taps[j];}
  e.delta=clamp(e.delta,-48,48);fn(e);
  for(int j=3;j;j--)hist[j]=hist[j-1];
  hist[0]=2+2*e.c+e.y;
 }
 assert(frames==k.frames);
}

