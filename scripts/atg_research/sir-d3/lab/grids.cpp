#pragma push_macro("main")
#undef main
#define main unused_entry
#include "values.cpp"
#undef main
#pragma pop_macro("main")
struct Case{
 int pos=0,g=-1,t=-1,idx=-1;unsigned mask=0;
};
vector<Case> roster[20];
inline int code(const Cost&x,int g) {
 if(roster[g].size()==1)return roster[g][0].idx;
 if(g==6)return (x.a[6]!=255||x.a[7]!=255||x.a[8]!=255||x.a[9]!=255)+2*x.t;
 if(g==7)return x.a[10]!=255;
 abort();
}
void tags(){
 ifstream f("meta/traffic.txt");int g,r;unsigned ma;double freq,n,v;
 while(f>>g>>r>>ma>>freq>>n>>v)roster[g].push_back(Case{0,g,r,int(roster[g].size()),ma});
}
struct Hist{
 double w[2]{},target[2]{},pred=0;long n=0;
};
int main(int argc,char**argv){
 base0();tags();ofstream out(string("work/")+argv[1]+".grid",ios::binary);
 for(int g:{7,19,6,3,5,4}){
  int len=width[g]+4;
  for(int m=2;m<argc;m++){
   ReadoutD3 a;a.init(argv[m]);File file("work/b"+to_string(g)+".data");auto split=parts('b',g);
   int slots=roster[g].size();vector<Hist> tr(slots*64*128*2);
   for(auto&s:split){
    auto*b=file.next(s.n*len);
    for(int i=0;i<s.n;i++){
     Cost x(b+i*len);int d=a.apply(x,g);
     int id=code(x,g);
     if(m==2){assert(groupkey(x,g)==roster[g][id].mask);assert(x.t==roster[g][id].t);}
     int label=(((id*64+(x.raw>>3))*128)+clamp((d+256)>>2,0,127))*2+int(!s.train);
     auto&z=tr[label];double w=s.weight[x.t],p=(row(x.raw,d)+.5)/512;
     z.w[s.ra]+=w;z.target[s.ra]+=w*(x.truth-p);
     z.pred+=w*p*(1-p);++z.n;
    }
   }
   assert(file.end());
   for(auto&z:tr){
    double v[6]={z.w[0],z.w[1],z.target[0],z.target[1],z.pred,double(z.n)};
    out.write((char*)v,sizeof(v));
   }
  }
 }
 return 0;
}
