#include "data.hpp"
using byte0=unsigned char;
int slope0[354],ctr[354],cols[354],weights[354*64];
Table q4,q5,q6,q14;
using Rows=array<ofstream,20>;
int totals[20][4]{};
struct Block{
 int group=0,t=0,y=0,raw=0,shift=0,n=0;byte0 a[32]{};
 void push(int b,int v){assert(n<32&&(b<64||b==255));a[n++]=b;shift+=v;}
 void emit(Rows&streams){
  assert(n==width[group]&&t>=0&&t<4&&raw<512&&y<=1&&abs(shift)<30000);
  totals[group][t]++;
  uint16_t w=raw+512*y+1024*t;
  int16_t d=shift;auto&o=streams[group];o.write((char*)&w,2);o.write((char*)&d,2);o.write((char*)a,n);assert(o);
 }
 void fill1(const N1Row &z){
  int code=z.code&2047;raw=z.raw;y=z.code>>11;int role=sub(code);group=role>0;t=role?role-1:0;
  for(int i=first[group];i<first[group]+width[group];i++){
   const auto&r=priorN1[i];int m=role<2?r.m1:role==2?r.m2:r.m3;
   int b=z.adr[r.i];
   push(!m?255:b,b==255?0:m*r.x[b]);
  }
  assert(project(raw,shift)==priorScore(z,role));
 }
 void filln(const byte0*z,const Table&d,int g){
  group=g;t=z[6];raw=word(z+2);y=word(z)>>11;
  int flag=z[7],lim=flag&2?d.cap:d.n;
  for(int j=0;j<d.n;j++){
   bool work=j<lim&&d.active[j][t]&&(!d.pre[j]||(flag&1));int b=z[8+d.col[j]];
   push(work?b:255,work?d.score[j][t][b]:0);
  }
  int reads=0;assert(project(raw,shift)==d.row(z,raw,reads));
 }
 void fixed(int g,const byte0*adr,int used,bool indirect){
  group=g;
  for(int j=0;j<width[g];j++){
   int i=first[g]+j;
   if(j>=used){push(255,0);continue;}
   int key=adr[indirect?cols[i]:j];assert(key<64);push(key,slope0[i]*weights[64*i+key]-ctr[i]);
  }
 }
};
void start(Rows&out,string label){
 for(int i=0;i<20;i++)if(i!=12)out[i].open("work/"+label+to_string(i)+".data",ios::binary);
}
void take1(File&ff,Rows&out){
 while(!ff.end()){N1Row r;memcpy(&r,ff.next(92),92);Block z;z.fill1(r);z.emit(out);}
}
void taken(File&ff,Rows&out,const Table&b,int size,int g){
 while(!ff.end()){Block z;auto*p=ff.next(size);assert(st2::family[word(p)&2047]==g);z.filln(p,b,g);z.emit(out);}
}
void logcase(ofstream&o,int i,const string&k){
 for(int f=0;f<20;f++)for(int j=0;j<4;j++)if(totals[f][j])o<<i<<','<<k<<','<<f<<','<<j<<','<<totals[f][j]<<'\n';
 memset(totals,0,sizeof totals);
}
void training(){
 ifstream files("work/train.list");string k;array<string,9>sets;Rows out;start(out,"b");
 ofstream log0("tables/learn.csv");log0<<"num,case,group,task,n\n";int num=0;
 while(files>>k){
  for(auto&h:sets)files>>h;assert(files);
  File f1(sets[0]),f4(sets[3]),f5(sets[4]),f6(sets[6]),f14(sets[7]);
  take1(f1,out);taken(f4,out,q4,old_::W[4]+8,10);taken(f5,out,q5,old_::W[5]+8,13);
  taken(f6,out,q6,new_::W[2]+8,6);taken(f14,out,q14,new_::W[3]+8,14);
  for(int g:{2,3,4,5,7,8,9,11,15,16,17,18,19}){
   string path0=sets[8]+"/"+to_string(first[g])+".dat";if(access(path0.c_str(),F_OK))continue;
   File a(path0);
   while(!a.end()){
    int w=word(a.next(2)),n=w>>10;Block z;z.raw=w&511;z.y=(w>>9)&1;assert(n==width[g]||n==qbits[g]);z.fixed(g,a.next(n),n,false);z.emit(out);
   }
  }
  logcase(log0,num++,k);if(num%35==0)cerr<<"train "<<num<<endl;
 }
 assert(num==137);
}
void valid(){
 ifstream files("work/valid.list");string k;array<string,10>s;Rows out;start(out,"v");int num=0;
 ofstream log0("tables/test_index.csv"),score("tables/baseline.csv");log0<<"num,case,group,task,n\n";score<<"case,group,n,loaded,bits,base,changed,queries\n"<<setprecision(16);
 while(files>>k){
  for(auto&h:s)files>>h;assert(files);
  File f1(s[0]),f2(s[1]),f3(s[2]),f4(s[3]),f5(s[4]),f6(s[5]),v6(s[6]),v14(s[7]),bank(s[8]);
  File*old[7]={nullptr,nullptr,&f2,&f3,&f4,&f5,&f6};
  unique_ptr<File> record;if(s[9]!="-"){record.reset(new File(s[9]));auto*head=record->next(33);assert(!memcmp(head,"CMTRACE1",8)&&head[16]==3);}
  long long n[20]={},load[20]={},diff[20]={},reads[20]={};double bits[20]={},before[20]={};
  while(!bank.end()){
   auto*x=bank.next(14);int code=word(x),c=code&2047,y=code>>11,raw=word(x+2),g=st2::family[c],r=word(x+8);
   byte0 addr[32]{};int used=0;
   if(record){
    int op=record->byte();while(op>32){if(op==253)record->next(12);else assert(op==250||op==251||op==252);op=record->byte();}
    auto*v=record->next(6+3*op);assert(word(v)==raw+512*y);int d=(int16_t)word(v+4);used=op;
    for(int j=0;j<used;j++){
     int key=word(v+6+3*j);assert(key/64==first[g]+j&&slope0[key/64]==v[8+3*j]);addr[j]=key%64;d+=weights[key]*v[8+3*j];
    }
    assert(project(raw,d)==unsigned(r));
   }
   bool has=true;Block b;b.raw=raw;b.y=y;
   if(g<2){
    N1Row z;memcpy(&z,f1.next(92),92);assert(z.code==code&&z.raw==raw);b.fill1(z);r=project(raw,b.shift);
   }else if(g==6||g==14){
    int h=g==6?2:3;auto*z=(h==2?v6:v14).next(new_::W[h]+8);
    assert(word(z)==code&&word(z+2)==raw&&word(z+4)==r);
    b.filln(z,g==6?q6:q14,g);r=project(raw,b.shift);
   }else if(g==2||g==9||g==10||g==13||(g>=3&&g<=5)){
    int h=g==2?2:g==9?3:g==10?4:g==13?5:6;auto*z=old[h]->next(old_::W[h]+8);
    assert(word(z)==code&&word(z+2)==raw&&word(z+4)==r);
    if(h==4||h==5){b.filln(z,h==4?q4:q5,g);r=project(raw,b.shift);}
    else{b.fixed(g,z+8,width[g],true);assert(int(project(raw,b.shift))==r);}
   }else if(g==12){assert(r==raw);has=false;}
   else if(record){
    assert(oldGroup(g));b.fixed(g,addr,used,false);assert(int(project(raw,b.shift))==r);
   }else has=false;
   if(has){
    assert(b.group==g&&b.y==y&&b.raw==raw);b.emit(out);load[g]++;for(int i=0;i<b.n;i++)reads[g]+=b.a[i]!=255;
   }
   n[g]++;before[g]-=log2((y?2*raw+1:1023-2*raw)/1024.);
   bits[g]-=log2((y?2*r+1:1023-2*r)/1024.);diff[g]+=r!=raw;
  }
  for(auto*ff:{&f1,&f2,&f3,&f4,&f5,&f6,&v6,&v14})assert(ff->end());
  if(record){assert(record->byte()==253);record->next(12);assert(record->byte()==254);record->next(8);assert(record->end());}
  logcase(log0,num++,k);
  for(int g=0;g<20;g++)score<<k<<','<<g<<','<<n[g]<<','<<load[g]<<','<<bits[g]<<','<<before[g]<<','<<diff[g]<<','<<reads[g]<<'\n';
  if(num%16==0)cerr<<"validation "<<num<<endl;
 }
 assert(num==64);
}
int main(int argc,char**argv){
 ifstream f("meta/basis.txt"),w("meta/r1.txt");
 for(auto&x:slope0)f>>x;for(auto&x:ctr)f>>x;for(auto&x:cols)f>>x;for(auto&x:weights)w>>x;
 assert(f&&w);
 q4.init("N4_final_Wide",false);q5.init("N5_final_Free",false);q6.init("Q06_final_Positive",true);q14.init("Q14_final_Positive",true);
 string mode=argc==1?"both":argv[1];if(mode!="test")training();if(mode!="train")valid();
}
