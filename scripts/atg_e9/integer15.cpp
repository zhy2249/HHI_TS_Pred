#include "Atg9Calibration.h"
#include "scale3.hpp"
// Integer replay for projected response tables. Each candidate has a separate arithmetic path.
#include "spatial.hpp"
#include "hazard13.hpp"
namespace pricecheck {
struct Read {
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
   unsigned lps=1+(range*min(p,511-p))/512;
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
struct Term{
 int depth=0,f[6]{},t[6]{},val[64]{};
 int address(const Record&x,const More&a)const{
   int k=0;for(int j=0;j<depth;j++)k|=((f[j]<235?x.u[f[j]]:a.u[f[j]-235])>t[j])<<j;return k;
 }
};
static vector<Term> policy[9][20],restrict13[5][2];
static const char *comparison[]={"parent","merge","both","center","full","delta","plain","short","fineD","fine","peak","anchor","skip","pair","region","regionD"};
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
 for(int family=0;family<9;family++)for(int g=0;g<20;g++){
   if(family&&(g==12||g==13))continue;
   if(family==8&&g>3&&g!=10)continue;
   ifstream in(root+(family==8?"/center14/":family==1?"/scaleB/":family==2?"/taggedB/":family==3?"/move8/":family==4?"/union8/":family==5?"/coarse10/":family==6?"/cheap10A/":family==7?"/cheap10B/":"/projection/")+to_string(g)+".fit");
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
   ifstream in(root+(k==4?string("/residual14A"):string("/compact14")+char('A'+k))+"/"+to_string(g+12)+".fit");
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
   const int M=16;
   const string labels[4]={"base","full","large","pairs"};
   const string base15=root+"/sign15/"+v.key+"/";
   struct Shift15 { int8_t v[3]; };
   vector<Shift15> changes;if(fs::file_size(base15+"delta.i8"))changes=take<Shift15>(base15+"delta.i8");
   size_t ci=0;
   string path[4];for(int z=0;z<4;z++){
      path[z]=root+"/ep15_"+labels[z]+"/"+v.key;fs::create_directories(path[z]);
   }
   ofstream log(path[0]+"/test.csv");log<<"case,frame,method,n,applied,net_price,local,feedback,first_bytes,last_bytes\n"<<setprecision(16);
   for(int i=0;i<v.count;i++){
      vector<array<uint16_t,4>> trajectory;vector<unsigned char>truth15;
      auto ep15=epData(v.path+"/data/"+v.key+"/"+to_string(i));size_t ep=0;
      double amount[4]{},local[4]{};unsigned triggered[4]{},signCount=0;
      Picture f(v.path,v.key,i);auto ms=take<uint16_t>(keyfile(root,v,i)+".m");
      size_t j=0;Trace tr{};Prices price{};More land{},reuse{},carry{};bool small=false,mid=false,hold=false,save=false; unsigned visits[5]{};Out out[M],ref;
      AtgJoint14::Calibrator cal[M][2];double cost[20][M]{};unsigned n[20]{},calls[20][M]{};
      for(auto x:f.events){
        if(x.ctx==65535)break;
        truth15.push_back(x.x);
        if(x.ctx==65534){
           ref.bypass(x.x);
           auto &hint=ep15.at(ep++);verify(hint.bit==x.x,"EP order");
           bool enabled=hint.site==4433;signCount+=enabled;array<uint16_t,4> request{};
           for(int z=0;z<4;z++){
              int d=enabled&&z?changes.at(ci).v[z-1]:0;
              if(!d){request[z]=512;out[z].bypass(x.x);amount[z]+=1.;continue;}
              request[z]=row(256,d);
              double p=out[z].regular(x.x,request[z],nullptr);
              amount[z]+=p;local[z]+=1-p;triggered[z]++;
           }
           if(enabled)ci++;
           trajectory.push_back(request);continue;
        }
        while(cur<nodes.size()&&nodes[cur].frame==unsigned(i+1)&&nodes[cur].tick<=j){
          auto &q=nodes[cur++];if(q.kind==1){
             price.enter(q);copy(q.f,q.f+106,land.u);
             auto &b=aligned[cur-1];
             verify(!memcmp(&q,&b,32+2*74),"unmatched temporal rows");
             copy(b.f+74,b.f+112,land.u+106);
             fill_n(land.u+44,8,0);fill_n(land.u+57,5,0);
             projectScale(land.u);
             small=q.w*q.h<256;mid=q.w*q.h<1024;
             hold=price.tier[9]==8&&price.visits>1;
             save=small&&price.visits>1;
             if(!hold)reuse=land;
             if(!save)carry=land;
             visits[0]++;visits[1]+=small;visits[2]+=price.tier[9]==8;visits[3]+=hold;visits[4]+=save;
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
        int S[N]{},cheap=0,brief=0,pairScore=0;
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
            pairScore=col;
            if(focus){cheap=sum(8,6);brief=sum(8,2);}
            for(int z=0;z<N;z++){
               S[z]=output[price.tier[z]];
               price.ops[z]+=bill[price.tier[z]];
            }
          }
        }
        const int level=(23*S[9]+(S[9]<0?-32:32))/64;
        unsigned base=level?row(m,level):m;
        if(g==12&&a.inter)base=r;
        unsigned choices[M];fill_n(choices,M,base);
        if(temporal){
            auto calc=[&](int score){return row(m,(23*score+(score<0?-32:32))/64);};
            if(price.tier[9]==8){
                for(int z:{3,4,5,6})choices[z]=calc(cheap);
                choices[7]=calc(brief);choices[12]=m;
            }
            if(small){
                for(int z:{8,9,13,14,15})choices[z]=calc(cheap);
            }else if(price.tier[9]!=1){
                choices[13]=calc(pairScore);
                if(mid)choices[14]=choices[15]=calc(pairScore);
            }
            choices[10]=calc(S[1]);
        }
        if(g==12||g==13){
           verify(a.inter<=1,"inter flag");
           Aligned13 f;f.measure(rec.u,g,base);
           uint64_t h=0;
           for(int u=155;u>=152;u--)h=(h<<16)|rec.u[u];
           int seed=AtgE4::delta(c,h,4);
           int q[7]{};int total=q[0]=a.inter?seed:0,dep=0;
           for(auto &test:restrict13[a.inter?1:4][g-12]){
                int slot=0;
                for(int b=0;b<test.depth;b++)slot|=int(f.u[test.f[b]]>test.t[b])<<b;
                total+=test.val[slot];q[++dep]=total;
           }
           verify(dep==6,"incomplete learner");
           auto apply=[&](int z,int depth,bool update=false){
              auto &state=cal[z][g-12];int request=q[depth];
              choices[z]=row(a.inter?r:base,update?state.output(request):request);
              if(update)state.commit(r,y,request);
              calls[g][z]++;
           };
           if(!a.inter){
               for(int b:{1,2,4,5,6,7,8,9,10,12,13,14,15})apply(b,6);
           }else{
               for(int b:{1,4,10,11})apply(b,6,true);
               if(g==12)for(int b:{2,5,8,12,15})apply(b,0);
           }
        }
        auto qbase=choices[1];array<uint16_t,4> request{};
        for(int z=0;z<4;z++){
           amount[z]+=out[z].regular(y,qbase,nullptr);request[z]=qbase;
        }
        trajectory.push_back(request);
        tr.update(c,g,r,y,a);++j;
      }
      while(cur<nodes.size()&&nodes[cur].frame==unsigned(i+1)){verify(nodes[cur].tick==j,"tick");cur++;}
      finish(ref,f.events);verify(ref.buf==take<uint8_t>(keyfile(root,v,i)+".rbsp"),"M proof");
      verify(ep==ep15.size()&&truth15.size()==trajectory.size(),"event count");
      for(int z=0;z<4;z++){
        finish(out[z],f.events);
        if(!z)verify(out[z].buf==take<uint8_t>(root+"/s14_merge/"+v.key+"/"+to_string(i)+".rbsp"),"S14-26 control "+v.key);
        pricecheck::Read reader(out[z].buf);
        for(size_t k=0;k<truth15.size();k++){
           unsigned v=trajectory[k][z];
           unsigned decoded=v==512?reader.bypass():reader.regular(v);
           verify(decoded==truth15[k],"inverse");
        }
        reader.end();
        store(path[z]+"/"+to_string(i)+".rbsp",out[z].buf);
        log<<v.key<<','<<i<<','<<labels[z]<<','<<signCount<<','<<triggered[z]<<','<<amount[0]-amount[z]<<','<<local[z]<<','<<amount[0]-amount[z]-local[z]<<','<<out[0].buf.size()<<','<<out[z].buf.size()<<'\n';
      }
   }
   verify(ci==changes.size(),"all signs accessed");cout<<v.key<<endl;
 }
}
