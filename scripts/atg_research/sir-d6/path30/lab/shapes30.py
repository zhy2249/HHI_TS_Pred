from thirty import *
def emit():
 s=(lab30/'delta30.hpp').read_text()
 s=s.replace('struct Matrix{','struct alignas(32) Role { float u[8],sum[8],gate[8]; };\nstruct Matrix{\n Role ext[37]{};').replace('K*56+words*8','24*37+K*56+words*8')
 s=s[:s.index('template<int kind,int mask>inline void work')]
 s+=r'''template<int kind,int news,int mask>inline void work(const Tile&t,const Matrix&m,Matrix&g,Tape*temp,float truth){
 auto zero=_mm256_setzero_ps(),unit=_mm256_set1_ps(1),lo=_mm256_set1_ps(-24),hi=_mm256_set1_ps(24);auto h=zero;
 for(int i=-t.before;i<t.n;i++){
  auto&x=t.p[i];auto&v=m.rec[x.slot];auto&b=m.ext[x.role];int y=x.a&1;
  auto f=assemble<mask>(m,x.key),z=_mm256_add_ps(h,f);
  auto level=_mm256_set1_ps(x.s/64.f);
  if(i>=0){
   auto&o=temp[i];_mm256_store_ps(o.h,h);_mm256_store_ps(o.z,z);
   auto w=_mm256_load_ps(v.read);
   if constexpr(news&1)w=_mm256_fmadd_ps(_mm256_load_ps(b.u),_mm256_set1_ps(float((x.u>>1)-128)/128),w);
   if constexpr(news&2)w=_mm256_fmadd_ps(_mm256_load_ps(b.sum),level,w);
   auto dot=_mm256_fmadd_ps(w,z,_mm256_mul_ps(x.feature(),_mm256_load_ps(v.obs)));
   float out=prior[x.u]+x.s*float(M_LN2/64.)+sum8(dot);
   float p=1.f/(1.f+expf(-clamp(out,-16.f,16.f))),q=((x.a>>1)+.5f)/512;
   o.err=(q-p)+truth*(y-q);
  }
  auto u=_mm256_fmadd_ps(_mm256_load_ps(v.drive),level,_mm256_load_ps(v.bias[y]));
  auto a=_mm256_load_ps(v.decay);
  if constexpr(kind==0)h=_mm256_fmadd_ps(a,h,_mm256_fmadd_ps(f,_mm256_load_ps(v.gate),u));
  if constexpr(kind==1)h=_mm256_sub_ps(_mm256_fmadd_ps(a,z,u),f);
  if constexpr(kind==2)h=_mm256_fmadd_ps(_mm256_load_ps(b.gate),f,_mm256_sub_ps(_mm256_fmadd_ps(a,z,u),f));
  if constexpr(kind==3)h=_mm256_fmadd_ps(a,h,u);
  h=_mm256_max_ps(lo,_mm256_min_ps(hi,h));
 }
 _mm256_store_ps(temp[t.n].h,h);
 auto adj=zero;
 for(int i=t.n;i-->0;){
  auto&x=t.p[i];auto&r=m.rec[x.slot];auto&v=g.rec[x.slot];int y=x.a&1;auto&b=m.ext[x.role];auto&d=g.ext[x.role];
  auto nxt=_mm256_load_ps(temp[i+1].h);
  adj=_mm256_and_ps(adj,_mm256_and_ps(_mm256_cmp_ps(lo,nxt,_CMP_LT_OQ),_mm256_cmp_ps(nxt,hi,_CMP_LT_OQ)));
  auto z=_mm256_load_ps(temp[i].z),h0=_mm256_load_ps(temp[i].h);
  auto e=_mm256_set1_ps(temp[i].err);
  pull29::add(v.read,z,e);pull29::add(v.obs,x.feature(),e);
  _mm256_store_ps(v.bias[y],_mm256_add_ps(_mm256_load_ps(v.bias[y]),adj));
  auto level=_mm256_set1_ps(x.s/64.f);
  pull29::add(v.drive,adj,level);auto w=_mm256_load_ps(r.read);
  if constexpr(news&1){
   auto r0=_mm256_set1_ps(float((x.u>>1)-128)/128);
   pull29::add(d.u,z,_mm256_mul_ps(e,r0));w=_mm256_fmadd_ps(_mm256_load_ps(b.u),r0,w);
  }
  if constexpr(news&2){pull29::add(d.sum,z,_mm256_mul_ps(e,level));w=_mm256_fmadd_ps(_mm256_load_ps(b.sum),level,w);}
  auto read=_mm256_mul_ps(e,w);
  auto next=_mm256_fmadd_ps(adj,_mm256_load_ps(r.decay),read);
  auto current=read;
  if constexpr(kind==1||kind==2){current=_mm256_sub_ps(next,adj);pull29::add(v.decay,z,adj);}
  if constexpr(kind==0||kind==3)pull29::add(v.decay,h0,adj);
  if constexpr(kind==0){
   current=_mm256_fmadd_ps(adj,_mm256_load_ps(r.gate),current);pull29::add(v.gate,_mm256_sub_ps(z,h0),adj);
  }
  if constexpr(kind==2){
   current=_mm256_fmadd_ps(adj,_mm256_load_ps(b.gate),current);pull29::add(d.gate,_mm256_sub_ps(z,h0),adj);
  }
  deposit<mask>(g,x.key,current);
  adj=next;
 }
}
}
'''
 put(lab30/'flex30.hpp',s)
 t=(lab30/'train30.cpp').read_text().replace('"delta30.hpp"','"flex30.hpp"')
 t=t.replace('int slot=j/(K*56)?7:(j%56)/8;', 'int z=j-24*37;int slot=z<0?(j%24<16?0:6):z>=K*56?7:(z%56)/8;')
 t=t.replace('if(slot==6&&kind!=2)continue;','if(slot==6&&((z<0&&kind!=2)||(z>=0&&kind!=0)))continue;')
 t=t.replace('template<int kind,int mask>void fit','template<int kind,int news,int mask>void fit').replace('work<kind,mask>','work<kind,news,mask>').replace('label="M"+to_string(mask)+"d"+to_string(kind)','label="G"+to_string(kind)+"r"+to_string(news)+"m"+to_string(mask)')
 t=t[:t.index('  if(name=="base")')]
 choices=[(i,j,255)for i,j in ((0,3),(1,3),(2,3),(3,3),(2,0),(0,1),(0,2))]+[(2,3,15),(2,3,240),(2,3,1023)]
 for i,j,k in choices:
  t+=f'  if(name=="G{i}r{j}m{k}"){{fit<{i},{j},{k}>(data,6);continue;}}\n'
 t+='  abort();\n }\n}\n'
 put(lab30/'fit30.cpp',t)
if __name__=='__main__':emit()
