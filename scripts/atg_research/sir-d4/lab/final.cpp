#include "sets.hpp"
int power0(int a){
 if(!a)return 0;
 int m=1;
 while(2*m<=abs(a)&&m<512)m*=2;
 if(2*abs(a)>=3*m&&m<512)m*=2;
 return a>0?m:-m;
}
int dyadic(int x,int q){
 if(!q)return x;
 int root=power0(x);
 return q==1?root:root+power0(x-root);
}
inline int fused(int a,int b,int n1=9,int n2=11){
 // Exact signed floor arithmetic, then symmetric rounding at 14 bits.
 int64_t t=int64_t(b)*n2+128;
 return sr(int(t<0?-((-t+255)/256):t/256)+n1*1024*a,14);
}
int owner(int fieldId){
 const auto&z=field[fieldId];
 if((z.kind>=7&&z.kind<=9)||z.kind==13)return z.owner;
 if(z.kind==14)return dir0[z.owner];return -1;
}
int who(int k){
 if(k<45)return -1;if(k<99)return (k/3-15)%9;
 if(k<173)return dir0[(k-99)/2];if(k<191)return (k-173)/2;
 return -1;
}
struct Choice{
 string tag;
 int k=0;vector<pair<int,int>>u[NT];
 void load(const KMap&src,int q){
  for(int i=0;i<NT;i++)for(auto&[j,v]:src.k[i])u[i].push_back({j,dyadic(v,q)});
 }
 int score(int *v,int r,int cap=40,int*used=nullptr){
  int value=0,j=0;for(auto&[i,w]:u[r]){
   if(j++>=cap)break;
   value+=v[i]*w;
   if(used){int src=who(i);if(src>=0&&src!=dir0[r])used[src]+=v[i]*w;}
  }return value;
 }
};
int featureSum(const vector<Column>&z,const U*k,int lim=32,int*used=nullptr){
 int x=0,counter=0;for(const auto&r:z){
  if(counter++>=lim)break;int a=r.v[k[r.k]];x+=a;
  if(used){int src=owner(r.k);if(src>=0)used[src]+=a;}
 }return x;
}
const vector<string> names={"Base","Static","State","B8","H16","L4","OneScale","Sparse","Prior","Pair2","FullPrecision","BaselineTransfer","CondOnly","Own4","All4","OwnSame","CrossSame","StateSelf","StateAll","NoNamed","NoPublicTable","NoPublicState","NoLag1","Delayed","Lean1","Lean2","Lean4","Early4","Signed16","Coarse","LiteOnly"};
struct Rowlog{
 long long n=0,nstatic=0,ndynamic=0,updated=0;
 double delta=0;
};
int main(int argc,char**argv){
 setup();int nf=define();auto Full=loadmap("plus"),Short=loadmap("tau");
 string key=argv[1];bool audit=(key=="audit");
 ofstream out("tables/"+key+".csv");header(out);
 ofstream detail("tables/"+key+"_block.csv");detail<<setprecision(14)<<"cid,epoch,events,old,increment,reduced,high\n";
 ofstream rel("tables/"+key+"_wire.csv");rel<<setprecision(14)<<"cid,destination,source,n,static_nonzero,dynamic_nonzero,moved,gain\n";
 auto mem=make_unique<System0>(),late=make_unique<System0>();
 for(const auto&s:segments)if((s.title>=4)==audit){
  const int fold=audit?9:s.title;string n=to_string(fold);
  Program P,Q,B,X;P.read("joint"+n);Q.read("wide"+(audit?"":n));B.read("self"+n);X.read("cross"+n);
  assert(P.fold==fold&&Q.fold==fold&&X.fold==fold&&B.fold==fold);
  Choice low,d8,fast,main0,high,orig,a2,IQ,EQ,heavy,cheap,tiny;
  main0.load(Full[fold].at("E8"),1);high.load(Full[fold].at("E16"),1);
  low.load(Full[fold].at("N4"),1);d8.load(Full[fold].at("D8"),1);
  orig.load(Full[fold].at("E8"),0);a2.load(Full[fold].at("E8"),2);
  fast.load(Full[fold].at("D4"),1);
  IQ.load(Short[fold].at("G4"),1);EQ.load(Short[fold].at("J4"),1);
  heavy.load(Full[fold].at("E16"),2);cheap.load(Full[fold].at("G4"),1);tiny.load(Full[fold].at("N8"),1);
  int f0=-1,it=0;Record buf[4]{};View0 chosen[4]{};
  Table0 acc(names);double base=0,gain=0,red=0,larg=0;
  Rowlog roles[NT][9]{};
  auto finish=[&](){if(f0>=0)detail<<s.i<<','<<f0<<','<<it<<','<<base<<','<<gain<<','<<red<<','<<larg<<'\n';};
  stream(s,[&](const Record&e,const Bus&b){
   if(f0!=e.fr){finish();f0=e.fr;mem->reset();late->reset();it=0;base=gain=red=larg=0;}
   if(it>=4)late->update(buf[it&3],chosen[it&3]);
   View0 idx=mem->key(e,b);
   U k[NF];assert(build(e,b,k)==nf);
   if((it&1023)==0){
    Record e1=e;e1.t^=2048;U k1[NF];build(e1,b,k1);assert(!memcmp(k,k1,nf));
    const auto v=mem->key(e1,b);assert(!memcmp(&v,&idx,sizeof idx));
    for(int i=0;i<dimensions;i++)assert(mem->value(idx,i,e)==mem->value(v,i,e1));
   }
   int r=e.task,dir=dir0[r],y=e.t>>11,q=e.b;
   int v[dimensions];for(int j=0;j<dimensions;j++)v[j]=mem->value(idx,j,e);
   auto&p=P.tab[r][0];auto&ww=Q.tab[r][1];auto&bb=B.tab[r][0];auto&xx=X.tab[r][0];
   int ordinary[9]{},motion[9]{};
   int stat=featureSum(p,k,8,ordinary),stat4=featureSum(p,k,4),stat0=featureSum(ww,k);
   int d=main0.score(v,r,20,motion),large=high.score(v,r),short4=low.score(v,r);
   int eq=min({4,int(bb.size()),int(xx.size())}),cnt=min(IQ.u[r].size(),EQ.u[r].size());
   int own=IQ.score(v,r,cnt),all=EQ.score(v,r,cnt);
   auto*dest=acc.ref0(e);int used=0;
   auto send=[&](int z,int reads){dest[used++].push(y,q,z,reads);};
   const int nst=p.size(),nd=main0.u[r].size(),nf4=min(4,nst),slot=fused(stat,d);
   send(0,0);
   send(fused(stat,0),nst);
   send(fused(0,d),nd);
   send(slot,nst+nd);
   send(fused(stat,large),nst+high.u[r].size());
   send(fused(stat4,short4),nf4+low.u[r].size());
   send(fused(stat,d8.score(v,r)),nst+d8.u[r].size());
   send(fused(stat4,fast.score(v,r)),nf4+fast.u[r].size());
   send(fused(stat0,d),ww.size()+nd);
   send(fused(stat,a2.score(v,r)),nst+a2.u[r].size());
   send(fused(stat,orig.score(v,r)),nst+orig.u[r].size());
   send(fused(stat0,0),ww.size());
   send(fused(0,d,0,16),nd);
   send(fused(featureSum(bb,k,4),own),min(4,int(bb.size()))+cnt);
   send(fused(featureSum(xx,k,4),all),min(4,int(xx.size()))+cnt);
   send(fused(featureSum(bb,k,eq),own),eq+cnt);
   send(fused(featureSum(xx,k,eq),all),eq+cnt);
   send(fused(0,own),cnt);
   send(fused(0,all),cnt);
   int so=0,mo=0;double ref=paid(y,q),bit=paid(y,odds(q,slot));
   for(int i=0;i<9;i++)if(i!=dir){
    so+=ordinary[i];mo+=motion[i];
    auto&w=roles[r][i];w.n++;w.nstatic+=ordinary[i]!=0;w.ndynamic+=motion[i]!=0;
    int rp=fused(stat-ordinary[i],d-motion[i]);int ri=odds(q,rp);
    w.updated+=ri!=odds(q,slot);w.delta+=paid(y,ri)-bit;
   }
   send(fused(stat-so,d-mo),nst+nd);send(fused(stat-so,d),nst+nd);send(fused(stat,d-mo),nst+nd);
   int lateDyn=0;
   for(auto&[j,w]:main0.u[r])lateDyn+=late->value(idx,j,e)*w;
   send(fused(stat,lateDyn),nst+nd);
   send(fused(0,lateDyn),nd);
   for(int count:{1,2,4})send(fused(featureSum(p,k,count),short4),min(count,nst)+low.u[r].size());
   send(fused(0,EQ.score(v,r),0,14),EQ.u[r].size());
   send(fused(stat,heavy.score(v,r)),nst+heavy.u[r].size());
   send(fused(stat4,tiny.score(v,r)),nf4+tiny.u[r].size());
   send(fused(0,cheap.score(v,r),0,14),cheap.u[r].size());
   assert(used==int(names.size()));
   base+=ref;gain+=ref-bit;red+=ref-paid(y,odds(q,fused(stat4,short4)));larg+=ref-paid(y,odds(q,fused(stat,large)));
   mem->update(e,idx);buf[it&3]=e;chosen[it&3]=idx;++it;
  });
  finish();
  acc.write(out,s.i);
  for(int t=0;t<NT;t++)for(int i=0;i<9;i++)if(roles[t][i].n){
   auto&r=roles[t][i];rel<<s.i<<','<<t<<','<<i<<','<<r.n<<','<<r.nstatic<<','<<r.ndynamic<<','<<r.updated<<','<<r.delta<<'\n';
  }
  cerr<<s.i<<' '<<clock()/double(CLOCKS_PER_SEC)<<'\n';
 }
}
