from common import *
def create():
 b=(lab/'affine.hpp').read_text()
 b=b.replace('float err;','float err,coef;')
 b=b.replace('  if(variant==0)return;','''  float error=v.y-(v.r==512?.5f:(v.r+.5f)/512.f);
  c.coef=(variant==0?0.f:variant==1?-.5f:variant==2?.5f:variant==3?error:(error<=-.33f?-.5f:error>=.33f?.5f:0.f));''')
 b=b.replace('variant==1?retention(j):','').replace('   u=smooth(u);','   u=smooth(u)+c.coef*(c.ctx.z[j]-c.old.z[j]);')
 b=b.replace('   if(!variant)continue;','')
 b=b.replace('v=2*a-1,du=1-u*u,dv=1-v*v;','v=2*a-1,tau=u-c.coef*(c.ctx.z[j]-c.old.z[j]),du=1-tau*tau,dv=1-v*v;')
 b=b.replace('   adj.z[j]=key.z[j]+a*adj.z[j];','''   float toWrite=(1-a)*adj.z[j]*c.coef;
   adj.z[j]=key.z[j]+a*adj.z[j];
   key.z[j]+=toWrite;''')
 b=b.replace('if(variant)push','push').replace('if(variant==2)push','push')
 b=b.replace('"work/"','"path2/work/"')
 put(srcdir/'writeback.hpp',b)
 for tag in ('train','score'):
  r=(lab/f'aff{tag}.cpp').read_text().replace('affine.hpp','writeback.hpp')
  r=r.replace('mode<3;','mode<5;').replace('h<3;','h<5;').replace('k<=2;k++','k<=4;k++')
  r=r.replace('tables/train','path2/tables/Wtrain').replace('tables/S','path2/tables/W').replace('"S"+to_string','"W"+to_string')
  r=r.replace('for(int j=1;j<=epo;j++)','for(int j=4;j<=epo;j+=2)').replace('num_threads(3)','num_threads(3)')
  put(srcdir/f'w{tag}.cpp',r)
  compile2('w'+tag)
if __name__=='__main__':create()
