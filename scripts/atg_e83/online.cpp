// Out-of-training screening. No fitted parameters from the evaluated stream.
// Estimate local log odds error relative to the deployed conditional row.
#include "probe.hpp"
#include "model.hpp"
using namespace std;
using namespace e8;
#include "extend.inc"
#include <sstream>
#include <iomanip>
struct Cell{
 double s=0,h=0;
 int shift(double a){
    const double x=s/(h+a);
    return bound(int(round(16*asinh(x)/log(2.))));
 }
 void update(double p,unsigned y,double cap){
    if(h>=cap) {s*=.5;h*=.5;}
    s+=y-p;h+=p*(1-p);
 }
};
struct Trial{unsigned id; double prior,cap;int key;string name;vector<Cell> table;double sum[G]{};
 Trial(string n,int k,double a,double t):prior(a),cap(t),key(k),name(n),table(8192){}
};
int main(int argc,char**argv){
 string root=argv[1];
 core.read(root+"/base.tbl"); teacher83.read(root+"/selected.tbl");
 Policy layer;layer.read(root+"/"+argv[3]+".tbl");
 vector<Trial> alg;
 const char* names[]={"family","ctx","width","familyQ","support","node","edge","phase","exposure","rank","motion","band","clock","shape","count","site","partition","neighbour","sgn","trig","ctxrank","area","gx","qy","entry","coeff","recent","coarse","age","local","geom","prior1","prior2","axis","dc","error","ones","mass","sig","level","last","orientation"};
 int K=sizeof(names)/sizeof(*names);
 for(int i=0;i<K;++i)for(auto z:vector<pair<double,double>>{{32.,128.},{128.,1e12}})alg.emplace_back(names[i],i,z.first,z.second);
 ofstream out(root+"/online-"+argv[3]+".csv");
 out<<"case,model,ridge,cap,group,delta\n";
 ifstream input(root+"/"+argv[2]+".txt");string role,name;int len;
 while(input>>role>>name>>len){
   for(auto&z:alg)fill_n(z.sum,G,0.);
   for(int i=0;i<len;i++){
     for(auto&z:alg)fill(z.table.begin(),z.table.end(),Cell{});
     Flow state83{};Path path{};string pre=root+"/data/"+name+"/"+to_string(i);
     ifstream b(pre+".ev",ios::binary),v(pre+".view",ios::binary),e(pre+".extra",ios::binary);
     Raw x;Evidence u;View a;
     while(b.read((char*)&x,sizeof x)){
        if(x.ctx==65535)break;
        if(x.ctx==65534){path.ep(x.x);continue;}
        if(!v.read((char*)&a,sizeof a)||!e.read((char*)&u,sizeof u))abort();
        unsigned c=x.ctx,r=x.st>>6,y=x.x,g=family(c);int d=path.adjust(c);
        Features f(path,c,r,a,d);
        unsigned base=teacher83.eval(c,r,d,f);Features z=f;state83.begin(a.node,a.tu);extend(z,a,u,base,c,g,state83,r);state83.commit(g,r,base,y);
        unsigned q=layer.eval(c,base,0,z);
        double p=prob(q);
        int memo[]={0,int(c),int(q>>8),int(q>>6),z.f[110]>>2,int(a.lw+a.lh),int(a.edge),int(a.phase),int((base>r)+2*(base<r)),int(a.step),int(a.mode),int(a.plane),f.f[78],int(a.lw>a.lh)+2*int(a.lw<a.lh),int(a.nz>=3),int(a.site/32),int(a.part),z.f[22]+z.f[23],int(q>base)+2*int(q<base),int(d>=0),int(2*c+(q>>8)),int((a.lw+a.lh)/3),int(a.x<2),int(a.y<2),int(path.ordinal==0),int(a.kind),int(path.lastRow>>6),int(q>>7),f.f[85],int(a.state),int(a.qt),int(path.tok[0]>>1),int(path.tok[1]>>1),int(u.axis),int(a.ptr<=1),int(f.f[76]),int(f.f[67]),z.f[45],f.f[84],int(a.kind>1),int(a.ptr<=4),int(a.x>a.y)};
        for(auto &x:alg){
            int j=x.key;
            unsigned k=(j==1||j==20||j==31||j==32)?unsigned(memo[j]):g*256+(memo[j]&255);
            Cell& cell=x.table[k];
            int s=cell.shift(x.prior);
            unsigned u=core.row(q,s);
            x.sum[g]+=core.ll[q][y]-core.ll[u][y];
            cell.update(p,y,x.cap);
        }
        path.push(c,r,a,y);
     }
   }
   for(auto&z:alg)for(unsigned g=0;g<G;g++)out<<name<<","<<z.name<<","<<z.prior<<","<<z.cap<<","<<GNAME[g]<<","<<z.sum[g]<<"\n";
   cout<<name<<endl;
 }
}
