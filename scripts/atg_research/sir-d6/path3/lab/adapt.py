from proj import *
previous=root/'path2/lab'
def change():
 b=(previous/'combo.hpp').read_text().replace('path2/work','path3/work')
 b=b.replace('struct Cell{','''constexpr int Extended=D6N+96;
struct Cell{''').replace('Vec feed,deriv;float err,coef;', 'Vec feed,first,second;float err,coef;')
 b=b.replace('x(D6N)','x(Extended)').replace('(D6N,','(Extended,').replace('(D6N)','(Extended)').replace('i<D6N','i<Extended')
 i=b.index('   float limit=');j=b.index('   y+=c.dir.',i)
 b=b[:i]+'''   c.ctx.z[j]=z;
'''+b[j:]
 i=b.index('  c.coef=');j=b.index('  c.gate=x[',i)
 b=b[:i]+'''  c.coef=v.y-(v.r==512?.5f:(v.r+.5f)/512.f);
  c.first=x[D6N+v.group];c.second=x[D6N+48+v.group];
'''+b[j:]
 b=b.replace('   u=smooth(u)+c.coef*c.feed.z[j];','''   float f=(variant==0||variant==2||variant==3)?0:c.first.z[j];
   float g=variant>=2?c.second.z[j]*c.coef:0;
   float v1=(variant==2||variant==5)?c.dir.z[j]:c.feed.z[j];
   u=smooth(u)+(f-1)*c.feed.z[j]+g*v1;''')
 i=b.index('  Vec key,dir,gate,val;');j=b.index('  for(int i=0;i<F;i++)push',i)
 b=b[:i]+'''  Vec key,dir,gate,val,d1,d2;
  for(int j=0;j<H;j++){
   const bool bias=variant==1||variant==4||variant==5;
   const bool read=variant==2||variant==5;
   float f=(bias?c.first.z[j]:0)-1;
   float g=variant>=2?c.second.z[j]*c.coef:0;
   float target=read?c.dir.z[j]:c.feed.z[j];
   float a=c.gate.z[j],u=c.write.z[j],v=2*a-1,tau=u-f*c.feed.z[j]-g*target;
   float du=1-tau*tau,dv=1-v*v,to=(1-a)*adj.z[j];
   val.z[j]=to*du*sqrtf(max(0.f,du));gate.z[j]=adj.z[j]*(c.old.z[j]-u)*.5f*dv*sqrtf(max(0.f,dv));
   float back=c.err*c.dir.z[j];adj.z[j]=back+a*adj.z[j];
   key.z[j]=back+to*(f+(read?0:g));
   dir.z[j]=c.err*c.ctx.z[j]+(read?to*g:0);
   d1.z[j]=to*c.feed.z[j];d2.z[j]=to*c.coef*target;
  }
  if(variant==1||variant==4||variant==5)push(D6N+e.group,d1);
  if(variant>=2)push(D6N+48+e.group,d2);
'''+b[j:]
 b=b.replace('grad[v].z[j]=0;', 'if(v>=D6N)t.z[j]=clamp(t.z[j],-2.f,2.f);\n    grad[v].z[j]=0;')
 put(srcdir/'adapt.hpp',b)
 for kind in ('train','score'):
  a=(previous/f'c{kind}.cpp').read_text().replace('combo.hpp','adapt.hpp').replace('path2/','path3/').replace('tables/C','tables/J').replace('"C"+','"J"+').replace('mode<5;','mode<6;').replace('h<5;','h<6;').replace('k<=4;k++','k<6;k++')
  if kind=='score':
   a=a.replace('assert(part=="select"||part=="train"||part=="check");','assert(part=="select");')
  put(srcdir/f'j{kind}.cpp',a);compile3('j'+kind)
if __name__=='__main__':change()
