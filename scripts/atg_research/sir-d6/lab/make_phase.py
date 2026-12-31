from data import *
def phase():
 b=(lab/'affine.hpp').read_text()
 # use the same input set and samplers as S16, with a signed affine map and two route alternatives
 start=b.index(' void commit(');end=b.index(' void load(',start)
 b=b[:start]+''' static inline bool landed(const Atom&e){
  return e.group==31?e.y==0:e.group<=13||e.group>16;
 }
 static inline int prev(int j){return (j&~3)+((j+3)&3);}
 static inline float sign(int j){return (j%4)?1.f:-1.f;}
 void commit(const Atom&e,Cell&c){
  c.gate=x[baseGate+e.id*2+e.y];c.write=x[baseWrite+e.id*2+e.y];
  const bool rotate=variant==1||(variant==2&&landed(e));
  for(int j=0;j<H;j++){
   auto&u=c.write.z[j];auto&a=c.gate.z[j];
   a=variant==0?smooth(a):.5f+.5f*smooth(a);
   float old=rotate&&j>=H/2?sign(j)*c.old.z[prev(j)]:c.old.z[j];
   u=smooth(u);st.z[j]=a*old+(1.f-abs(a))*u;
  }
 }
'''+b[end:]
 b=b.replace('float a=retention(j)*2-1;', 'float a=k==0?retention(j):retention(j)*2-1;')
 start=b.index('  Vec key,dir,gate,val;');end=b.index('  for(int i=0;i<F;i++)push',start)
 b=b[:start]+'''  Vec key,dir,gate,val,carry;
  bool rotate=variant==1||(variant==2&&landed(e));
  for(int j=0;j<H;j++){
   key.z[j]=c.err*c.dir.z[j];dir.z[j]=c.err*c.ctx.z[j];
   float a=c.gate.z[j],u=c.write.z[j],v=variant==0?a:(2*a-1),du=1-u*u,dv=1-v*v;
   int k=rotate&&j>=H/2?prev(j):j;
   float sigma=rotate&&j>=H/2?sign(j):1.f;
   val.z[j]=(1.f-abs(a))*adj.z[j]*du*sqrtf(max(0.f,du));
   gate.z[j]=adj.z[j]*(sigma*c.old.z[k]-(a>=0?u:-u))*(variant==0?1.f:.5f)*dv*sqrtf(max(0.f,dv));
   carry.z[k]=sigma*a*adj.z[j];
  }
  for(int j=0;j<H;j++)adj.z[j]=key.z[j]+carry.z[j];
'''+b[end:]
 b=b.replace('if(variant)push','push').replace('if(variant==2)push','push')
 put(lab/'phase.hpp',b)
 for mode in ['train','score']:
  z=(lab/('aff'+mode+'.cpp')).read_text().replace('affine.hpp','phase.hpp').replace('"S"+to_string','"R"+to_string').replace('tables/S','tables/R').replace('tables/train','tables/rtrain')
  put(lab/('rot'+mode+'.cpp'),z)
  compile0('rot'+mode,['-fopenmp'])
if __name__=='__main__':phase()
