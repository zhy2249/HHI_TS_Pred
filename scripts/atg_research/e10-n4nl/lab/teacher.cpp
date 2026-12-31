#include<bits/stdc++.h>
using namespace std;
struct Node { int col,cut,r;double wt=0,cost=0,v=0; };
int main(int argc,char**argv){
 if(argc!=2)return 2;
 string tag=argv[1]; ifstream model("models/guide"+tag),raw("models/data"+tag,ios::binary),wg("models/w"+tag,ios::binary);
 ofstream predicted("models/teacher"+tag,ios::binary),cuts("models/cuts"+tag);
 int nt;model>>nt;vector<vector<Node>> t(nt);
 for(auto &a:t){int n;model>>n;a.resize(n);for(auto &b:a)model>>b.col>>b.cut>>b.r;}
 assert(model&&raw&&wg);
 uint16_t a[463];float w;int num=0;
 while(raw.read((char*)a,sizeof(a))){
  wg.read((char*)&w,4);assert(wg);
  double r=a[2],p=(r+.5)/512.,h=w*p*(1-p);int val=0;
  for(auto&tree:t){
   Node*b=tree.data();while(b->col>=0)b+=a[b->col+1]<=b->cut?1:b->r;
   val+=b->cut;b->wt+=h;b->v=b->cut;
  }
  float target=1./(1+(511.5-r)/(r+.5)*exp2(-val/256.));predicted.write((char*)&target,4);num++;
 }
 map<pair<int,int>,double> gain;
 for(auto&tree:t){
  for(int i=int(tree.size())-1;i>=0;--i){
   auto &n=tree[i];if(n.col<0)continue;
   Node&l=tree[i+1],&r=tree[i+n.r];double h=l.wt+r.wt;
   n.wt=h;if(!h)continue;
   n.v=(l.wt*l.v+r.wt*r.v)/h;
   auto k=make_pair(n.col,n.cut);
   gain[k]+=l.wt*r.wt/h*pow(l.v-r.v,2);
  }
 }
 for(auto &g:gain)cuts<<g.first.first<<" "<<g.first.second<<" "<<setprecision(14)<<g.second<<'\n';
 cout<<num<<endl;
}
