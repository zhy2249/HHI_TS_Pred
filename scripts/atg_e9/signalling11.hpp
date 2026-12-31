#pragma once
// An encoder may use the actual event vector to select a member of a declared code.
// The decoder sees the chosen transformation indices first. These EP decisions do not enter the baseline history.
namespace slice11 {
struct Event { uint16_t c,q,r;uint8_t y,g; };
struct Codes {
 uint16_t fixed[512][14];
 double logtab[513];
 Codes(){
   for(int h=1;h<=512;h++)logtab[h]=log2(double(h));
   for(int q=0;q<512;q++){
     for(int j=0;j<8;j++)fixed[q][j]=row(q,(2<<(j>>1))*((j&1)?1:-1));
     for(int j=8;j<14;j++){
       int z=int(q)-256;
       int scale=(j&1?1:-1)*(j>=12?4:j>=10?2:1);
       fixed[q][j]=std::clamp(q+(z*scale)/8,0,511);
     }
   }
 }
 int calc(const Event&a,int code)const{
   if(code<0)return a.q;
   if(code<14)return fixed[a.q][code];
   if(code==14)return a.r;
   return std::clamp(2*int(a.q)-int(a.r),0,511);
 }
};
static const Codes table;
struct Mask{
  int width=5,length=4;
  vector<int> selection;
  int count=0;
  double saving=0;
  Mask(int words=20):selection(words,-1){}
  int index(const Event&a)const{return width==5?a.g:a.c;}
  int cost()const{return 1+count*(1+width+length);}
  void signal(Out &w)const{
    auto write=[&](unsigned v,int n){for(int i=n-1;i>=0;i--)w.bypass((v>>i)&1);};
    for(int i=0;i<count;i++)w.bypass(1);
    w.bypass(0);
    int sent=0;
    for(int k=0;k<int(selection.size());k++)if(selection[k]>=0){
       write(k,width);write(selection[k],length);++sent;
    }
    verify(sent==count && w.k==cost(),"prefix length");
  }
};
inline unsigned width(unsigned q,unsigned v,unsigned y){
  unsigned u=1+((v*min(q,511-q))>>9);
  return y==(q>>8)?v-u:u;
}
using Gain=std::array<double,16>;
inline Mask choose(const std::vector<Gain>&scores,int width,int length){
   Mask out(int(scores.size()));out.width=width;out.length=length;
   vector<pair<double,int>> order;
   const int penalty=1+width+length;
   for(int k=0;k<int(scores.size());k++){
     auto i=max_element(scores[k].begin(),scores[k].begin()+(1<<length));
     if (*i>penalty)order.emplace_back(-*i,k);
   }
   sort(order.begin(),order.end());
   for(auto [neg,k]:order){
     if(out.count>=20)break;
     auto i=max_element(scores[k].begin(),scores[k].begin()+(1<<length));
     out.selection[k]=int(i-scores[k].begin());out.saving-=neg;++out.count;
   }
   return out;
}
inline void eval(const vector<Event>&bins,const string&root,const string&name,int idx,ofstream&log){
   vector<Gain> family(20),bywidth(20),context(1362);
   Out w;
   for(auto a:bins){
      if(a.c==65534){w.bypass(a.y);continue;}
      double base=ll(a.q,a.y);
      auto basew=table.logtab[width(a.q,w.v,a.y)];
      for(int z=0;z<16;z++){
         auto q=table.calc(a,z);
         const auto gain=base-ll(q,a.y);
         family[a.g][z]+=gain;context[a.c][z]+=gain;
         bywidth[a.g][z]+=table.logtab[width(q,w.v,a.y)]-basew;
      }
      w.regular(a.y,a.q,nullptr);
   }
   auto shifts=w.k;
   w.finish();
   const string ref=root+"/s10_pair/"+name+"/"+to_string(idx)+".rbsp";
   verify(w.buf==take<uint8_t>(ref),"actual S10 arithmetic payload");
   vector<Mask> masks={Mask(),choose(family,5,3),choose(family,5,4),choose(bywidth,5,4),choose(context,11,4)};
   const char *names[]={"empty","bias","syntax","width","context"};
   int best=0;size_t bestBytes=~size_t(0);
   vector<vector<uint8_t>> buffers;
   for(int k=0;k<int(masks.size());k++){
      auto &v=masks[k];Out z;v.signal(z);
      double nominal=0;
      for(auto a:bins){
        if(a.c==65534){z.bypass(a.y);continue;}
        auto q=table.calc(a,v.selection[v.index(a)]);
        z.regular(a.y,q,nullptr);
        nominal+=ll(a.q,a.y)-ll(q,a.y);
      }
      if(k==0)verify(z.k==shifts+1,"EP preserves widths");
      z.finish();
      if(k==0)verify(z.buf.size()==w.buf.size()||z.buf.size()==1+w.buf.size(),"single EP length");
      if(k==0||k==2||k==3){
         if(z.buf.size()<bestBytes){bestBytes=z.buf.size();best=k;}
      }
      buffers.push_back(z.buf);
      string dst=root+"/active11_"+names[k]+"/"+name;fs::create_directories(dst);
      store(dst+"/"+to_string(idx)+".rbsp",z.buf);
      log<<name<<','<<idx<<','<<names[k]<<','<<v.count<<','<<v.cost()<<','<<v.saving<<','<<nominal<<','<<w.buf.size()*8<<','<<z.buf.size()*8<<'\n';
   }
   string dst=root+"/active11_checked/"+name;fs::create_directories(dst);
   store(dst+"/"+to_string(idx)+".rbsp",buffers[best]);
   const auto &v=masks[best];
   log<<name<<','<<idx<<",checked,"<<v.count<<','<<v.cost()<<','<<v.saving<<",,"<<w.buf.size()*8<<','<<buffers[best].size()*8<<'\n';
}
} // namespace slice11
