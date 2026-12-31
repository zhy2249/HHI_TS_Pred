#include "first.hpp"
struct Hist {double g=0,h=0;int count=0;int offset=0;};
constexpr int Tot=2*NUM,Span=(1363+21)*64;
struct Stats{double val=0,cost=0;int n=0;};
constexpr int tagCount=2;
int main(int argc,char**argv){
 setup();Instance<false>old;old.init();
 vector<Hist>hf(tagCount*NUM*Span);
 ofstream table("path2/tables/scan.csv"),rev("path2/tables/hazards.csv");table<<setprecision(15)<<"i,anchor,by,feature,kind,n,bits,gain\n";rev<<"i,key,ct,ones,pred,old,mod,charge\n"<<setprecision(16);
 auto index=[](int tag,int j,int id,int key){return (tag*NUM+j)*Span+id*64+key;};
 for(int pass:{0,1}){
  ifstream l(pass?"work/select.txt":"work/train.txt");Meta m;int files=0;
  if(pass)for(auto&z:hf)z.offset=clamp(lround(z.g*16/log(2.)/(z.h+16.)),-32L,32L);
  while(m.next(l)){
   Input in(m);Extra ex(m);State state;Tracker history;
   Stats cost[2][Tot][6]{};map<int,array<double,6>>track;
   for(int i=0;i<int(in.n);i++){
    auto&e=in[i];auto&s=ex[i];if(!i||e.seq!=in[i-1].seq)state.reset();
    Atom z{};z.set(e,s);history.begin(e,s);
    if(high6(e)>=0){
     int rows[]={e.r,old.read(state,z)};Cond r;r.make(history,e,s);
     if(r.group==3&&s.val[8]==0){
      int key=100*history.cgbool+int(s.val[6]);auto&a=track[key];a[0]++;a[1]+=e.y;a[2]+=(rows[0]+.5)/512.;a[3]+=(rows[1]+.5)/512.;a[4]+=s.val[15];a[5]+=price[rows[0]][e.y];
     }
     for(int q=0;q<2;q++){
      double p=(rows[q]+.5)/512.,g=e.y-p,h=p*(1-p);int oldrow=rows[q];
      for(int j=0;j<NUM;j++)for(int a=0;a<2;a++){
       auto&b=hf[index(q,j,a?e.c+21:r.detail,r.x[j])];
       if(!pass){b.g+=g;b.h+=h;b.count++;}
       else{
        auto&v=cost[q][j+NUM*a][r.group];v.n++;v.cost+=price[oldrow][e.y];
        v.val+=price[oldrow][e.y]-price[table0[oldrow][b.offset+48]][e.y];
       }
      }
     }
    }
    history.post(e,s);old.update(state,z,e.y);
   }
   for(auto&[k,s]:track){rev<<m.id<<','<<k;for(auto x:s)rev<<','<<x;rev<<'\n';}
   if(pass)for(int q=0;q<2;q++)for(int j=0;j<Tot;j++)for(int u=0;u<6;u++){auto&t=cost[q][j][u];table<<m.id<<','<<q<<','<<j/NUM<<','<<names6[j%NUM]<<','<<u<<','<<t.n<<','<<t.cost<<','<<t.val<<'\n';}
   if(++files%10==0)cerr<<pass<<" "<<files<<endl;
  }
  assert(files==(pass?25:77));
 }
}
