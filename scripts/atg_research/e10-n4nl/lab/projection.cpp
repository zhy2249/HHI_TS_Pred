#include<bits/stdc++.h>
using namespace std;
struct Term{
 int field[6],cut[6],use[6];int16_t wt[64];vector<uint8_t>addr;
 int drop(int mask)const{int b=0;for(int l=0;l<6;++l)if(use[l]&~mask)b|=1<<l;return b;}
};
int main(int argc,char**argv){
 assert(argc==4);string j=argv[1];
 ifstream model(argv[2]),raw("models/data"+j,ios::binary),wgt("models/w"+j,ios::binary),info("models/n"+j);
 int tr,n,d,k;info>>tr>>n>>d;assert(info&&d==463);
 model>>k;vector<Term> base(k);
 const int m=min(n,131072);vector<float> w(m);vector<int> target(m);
 for(Term&t:base){
  for(int i=0;i<6;i++)model>>t.field[i]>>t.cut[i]>>t.use[i];
  for(auto&q:t.wt)model>>q;
  t.addr.resize(m);
 }
 assert(model&&wgt&&raw);
 uint16_t row[463];float p0;
 int pos=0;
 // A deterministic stratified sample in the original order, never read evaluation clips.
 for(int a=0;a<n;++a){
  raw.read((char*)row,sizeof(row));wgt.read((char*)&p0,4);
  assert(raw&&wgt);
  if(pos==m||a!=(2LL*pos+1)*n/(2LL*m))continue;
  double p=(row[2]+.5)/512.;w[pos]=float(p0*p*(1-p));
  for(Term&t:base){
   int index=0;for(int l=0;l<6;l++)index|=(row[1+t.field[l]]<=t.cut[l])<<l;
   t.addr[pos]=index;target[pos]+=t.wt[index];
  }
  ++pos;
 }
 assert(pos==m);ofstream out(argv[3],ios::binary);
 using Unit=array<int16_t,64>;
 for(int h=0;h<64;h++){
  vector<int> errors=target;
  vector<Unit> keep(k);
  for(int t=0;t<k;++t){
   auto&b=base[t];int gone=b.drop(h);double sw[64]{},sd[64]{};
   for(int i=0;i<m;i++){
    int code=b.addr[i],a=code|gone;sw[a]+=w[i];sd[a]+=w[i]*b.wt[code];
   }
   for(int q=0;q<64;++q)keep[t][q]=gone?int(lround(sd[q|gone]/max(sw[q|gone],1.e-10))):b.wt[q];
   for(int i=0;i<m;i++)errors[i]-=keep[t][b.addr[i]];
  }
  // A shared integer, additive projection of full scores in the retained address spaces.
  // Exact identity for h=63. No refitting, mixing or thresholds on the test windows.
  for(int pass=0;pass<2;++pass)for(int a=0;a<k;a++){
   int t=pass?k-1-a:a;auto&b=base[t];int gone=b.drop(h);
   double sw[64]{},sd[64]{};
   for(int i=0;i<m;i++){
    int code=b.addr[i],ix=code|gone;sw[ix]+=w[i];sd[ix]+=w[i]*errors[i];
   }
   Unit delta;
   for(int z=0;z<64;++z){
    int old=keep[t][z],newval=clamp(int(lround(sd[z|gone]/(sw[z|gone]+8.)))+old,-128,127);
    delta[z]=newval-old;keep[t][z]=newval;
   }
   for(int i=0;i<m;i++)errors[i]-=delta[b.addr[i]];
  }
  for(int t=0;t<k;++t){
   int gone=base[t].drop(h);
   for(int z=0;z<64;++z){
    assert(keep[t][z]==keep[t][z|gone]);
    assert(h!=63||keep[t][z]==base[t].wt[z]);
    out.put(char(int8_t(keep[t][z])));
   }
  }
 }
 assert(out);cout<<m<<" "<<k<<endl;
}
