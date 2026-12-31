// Read-only empirical source for a fixed Rice suffix. No encoding or decoding here.
#include "lab.hpp"
#include <tuple>
struct Item15{
 uint16_t site,plane,rice,last,rem,bits,prefix,inter;
};
int main(int argc,char**argv){
 string root=argv[1];auto list=split(root,argv[2]);
 auto place=root+"/map15";
 fs::create_directories(place);
 ofstream out(place+"/audit.csv");
 out<<"scope,case,frame,ep,sign_tail,gtn_words,gtn_bits,bypass_words,bypass_bits,parity,exceptional\n";
 for(auto&v:list){
   vector<Item15> data;
   for(int frame=0;frame<v.count;frame++){
      string prefix=v.path+"/data/"+v.key+"/"+to_string(frame);
      auto a=epData(prefix);
      auto view=take<View>(prefix+".view");
      auto raw=take<Raw>(prefix+".ev");
      unsigned nj=0,nb=0;vector<unsigned> slice;
      for(auto b:raw){
        if(b.ctx<65534)nj++;
        else if(b.ctx==65534){verify(nb<a.size()&&a[nb].bit==b.x,"EP truth mismatch");slice.push_back(nj?view.at(nj-1).inter:0u);nb++;}
      }
      verify(view.size()==nj&&!view.empty()&&nb==a.size(),"event count");
      verify(slice.size()==nb,"bypass order");
      int last[2]={4,4},freq[2]{},bits[2]{},parity=0,sign=0,bad=0;
      for(size_t i=0;i<a.size();){
         const auto &x=a[i];
         if(x.site==4374)parity++;
         if(x.site==4433)sign++;
         if(x.site!=4394&&x.site!=4406){++i;continue;}
         unsigned inter=slice.at(i);verify(inter==unsigned(frame!=0),"pre-bin slice label");
         const int ident=x.site==4406,k=int(x.rice)-1;
         verify(x.step==0&&k>=0&&k<16,"unrecognised Rice initial");
         size_t j=i+1;
         while(j<a.size()&&a[j].step!=0){
             verify(a[j].step==j-i&&a[j].site==x.site&&a[j].rice==x.rice&&a[j].plane==x.plane,"continuation");
             j++;
         }
         freq[ident]++;bits[ident]+=int(j-i);
         size_t u=i;while(u<j&&a[u].bit)u++;
         int q=int(u-i),extra=max(q-5,0);
         if(q>=16||u==j||int(j-u-1)!=k+extra){bad++;last[ident]=4;i=j;continue;}
         unsigned tail=0;
         for(size_t p=u+1;p<j;p++)tail=tail*2+a[p].bit;
         unsigned rem=((q<5?unsigned(q):((1u<<extra)+4))<<k)+tail;
         verify(rem<=65535&&x.plane<=3,"Rice range");
         data.push_back({x.site,x.plane,uint16_t(k),uint16_t(last[ident]),uint16_t(rem),uint16_t(j-i),uint16_t(q),uint16_t(inter)});
         // A deterministic context derived only from the past code word, reset at each substream.
         last[ident]=rem==0?0:q==0?1:q==1?2:3;
         i=j;
      }
      out<<v.tag<<','<<v.key<<','<<frame<<','<<a.size()<<','<<sign<<','<<freq[0]<<','<<bits[0]<<','<<freq[1]<<','<<bits[1]<<','<<parity<<','<<bad<<'\n';
   }
   ofstream f(place+"/"+v.key+".u16",ios::binary);
   f.write(reinterpret_cast<const char*>(data.data()),data.size()*sizeof(Item15));
   verify(f.good(),"sample write");
   cout<<v.key<<" "<<data.size()<<endl;
 }
}
