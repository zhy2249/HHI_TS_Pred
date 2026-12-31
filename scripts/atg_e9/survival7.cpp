#include "scale3.hpp"
// Integer replay for projected response tables. Each candidate has a separate arithmetic path.
#include "spatial.hpp"
#include "survival7.hpp"
struct Term{
 int depth=0,f[6]{},t[6]{},val[64]{};
 int address(const Record&x,const More&a)const{
   int k=0;for(int j=0;j<depth;j++)k|=((f[j]<235?x.u[f[j]]:a.u[f[j]-235])>t[j])<<j;return k;
 }
};
static vector<Term> policy[3][20];
constexpr int N=8;
int limit(int which,int g,bool inter){
 static const int medium[]={8,7,6,5,5,4,5,5,4,5,6,3,1,3,4,4,2,3,3,3};
 static const int low[]={5,4,4,3,3,2,2,2,1,2,3,2,0,0,1,1,0,1,1,0};
 if(which==0)return 12;
 if(which==1)return medium[g];
 if(which==2)return inter?low[g]:0;
 if(which==3)return inter?medium[g]:0;
 return inter?0:medium[g];
}
const char *variants[]={"s3", "tail_only", "depth", "occupancy", "shape", "coupled", "replace", "all_raw"};
int main(int argc,char**argv){
 string root=argv[1],label=argv[3];auto list=split(root,argv[2]);
 for(int family=0;family<3;family++)for(int g=0;g<20;g++){
   if(family&&(g==12||g==13))continue;
   ifstream in(root+(family==2?"/scaleB/":family?"/scaleA/":"/projection/")+to_string(g)+".fit");
   verify(bool(in),"missing model");
   Term a;int group,pos;
   while(in>>group>>pos>>a.depth){
     verify(g==group&&pos==int(policy[family][g].size())&&a.depth<=6,"policy");
     for(int j=0;j<a.depth;j++)in>>a.f[j]>>a.t[j];
     for(int j=0;j<(1<<a.depth);j++)in>>a.val[j];
     verify(!in.fail(),"partial");policy[family][g].push_back(a);
   }
 }
 alive::init(root);
 #pragma omp parallel for schedule(dynamic)
 for(unsigned k=0;k<list.size();k++){
   auto v=list[k];
   auto nodes=take<Packet>(root+"/land2/"+v.key+"/nodes.bin");size_t cur=0;
   string path[N];for(int q=0;q<N;q++){
     path[q]=root+"/"+label+"_"+variants[q]+"/"+v.key;fs::create_directories(path[q]);
   }
   ofstream log(path[0]+"/contrib.csv");
   log<<"case,i,group,n";
   for(int z=0;z<N;z++)log<<","<<variants[z];
   log<<'\n'<<setprecision(14);
   for(int i=0;i<v.count;i++){
      Picture f(v.path,v.key,i);auto ms=take<uint16_t>(keyfile(root,v,i)+".m");
      size_t j=0;Trace tr{};More land{};Out out[N],ref;
      double cost[20][N]{};unsigned n[20]{};
      for(auto x:f.events){
        if(x.ctx==65535)break;
        if(x.ctx==65534){ref.bypass(x.x);for(auto&y:out)y.bypass(x.x);continue;}
        while(cur<nodes.size()&&nodes[cur].frame==unsigned(i+1)&&nodes[cur].tick<=j){
          auto &q=nodes[cur++];if(q.kind==1){
             copy(q.f,q.f+74,land.u);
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
        const auto&features=policy[temporal?2:0][g];
        int cap=(g==12||g==13)?0:a.inter?sparse[g]:limit(1,g,true);
        int s=0;for(int h=0;h<min(int(features.size()),cap);h++){
          auto &u=features[h];s+=u.val[u.address(rec,land)];
        }
        int step=(23*s+(s<0?-32:32))/64;
        unsigned v2=step?row(m,step):m;
        if(g==12&&a.inter)v2=r;
        unsigned v[N];fill_n(v,N,v2);
        if(g==12||g==13){
          alive::Entry pt;pt.r=r;pt.q=v2;pt.address(rec.u,g);
          if(g==13){
            v[2]=alive::read(pt,g,0,0);
            if(a.kind>=4)v[1]=v[2];
            v[3]=alive::read(pt,g,0,1);
            v[4]=v[5]=alive::read(pt,g,0,2);
            v[6]=v[7]=alive::read(pt,g,1,2);
          }else{
            v[5]=alive::read(pt,g,0,2);
            v[7]=alive::read(pt,g,1,2);
          }
        }
        for(int z=0;z<N;z++)cost[g][z]+=baseline-out[z].regular(y,v[z],nullptr);
        tr.update(c,g,r,y,a);++j;
      }
      while(cur<nodes.size()&&nodes[cur].frame==unsigned(i+1)){verify(nodes[cur].tick==j,"tick");cur++;}
      finish(ref,f.events);verify(ref.buf==take<uint8_t>(keyfile(root,v,i)+".rbsp"),"reference");
      for(int z=0;z<N;z++){finish(out[z],f.events);if(!z)verify(out[z].buf==take<uint8_t>(root+"/s3_synth/"+v.key+"/"+to_string(i)+".rbsp"),"S3 reference mismatch");store(path[z]+"/"+to_string(i)+".rbsp",out[z].buf);}
      for(int g=0;g<20;g++){log<<v.key<<','<<i<<','<<names[g]<<','<<n[g];for(int z=0;z<N;z++)log<<','<<cost[g][z];log<<'\n';}
   }
   cout<<v.key<<endl;
 }
}
