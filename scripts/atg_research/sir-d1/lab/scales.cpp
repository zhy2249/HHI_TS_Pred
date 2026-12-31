#include "observations.hpp"
int vals[354*64];
int older(File&data,const Event&e){
 int kind=data.byte();
 while(kind>32){
  if(kind==253)data.next(12);else assert(kind==250||kind==251||kind==252);
  kind=data.byte();
 }
 auto*v=data.next(6+3*kind);
 int z=word(v);assert((z&511)==e.raw&&((z>>9)&1)==e.y);
 int sc=(int16_t)word(v+4);
 for(int b=0;b<kind;b++){int key=word(v+6+3*b);assert(key<354*64);sc+=int(v[8+3*b])*vals[key];}
 return clamp(sc+194,0,384)/4-48;
}
void run0(const Case&k,const string&p0){
 unique_ptr<File> u;
 if(p0!="-"){
  u.reset(new File(p0));auto*x=u->next(33);assert(!memcmp(x,"CMTRACE1",8)&&x[16]==3);
 }
 File split(k.file[2]),ax(k.file[3]),gt(k.file[4]),luma(k.file[5]),lfnst(k.file[6]);
 ofstream out("work/"+k.name+".sc",ios::binary);long long unknown=0,n=0;
 visit(k,[&](const Event&e){
  int j=e.part;int v=u?older(*u,e):127;
  int read=0;int a=v,b=v;
  if(j<4){
   N1Row r;memcpy(&r,split.next(92),92);int s=0;
   for(int t=j?30:0;t<(j?56:30);t++){
    const auto&z=priorN1[t];int h=r.adr[z.i];
    if(h!=255){assert(h<64);s+=z.x[h]*(j<2?z.m1:j==2?z.m2:z.m3);}
   }
   a=b=clamp(s+194,0,384)/4-48;
  }else if(j>=10&&j<=16){
   int id=j<13?4:5;auto*x=(id==4?ax:gt).next(old_::W[id]+8);
   (id==4?n4:n5).row(x,e.raw,read,&a);b=a;
  }else if(j>=20&&j<=27){
   int id=int(j>=24);auto*x=(id?lfnst:luma).next(new_::W[2+id]+8);
   qs[id].row(x,e.raw,read,&a);qv[id].row(x,e.raw,read,&b);
  }else if(e.g==12)a=b=0;
  if(v!=127&&!(j<4||(j>=10&&j<=16)||(j>=20&&j<=27)))assert(odds(e.raw,v)==e.row[0]);
  if(a!=127){assert(odds(e.raw,a)==e.row[0]&&odds(e.raw,b)==e.row[1]);}else unknown++;
  n++;out.put(char(a));out.put(char(b));
 });
 if(u){assert(u->byte()==253);u->next(12);assert(u->byte()==254);u->next(8);assert(u->end());}
 assert(out&&split.end()&&ax.end()&&gt.end()&&luma.end()&&lfnst.end());
 cout<<k.name<<','<<n<<','<<n-unknown<<','<<unknown<<'\n';
}
int main(){
 init();ifstream f("work/list.txt"),paths("work/r1.txt"),v("meta/r1.txt");
 for(int &z:vals){v>>z;assert(v);}
 cout<<"case,n,known,missing\n";Case k;string name,file;int n=0;
 while(k.read(f)){paths>>name>>file;assert(paths&&name==k.name);run0(k,file);if(++n%8==0)cerr<<n<<endl;}
 assert(n==64);
}
