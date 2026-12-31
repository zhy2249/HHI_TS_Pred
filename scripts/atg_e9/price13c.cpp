#include "scale3.hpp"
// Integer replay for projected response tables. Each candidate has a separate arithmetic path.
#include "spatial.hpp"
#include "hazard13.hpp"
struct Term{
 int depth=0,f[6]{},t[6]{},val[64]{};
 int address(const Record&x,const More&a)const{
   int k=0;for(int j=0;j<depth;j++)k|=((f[j]<235?x.u[f[j]]:a.u[f[j]-235])>t[j])<<j;return k;
 }
};
static vector<Term> policy[8][20],restrict13[5][2];
static const char *comparison[]={"base", "s8", "s20", "full", "start", "shell", "edge", "level1", "compact", "intra_level", "high", "high_intra", "lite", "cap"};
constexpr int N=12;
int limit(int which,int g,bool inter){
 static const int medium[]={8,7,6,5,5,4,5,5,4,5,6,3,1,3,4,4,2,3,3,3};
 static const int low[]={5,4,4,3,3,2,2,2,1,2,3,2,0,0,1,1,0,1,1,0};
 if(which==0)return 12;
 if(which==1)return medium[g];
 if(which==2)return inter?low[g]:0;
 if(which==3)return inter?medium[g]:0;
 return inter?0:medium[g];
}
const char *variants[]={"s3", "s8", "s9pressure", "s9adaptive", "metadata", "range", "rangeFocus", "pair", "pairFocus", "pairLite", "pairOnly", "rangeOnly"};
struct Prices {
 unsigned site=~0u,visits=0,small=0,last=0,warps=0;
 int tier[N]{};
 Prices(){std::fill_n(tier,N,1);tier[1]=3;}
 unsigned cnt[N][9]{},ops[N]{},total=0,nCTU=0;
 void enter(const Packet &b){
   unsigned cell=(b.x>>7)+((b.y>>7)<<16);
   if(site!=cell){
     last=small;visits=0;warps=0;small=0;site=cell;nCTU++;
   }
   unsigned size=b.w*b.h;
   bool broad=size>=256;
   bool first=visits<16;
   const bool heavy=last>=48;
   const bool run=visits<64&&small<24;
   const bool coarse=first||broad;
   bool subset=coarse&&warps<32;
   tier[0]=1;
   tier[1]=3;
   tier[2]=run?3:1;
   tier[3]=(run&&(!heavy||coarse))?3:5;
   // 2: pure labels with 12 terms; 4: short label tables; 6: restricted to structural syntax.
   const bool normal=run&&!heavy, strict=run&&last<32;
   tier[4]=normal?3:2;
   tier[5]=normal?3:4;
   tier[6]=strict?3:6;
   tier[7]=normal?3:7;
   tier[8]=strict?3:8;
   tier[9]=strict?3:(broad?7:8);
   tier[10]=7;
   tier[11]=4;
   for(int z=0;z<N;z++)cnt[z][tier[z]]++;
   ++visits;small+=!broad;warps+=subset;
 }
};
int main(int argc,char**argv){
 string root=argv[1],label=argv[3];auto list=split(root,argv[2]);
 for(int family=0;family<8;family++)for(int g=0;g<20;g++){
   if(family&&(g==12||g==13))continue;
   ifstream in(root+(family==1?"/scaleB/":family==2?"/taggedB/":family==3?"/move8/":family==4?"/union8/":family==5?"/coarse10/":family==6?"/cheap10A/":family==7?"/cheap10B/":"/projection/")+to_string(g)+".fit");
   verify(bool(in),"missing model");
   Term a;int group,pos;
   while(in>>group>>pos>>a.depth){
     verify(g==group&&pos==int(policy[family][g].size())&&a.depth<=6,"policy");
     for(int j=0;j<a.depth;j++)in>>a.f[j]>>a.t[j];
     for(int j=0;j<(1<<a.depth);j++)in>>a.val[j];
     verify(!in.fail(),"partial");policy[family][g].push_back(a);
   }
 }
 for(int k=0;k<5;k++)for(int g=0;g<2;g++){
   ifstream in(root+(k==0?string("/radial13B"):string("/halo13")+char('A'+k-1))+"/"+to_string(g+12)+".fit");
   verify(bool(in),"missing fit");
   Term a;int group,pos;
   while(in>>group>>pos>>a.depth){
      verify(g+12==group&&pos==int(restrict13[k][g].size())&&a.depth<=6,"shape");
      for(int j=0;j<a.depth;j++)in>>a.f[j]>>a.t[j];
      for(int j=0;j<(1<<a.depth);j++)in>>a.val[j];
      verify(!in.fail(),"partial");restrict13[k][g].push_back(a);
   }
 }
 #pragma omp parallel for schedule(dynamic)
 for(unsigned k=0;k<list.size();k++){
   auto v=list[k];
   auto nodes=take<Packet>(root+"/land6/"+v.key+"/nodes.bin");size_t cur=0;
   auto aligned=take<Packet>(root+"/land5/"+v.key+"/nodes.bin");
   verify(nodes.size()==aligned.size(),"row count");
   const int M=14;
   string path[M];for(int k=0;k<M;k++){
      path[k]=root+"/where13_"+comparison[k]+"/"+v.key;fs::create_directories(path[k]);
   }
   ofstream log(path[0]+"/detail.csv");log<<"case,frame,group,n";
   for(int k=0;k<M;k++)log<<','<<comparison[k]<<","<<comparison[k]<<"_n";
   log<<std::endl<<setprecision(16);
   for(int i=0;i<v.count;i++){
      Picture f(v.path,v.key,i);auto ms=take<uint16_t>(keyfile(root,v,i)+".m");
      size_t j=0;Trace tr{};Prices price{};More land{};Out out[M],ref;
      double cost[20][M]{};unsigned n[20]{},calls[20][M]{};
      for(auto x:f.events){
        if(x.ctx==65535)break;
        if(x.ctx==65534){ref.bypass(x.x);for(auto&y:out)y.bypass(x.x);continue;}
        while(cur<nodes.size()&&nodes[cur].frame==unsigned(i+1)&&nodes[cur].tick<=j){
          auto &q=nodes[cur++];if(q.kind==1){
             price.enter(q);copy(q.f,q.f+106,land.u);
             auto &b=aligned[cur-1];
             verify(!memcmp(&q,&b,32+2*74),"unmatched temporal rows");
             copy(b.f+74,b.f+112,land.u+106);
             fill_n(land.u+44,8,0);fill_n(land.u+57,5,0);
             projectScale(land.u);
          }
        }
        auto &a=f.view[j];tr.begin(a);
        unsigned c=x.ctx,g=Atg82::families[c],r=x.st>>6,y=x.x,m=ms.at(j);
        Record rec;rec.make(c,g,r,m,f.sts[j],a,f.ev[j],tr);
        land.u[243]=f.sts[j].zero;land.u[244]=f.sts[j].one;
        land.u[245]=1024+int(f.sts[j].used[0]>>6)-int(m);
        land.u[246]=1024+int(f.sts[j].used[1]>>6)-int(m);
        double baseline=ref.regular(y,m,nullptr);n[g]++;
        int sparse[]={11,9,8,8,5,8,7,7,3,4,8,2,0,0,3,3,1,2,2,5};
        const bool temporal=a.inter&&g!=12&&g!=13;
        auto sum=[&](unsigned group,int cap){
          auto &features=policy[group][g];
          int score=0;
          for(int h=0;h<min(int(features.size()),cap);h++){
             auto &u=features[h];score+=u.val[u.address(rec,land)];
          }
          return score;
        };
        int S[N]{};
        if(g!=12&&g!=13){
          if(!temporal)fill_n(S,N,sum(0,limit(1,g,true)));
          else{
            int small=sparse[g];
            const int raw=sum(1,small), tag=sum(2,small), warp=sum(3,small), combined=sum(4,small);
            const int big=sum(4,12),tagH=sum(2,12),warpH=sum(3,12);
            const int score=(tagH+warpH+big*2)/4;
            const int baseH=sum(1,12);
            bool focus=g<=3||g==10;
            const int labels=sum(5,small), range=sum(6,small), col=sum(7,small);
            const int output[]={0,raw,labels,score,range,focus?raw:0,focus?range:0,col,focus?col:0};
            const int bill[]={0,small,small,36,small,focus?small:0,focus?small:0,small,focus?small:0};
            price.total++;
            for(int z=0;z<N;z++){
               S[z]=output[price.tier[z]];
               price.ops[z]+=bill[price.tier[z]];
            }
          }
        }
        int level=(23*S[7]+(S[7]<0?-32:32))/64;
        unsigned base=level?row(m,level):m;
        if(g==12&&a.inter)base=r;
        unsigned choices[M];fill_n(choices,M,base);
        auto parent=[&](int j){
           int h=(23*S[j]+(S[j]<0?-32:32))/64;
           return (g==12&&a.inter)?r:h?row(m,h):m;
        };
        choices[1]=choices[10]=choices[11]=parent(1);
        choices[2]=choices[12]=choices[13]=parent(9);
        if(g==12||g==13){
          Aligned13 f;f.measure(rec.u,g,base);
          int value[4]{},early[4]{};
          auto adjust=[&](int v){return v?row(base,(23*v+(v<0?-32:32))/64):base;};
          for(int k=0;k<4;k++){
            int nb=0;
            for(auto &test:restrict13[k<3?k:k+int(a.inter)][g-12]){
              int key=0;
              for(int b=0;b<test.depth;b++)key|=int(f.u[test.f[b]]>test.t[b])<<b;
              value[k]+=test.val[key];
              if(++nb<=2)early[k]=value[k];
            }

          }
          int mix=(value[1]+value[2]+2*value[3])/4;
          auto apply=[&](int z,int q){
            if(choices[z]!=base)throw std::runtime_error("coefficient anchor");
            choices[z]=adjust(q);++calls[g][z];
          };
          int end=rec.u[65];
          bool frontier=end-a.ptr<3;
          bool urgent=g==12? a.sub>1&&a.group==1&&a.nz==1&&a.step<=4 : (a.kind==1&&a.edge);
          bool dc=g==13&&a.ptr<=4;
          apply(3,mix);
          if(frontier)apply(4,mix);
          if(frontier||dc||urgent)apply(5,mix);
          if(urgent)apply(6,mix);
          if(g==13&&a.kind==1)apply(7,mix);
          if(frontier||dc||urgent)apply(8,(early[1]+early[2]+2*early[3])/4);
          if(!a.inter&&g==13)apply(9,mix);
          apply(10,mix);
          if(!a.inter)apply(11,mix);
          if(!a.inter&&g==13)apply(12,mix);
          if(urgent||(!a.inter&&dc))apply(13,(early[1]+early[2]+2*early[3])/4);
        }
        for(int z=0;z<M;z++)cost[g][z]+=baseline-out[z].regular(y,choices[z],nullptr);
        tr.update(c,g,r,y,a);++j;
      }
      while(cur<nodes.size()&&nodes[cur].frame==unsigned(i+1)){verify(nodes[cur].tick==j,"tick");cur++;}
      finish(ref,f.events);verify(ref.buf==take<uint8_t>(keyfile(root,v,i)+".rbsp"),"M control");
      for(int z=0;z<M;z++){
        finish(out[z],f.events);
        if(z<4){
            const char* controls[]={"s10_pair","s8_fused_hi","s10_pairLite","h13_mixed"};
            verify(out[z].buf==take<uint8_t>(root+"/"+controls[z]+"/"+v.key+"/"+to_string(i)+".rbsp"),"reference mismatch "+v.key);
        }
        store(path[z]+"/"+to_string(i)+".rbsp",out[z].buf);
      }
      for(int g:{12,13}){
        log<<v.key<<','<<i<<','<<names[g]<<','<<n[g];
        for(int z=0;z<M;z++)log<<','<<cost[g][z]<<','<<calls[g][z];
        log<<'\n';
      }
   }
   cout<<v.key<<endl;
 }
}
