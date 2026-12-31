from common import *
def create():
 s=(srcdir/'writeback.hpp').read_text().replace('float err,coef;','Vec feed,deriv;float err,coef;')
 s=s.replace('   c.ctx.z[j]+=c.old.z[j];y+=c.dir.z[j]*c.ctx.z[j];','''   c.feed.z[j]=c.ctx.z[j];
   float z=c.ctx.z[j]+c.old.z[j];
   float limit=variant==1?1.f:variant==2?.5f:10000.f;
   c.deriv.z[j]=float(abs(z)<limit);
   c.ctx.z[j]=clamp(z,-limit,limit);
   y+=c.dir.z[j]*c.ctx.z[j];''')
 i=s.index('  float error=');j=s.index('  c.gate=x[',i)
 s=s[:i]+'''  c.coef=variant==3?-1.f:variant==4?-.75f:-.5f;
'''+s[j:]
 s=s.replace('c.coef*(c.ctx.z[j]-c.old.z[j])','c.coef*c.feed.z[j]').replace('key.z[j]=c.err*c.dir.z[j];','key.z[j]=c.err*c.dir.z[j]*c.deriv.z[j];')
 put(srcdir/'combo.hpp',s)
 for tag in ('score','train'):
  r=(srcdir/f'w{tag}.cpp').read_text().replace('writeback.hpp','combo.hpp').replace('Wtrain','Ctrain').replace('tables/W','tables/C').replace('"W"+','"C"+')
  put(srcdir/f'c{tag}.cpp',r);compile2('c'+tag)
if __name__=='__main__':create()
