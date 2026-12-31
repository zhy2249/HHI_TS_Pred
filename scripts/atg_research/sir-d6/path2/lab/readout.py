from common import *
def build():
 s=(lab/'affine.hpp').read_text().replace('if(variant==0)return;','').replace('variant==1?retention(j):','').replace('if(!variant)continue;','').replace('if(variant)push','push').replace('if(variant==2)push','push')
 s=s.replace(' float err;', ' Vec derivative;\n float err;')
 s=s.replace('   c.ctx.z[j]+=c.old.z[j];y+=c.dir.z[j]*c.ctx.z[j];','''   float a=c.ctx.z[j]+c.old.z[j],b=a,da=1;
   if(variant==1){b=clamp(a,-1.f,1.f);da=float(abs(a)<1.f);}
   if(variant==2){b=smooth(a);da=(1-b*b)*sqrtf(max(0.f,1-b*b));}
   if(variant==3){b=clamp(a,-.5f,.5f);da=float(abs(a)<.5f);}
   if(variant==4){
    float k=(j%2==0?.25f:-.25f);b=a;
    y+=k*(b*b);da=1;
   }
   c.ctx.z[j]=b;c.derivative.z[j]=da;y+=c.dir.z[j]*b;''')
 s=s.replace('key.z[j]=c.err*c.dir.z[j];','key.z[j]=c.err*(c.dir.z[j]*c.derivative.z[j]+(variant==4?((j%2==0)?.5f:-.5f)*c.ctx.z[j]:0.f));')
 s=s.replace('"work/"','"path2/work/"')
 put(srcdir/'readout.hpp',s)
 for tag in ('train','score'):
  z=(srcdir/f'w{tag}.cpp').read_text().replace('writeback.hpp','readout.hpp').replace('Wtrain16','Btrain16').replace('Wtrain','Btrain').replace('tables/W','tables/B').replace('"W"+','"B"+')
  put(srcdir/f'b{tag}.cpp',z);compile2('b'+tag)
if __name__=='__main__':build()
