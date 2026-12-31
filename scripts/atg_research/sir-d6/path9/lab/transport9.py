from nine import *
def edit(s,changes):
 for x,y in changes:
  assert x in s,x
  s=s.replace(x,y)
 return s
def generate():
 s=(srcdir/'fold.hpp').read_text()
 z=edit(s,[('Extended=Start+node5::inputs*node5::nbin','Link=Start+node5::inputs*node5::nbin,Extended=Link+96'),('uint8_t ref=0;','uint8_t ref=0;uint16_t raw=512;'),('set(e,s);if(pass()', 'set(e,s);raw=e.role==37?512:e.u;if(pass()'),('float err,coef;','float err,coef,out,drive,der;'),(' int variant;',' int variant=3,mode;'),('x(Extended),variant(k)','x(Extended),mode(k)'),('  return y;','  c.out=y;return y;'),('  if(!v.stop(variant))return;','''  if(!v.stop(variant))return;
  float r=prior[v.r];float q=1.f/(1+expf(-clamp(r+c.out,-10.f,10.f)));
  float p=v.r==512?.5f:(v.r+.5f)/512.f;
  c.drive=0;c.der=0;
  if(mode==1||mode==4){
   float d=c.out+(mode==4?r-prior[v.raw]:0.f);
   c.drive=clamp(d,-2.f,2.f);c.der=abs(d)<2.f;
  }
  if(mode==2||mode==3){
   c.drive=mode==2?4*(q-p):2*(v.y-q);
   c.der=abs(r+c.out)>=10.f?0.f:(mode==2?4.f:-2.f)*q*(1-q);
  }
  if(mode==5)c.drive=2*(v.y-p);'''),('   st.z[j]+= (1-a)*(u-st.z[j]);','''   if(mode)u+=x[Link+2*v.group+v.y].z[j]*c.drive;
   st.z[j]+= (1-a)*(u-st.z[j]);'''),
 ('  for(int j=0;j<H;j++){\n   const bool bias=true;', '''  float update=c.err;
  if(mode){
   Vec inc;float q=0;
   for(int j=0;j<H;j++){
    float back=(1-c.gate.z[j])*adj.z[j];
    q+=back*x[Link+2*e.group+e.y].z[j];inc.z[j]=back*c.drive;
   }
   push(Link+2*e.group+e.y,inc);
   update+=q*c.der;
  }
  for(int j=0;j<H;j++){
   const bool bias=true;'''),('tau=u-f*c.feed.z[j]-g*target;','tau=u-f*c.feed.z[j]-g*target-(mode?x[Link+2*e.group+e.y].z[j]*c.drive:0);'),('float back=c.err*c.dir.z[j];','float back=update*c.dir.z[j];'),('dir.z[j]=c.err*c.ctx.z[j]+','dir.z[j]=update*c.ctx.z[j]+'),('    grad[v].z[j]=0;', '''    if(v>=Link)t.z[j]=clamp(t.z[j],-.75f,.75f);
    grad[v].z[j]=0;'''),('path6/work/','path9/work/')])
 put(lab9/'transport9.hpp',z)
 for old,new in [('foldtrain','train9'),('foldscore','score9')]:
  t=edit((srcdir/(old+'.cpp')).read_text(),[('fold.hpp','transport9.hpp'),('num_threads(3)','num_threads(2)'),('path6/tables/J','path9/tables/T'),('"J"+to_string(H)','"T"+to_string(H)')])
  put(lab9/(new+'.cpp'),t)
if __name__=='__main__':generate()
