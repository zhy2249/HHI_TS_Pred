from robust10 import *
def build_metric():
 s=(lab9/'gram9.cpp').read_text().replace('path9/work/','path10/work/')
 s=patch(s,' int16_t v[16],x[16];int16_t id;', ' int16_t v[16],x[16],z0[16];int16_t id;int8_t scale[16]{};uint16_t keys[16];')
 s=patch(s,'  if(id<0)return;','''  _mm256_storeu_si256((__m256i*)z0,_mm256_add_epi16(p.feed,_mm256_loadu_si256((const __m256i*)p.state.h)));
  for(int k=0;k<12;k++)keys[k]=a.in(k);
  for(int k=0;k<4;k++)keys[12+k]=baseRead+a.out(k);
  if(id<0)return;''')
 s=patch(s,'   x[j]=p.state.h[j]+u-', '''   scale[j]=abs(int(B[j]))<6000?int(nibble(net.code,bank*16+j))-5:0;
   x[j]=p.state.h[j]+u-''')
 s=patch(s,' double maxEntry=0;',r''' double maxEntry=0;
 double weight[baseWrite][16][16]{};
 void project(const Row&u,double w,const double*d,const double Q[16][16],double*c,double*a){
  // Sample by event count; the full reverse state is updated even at skipped events.
  if((uint32_t(events)*2654435761u >>29)!=0)return;
  double m[16]{},adj[16]{},h=w;
  if(u.id>=0){
   for(int i=0;i<16;i++){
    m[i]=(1.-a[i])*u.scale[i]*.25;
    for(int k=0;k<16;k++)adj[i]+=Q[i][k]*c[k];
    h+=adj[i]*c[i];
   }
  }
  alignas(32)double G[2][16][16];
  for(int i=0;i<16;i++){
   #pragma omp simd
   for(int j=0;j<16;j++){
    G[0][i][j]=(h*d[i]*d[j]-m[i]*adj[i]*d[j]-d[i]*m[j]*adj[j]+m[i]*Q[i][j]*m[j])/65536.;
    G[1][i][j]=h*(future9::unit/256.)*(future9::unit/256.)*double(u.z0[i])*double(u.z0[j]);
   }
  }
  for(int t=0;t<16;t++){
   auto&b=weight[u.keys[t]];
   auto&g=G[t>=12];
   for(int i=0;i<16;i++){
    #pragma omp simd
    for(int j=0;j<16;j++)b[i][j]+=g[i][j];
   }
  }
 }''')
 s=patch(s,'    for(int i=0;i<16;i++){\n     double tr=', '    project(u,w,d,Q,c,a);\n    for(int i=0;i<16;i++){\n     double tr=')
 s=patch(s,'   }else{\n    for(int i=0;i<16;i++)','   }else{\n    project(u,w,d,Q,c,a);\n    for(int i=0;i<16;i++)')
 s=patch(s,'  p5::save5("path10/work/"+name+to_string(t)+".gram"', '''  p5::save5("path10/work/"+name+to_string(t)+".metric",b.weight,sizeof b.weight);
  p5::save5("path10/work/"+name+to_string(t)+".gram"''')
 put(lab10/'metric10.cpp',s)
if __name__=='__main__':build_metric()

