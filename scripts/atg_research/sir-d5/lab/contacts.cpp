#include "address.hpp"
struct Joint{Token2 p;uint8_t z[30];};static_assert(sizeof(Joint)==72);
int main(){
 ifstream h("meta/basis.txt"),q("meta/r1.txt");
 for(int&v:slope0)h>>v;for(int&v:ctr)h>>v;for(int&v:cols)h>>v;for(int&v:weights)q>>v;assert(h&&q);
 q4.init("N4_final_Wide",false);q5.init("N5_final_Free",false);q6.init("Q06_final_Positive",true);q14.init("Q14_final_Positive",true);
 ifstream src("work/old.txt");ofstream info("tables/contact.csv");info<<"case,count,matched,address_reads\n";
 string k;
 while(src>>k){
  string s[8];for(auto&v:s)src>>v;assert(src);
  File f1(s[0]),f2(s[1]),f3(s[2]),f4(s[3]),f5(s[4]),f6(s[5]),v6(s[6]),v14(s[7]);
  File in("work/"+k+".rich");File*old[7]={nullptr,nullptr,&f2,&f3,&f4,&f5,&f6};
  ofstream out("work/"+k+".extra",ios::binary);
  int n=0,hit=0,reads=0;
  while(!in.end()){
   Joint a{};memcpy(&a.p,in.next(sizeof(Token2)),sizeof(Token2));memset(a.z,255,30);
   int c=a.p.c;
   if(c<1362){
    ++n;int g=st2::family[c],raw=a.p.u,y=a.p.y,code=c+2048*y;
    Block b;b.raw=raw;b.y=y;bool has=true;
    if(g<2){
     N1Row z;memcpy(&z,f1.next(92),92);assert(z.code==code&&z.raw==raw);b.fill1(z);
    }else if(g==6||g==14){
     int h=g==6?2:3;auto*z=(h==2?v6:v14).next(new_::W[h]+8);
     assert(word(z)==code&&word(z+2)==raw);b.filln(z,g==6?q6:q14,g);
    }else if(g==2||g==9||g==10||g==13||(g>=3&&g<=5)){
     int h=g==2?2:g==9?3:g==10?4:g==13?5:6;auto*z=old[h]->next(old_::W[h]+8);
     assert(word(z)==code&&word(z+2)==raw);
     if(h==4||h==5)b.filln(z,h==4?q4:q5,g);
     else b.fixed(g,z+8,width[g],true);
    }else has=false;
    if(has){
     assert(b.group==g&&b.y==y&&b.raw==raw&&b.n==width[g]);
     assert(project(raw,b.shift)==a.p.r);
     for(int j=0;j<b.n;j++){a.z[j]=b.a[j];reads+=a.z[j]!=255;}
     ++hit;
    }
   }
   if(c<1362){
    const int g=st2::family[c];
    if(g<7||g==9||g==10||g==13||g==14)out.write((char*)a.z,width[g]);
   }
  }
  for(auto*sh:{&f1,&f2,&f3,&f4,&f5,&f6,&v6,&v14})assert(sh->end());
  assert(out);info<<k<<','<<n<<','<<hit<<','<<reads<<'\n';info.flush();
 }
}
