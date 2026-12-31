from thirtyfive import *
def emit(save=True):
 g=(lab34/'train34.hpp').read_text().replace('"orbit34.hpp"','"path35.hpp"').replace('path34/work/','path35/work/')
 g=g.replace('orbit34::describe(key,t[2],t[3],t[4],t[5],t[8],t[12]);','batch35::geometric(key,t[2],t[3],t[4],t[5],t[8],t[12],e.extra.quality,e.mode,e.lw,e.lh,e.plane,t[13]);')
 g=g.replace('auto f=assemble<mask>(m,x.key),z=_mm256_add_ps(h,f);','auto f=x.key.v[0]>=64?assemble<mask>(m,x.key):assemble<15>(m,x.key);auto z=_mm256_add_ps(h,f);')
 g=g.replace('((x.a>>1)+.5f)','(((x.a>>1)&511)+.5f)')
 g=g.replace('  auto u=_mm256_fmadd_ps(_mm256_load_ps(v.drive)', '  if(x.a&1024)continue;\n  auto u=_mm256_fmadd_ps(_mm256_load_ps(v.drive)')
 g=g.replace('  adj=_mm256_and_ps(adj,','  auto pending=adj;\n  if(x.a&1024)adj=zero;\n  adj=_mm256_and_ps(adj,')
 g=g.replace('  deposit<mask>(g,x.key,current);\n  adj=next;', '''  if(x.key.v[0]>=64)deposit<mask>(g,x.key,current);else deposit<15>(g,x.key,current);
  adj=(x.a&1024)?_mm256_add_ps(pending,read):next;''')
 assert g.count('x.a&1024')==3 and '(((x.a>>1)&511)+.5f)'in g and 'deposit<15>'in g
 a=(lab34/'retrain34.cpp').read_text().replace('train34.hpp','train35.hpp')
 a=a[:a.index('struct Original')]+r'''struct Saved{int16_t s,c;};
using Backup=vector<vector<Saved>>;
void prepare(Data&d,Backup&q){
 q.resize(d.samples.size());
 for(int j=0;j<d.samples.size();j++){
  q[j].reserve(d.samples[j].size());
  for(auto&t:d.samples[j])q[j].push_back({t.s,t.c});
 }
}
void start(Data&d,const Backup&q,Learn&net,int mode){
 auto plan=batch35::plans[mode];
 ifstream f("path34/work/R2p0.f32",ios::binary);f.read((char*)&net.m,sizeof(Matrix));assert(f&&f.peek()==EOF);
 int hist[64][64]{};
 for(int j=0;j<d.samples.size();j++){
  auto&v=d.samples[j];Saved cur{};int expect=-1;
  for(int i=0;i<v.size();i++){
   auto&x=v[i];auto&z=x.key;auto a=q[j][i];x.a&=1023;
   if(z.v[0]>=64){
    int k=z.v[9];assert((expect<0&&k<=1)||expect==k);
    int old=(z.v[3]&60)+min(3,k);
    batch35::stage(z,plan.common);
    hist[z.v[3]-64][old]++;
    if(k==1)cur=a;
    if(k>0){
     if(plan.score==1)a=cur;
     if(plan.score==2)a={};
    }
    if(batch35::hold(plan.end,k,x.a&1))x.a|=1024;
    expect=(k<7&&(x.a&1))?k+1:-1;
   }else assert(expect==-1);
   x.s=a.s;x.c=a.c;
  }
  assert(expect==-1);
 }
 if(plan.common){
  auto old=net.m;
  for(int i=0;i<64;i++){
   int n=0;double sum[8]{};
   for(int k=0;k<64;k++){
    int cnt=hist[i][k];n+=cnt;
    for(int f=0;f<8;f++)sum[f]+=double(cnt)*old.z[448+k].x[f];
   }
   for(int f=0;f<8;f++)net.m.z[448+i].x[f]=sum[f]/max(1,n);
  }
 }
}
''' +a[a.index('template<int mask>void fit'):]
 a=a.replace('"R"+to_string(mode)','"P"+to_string(mode)').replace('int epochs=4;','int epochs=j0?3:5;').replace('.00125f:.0032f','.00115f:.004f').replace('v<=8','v<=17').replace('if(v==8)fit<31>', 'if(batch35::plans[v].banks==8)fit<255>')
 for k,r in [('train35.hpp',g),('train35.cpp',a)]:
  if save:put(lab35/k,r)
  assert (lab35/k).read_text()==r
if __name__=='__main__':emit()
