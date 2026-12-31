#include "q16.hpp"
struct Case{string name;int precision,gate;bool useExp;};
int main(int argc,char**argv){
 setup();assert(argc==2);string part=argv[1];assert(part=="select"||part=="check");
 Model m(2);m.load("S16_2_4");
 vector<Case>cases={{"byte",8,8,false},{"block",8,8,true},{"shift",8,4,true},{"four",4,4,true}};
 vector<IntModel>bank(cases.size());
 for(size_t i=0;i<cases.size();i++){
  auto &c=cases[i];IntModel q;q.make(m,c.precision,c.gate,c.useExp);
  auto file="work/"+c.name+".q16";
  if(part=="select")q.dump(file);
  bank[i].load(file);
  assert(!memcmp(&q,&bank[i],sizeof q));
 }
 ifstream l("work/"+part+".txt");Meta a;
 ofstream out("tables/quant_"+part+".csv");out<<setprecision(15)<<"i,label,mode,n,used,changed,drift,baseline,gain,origin,steps,err\n";
 int nr=0;
 while(a.next(l)){
  Input v(a);Extra u(a);vector<Atom>e(v.n);vector<int>pred(v.n);
  for(unsigned i=0;i<v.n;i++)e[i].set(v[i],u[i]);
  m.clear();Cell cell;
  for(unsigned i=0;i<v.n;i++){
   auto&f=e[i];if(!i||v[i].seq!=v[i-1].seq)m.clear();
   pred[i]=f.r;if(f.pass())continue;
   pred[i]=interval(f.r,.75f*m.query(f,cell));m.commit(f,cell);
  }
  for(unsigned i0=0;i0<cases.size();i0++){
   auto&q=bank[i0];State h;
   struct Row{long n=0,used=0,changed=0,drift=0,steps=0,err=0;double base=0,gain=0,origin=0;};Row score[38];
   for(unsigned i=0;i<v.n;i++){
    auto&f=e[i];auto&ev=v[i];if(!i||ev.seq!=v[i-1].seq)h.reset();
    int a0=q.row(h,f);auto&z=score[ev.role];
    int b=ev.role==37?512:ev.u;
    z.n++;z.used+=!f.pass();z.drift+=pred[i]!=a0;z.changed+=a0!=f.r;
    z.base+=price[b][ev.y]-price[f.r][ev.y];
    z.gain+=price[f.r][ev.y]-price[a0][ev.y];
    z.origin+=price[f.r][ev.y]-price[pred[i]][ev.y];
    if(i%53==0&&!f.pass()){
     State copy=h;Atom t=f;t.y^=1;
     int b0=q.row(copy,t);q.commit(copy,t,f.y);
     assert(a0==b0);
     q.commit(h,f,f.y);assert(!memcmp(&h,&copy,sizeof(State)));z.steps++;
     for(int j=0;j<H;j++)if(abs(h.h[j])>1024)z.err++;
    }else q.commit(h,f,f.y);
   }
   for(int u=0;u<38;u++){
    auto&r=score[u];out<<a.id<<','<<cases[i0].name<<','<<u<<','<<r.n<<','<<r.used<<','<<r.changed<<','<<r.drift<<','<<r.base<<','<<r.gain<<','<<r.origin<<','<<r.steps<<','<<r.err<<'\n';
   }
  }
  cerr<<++nr<<" "<<a.id<<" "<<clock()/double(CLOCKS_PER_SEC)<<endl;
 }
}
