from fields import *
s=(G/'lab/fit.cpp').read_text()
s=s[s.index(' size_t n()'):s.index(' void save(')]
s=s.replace('float d[3]','float d[4]').replace('<3;','<4;').replace('array<Stats,3>','array<Stats,4>')
s=s.replace('score[i]+=d[t[i]][k[i]]','if(!late||!short0[i])score[i]+=d[t[i]][k[i]]')
s=s.replace('if(c==255)continue;', 'if(c==255||(late&&short0[i]))continue;')
s=s.replace('return bank?(m[0]*m[0]+m[1]*m[1]+m[2]*m[2])/3.:1.;','return inner_product(m.begin(),m.end(),m.begin(),0.)/ax;')
s=s.replace('Hit a=stats(id);Unit b;b.id=id;', 'Unit b;b.id=id;').replace('double g=propose(b,a,true);','double g=propose(b,stats(id),true);')
s=s.replace('diff();double best=-1;', 'late=j>=cap;diff();double best=-1;')
s=s.replace('if(step*max({abs(u.m[0]),abs(u.m[1]),abs(u.m[2])})>16)continue;', 'if(step*max({abs(u.m[0]),abs(u.m[1]),abs(u.m[2]),abs(u.m[3])})>16)continue;')
s=s.replace('for(int zero=0;zero<16;zero++)','for(int zero=(bits==4?0:128);zero<=(bits==4?15:128);zero++)')
s=s.replace(',0,15)',',0,(1<<bits)-1)')
s=s.replace('auto&u=units[side?int(units.size())-1-i:i];','int j0=side?int(units.size())-1-i:i;late=j0>=cap;auto&u=units[j0];')
s=s.replace('double g=propose(b,stats(id),true);','double g=propose(b,stats(id),true);')
out='''#include "dataset.inc"\n'''+s+'''
};
int main(int argc,char**argv){
 req(argc==15,"folder f all stride n cap bits policy pool penalty balance passes init dest");
 Data d;d.id=stoi(argv[2]);int n=stoi(argv[5]);d.cap=stoi(argv[6]);d.bits=stoi(argv[7]);d.policy=stoi(argv[8]);d.lambda=stod(argv[10]);
 string init=argv[13],dest=argv[14];int passes=stoi(argv[12]);
 req(n>0&&n<=budget[d.id]&&d.cap>0&&d.cap<=n,"resource limit");
 d.read(argv[1],stoi(argv[3]),stoi(argv[4]),argv[9],stoi(argv[11]));
 if(init=="greedy")d.greedy(n);
 else if(init=="orig"){
  for(auto j:d.dict)if(kind[d.id][j]==2||kind[d.id][j]==4){
    Unit u;u.id=j;for(int k=0;k<d.ax;k++)u.m[k]=d.id==6?int(k==owner[d.id][j]):1;d.units.push_back(u);
  }
 }else{
  Bank base;base.read(init);req(n<=int(base.units.size()),"bad initial addresses");
  for(int j=0;j<n;j++){
   Unit u;u.id=base.units[j].id;u.m=base.units[j].m;
   if(d.policy==0){for(int k=0;k<d.ax;k++)u.m[k]=1;}
   d.units.push_back(u);
  }
 }
 req(int(d.units.size())==n,"length");
 for(int j=0;j<passes;j++)d.sweep(j%2,d.policy>0&&j%2==0,false);
 for(int k=0;k<n;k++){d.late=k>=d.cap;auto& u=d.units[k];d.shift(u,-1);d.quantize(u);d.shift(u,1);}
 d.sweep(0,false,true);d.sweep(1,false,true);d.save(dest);
}
'''
put(lab/'fit.cpp',out)
