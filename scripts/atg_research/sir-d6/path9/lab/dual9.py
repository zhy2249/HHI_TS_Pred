from transport9 import *
def build():
 s=(lab9/'transport9.hpp').read_text()
 s=s[:s.index('  float r=prior[v.r]')]+'''  float d=c.out+prior[v.r]-prior[v.raw];
  c.drive=clamp(d,-2.f,2.f);c.der=abs(d)<2.f;
'''+s[s.index('  c.coef=v.y'):]
 s=edit(s,[('Extended=Link+96','Free=Link+96,Extended=Free+48'),(' int variant=3,mode;',' int variant=3,mode=4,branch;'),('x(Extended),mode(k)','x(Extended),branch(k)'),(' float query(const NodeEvent&v,Cell&c){',''' float pre(const NodeEvent&e)const{return clamp(prior[e.r]-prior[e.raw],-2.f,2.f);}
 bool readout()const{return branch==3||branch==4||branch==6||branch==7;}
 float factor()const{return readout()?.25f:1.f;}
 bool contrast()const{return branch==2||branch==4;}
 float query(const NodeEvent&v,Cell&c){'''),
 ('for(int i=1;i<4;i++)c.dir.add','for(int i=1;i<(branch==7?3:4);i++)c.dir.add'),
 ('  float y=0;','''  float y=0,step=pre(v)*factor();'''),
 ('   c.ctx.z[j]=z;','''   if(branch){
    float c0=x[Link+2*v.group].z[j],c1=x[Link+2*v.group+1].z[j];
    float a=branch>=5?x[Free+v.group].z[j]:(contrast()?.5f*(c1-c0):-.5f*(c0+c1));
    if(readout())c.dir.z[j]+=step*a;else z+=step*a;
   }
   c.ctx.z[j]=z;'''),
 (' void back(const NodeEvent&e,const Cell&c,Vec&adj){',''' void receive(const NodeEvent&e,const Cell&c,float delta){
  if(!branch)return;
  Vec v;float d=pre(e)*factor()*delta;
  for(int j=0;j<H;j++)v.z[j]=(readout()?c.ctx.z[j]:c.dir.z[j])*d;
  if(branch>=5)push(Free+e.group,v);
  else{
   for(int j=0;j<H;j++)v.z[j]*=-.5f;
   push(Link+2*e.group,v);
   if(contrast())for(int j=0;j<H;j++)v.z[j]=-v.z[j];
   push(Link+2*e.group+1,v);
  }
 }
 void back(const NodeEvent&e,const Cell&c,Vec&adj){'''),
 ('  if(!e.stop(variant)){\n   for','  if(!e.stop(variant)){\n   receive(e,c,c.err);\n   for'),
 ('  for(int j=0;j<H;j++){\n   const bool bias','  receive(e,c,update);\n  for(int j=0;j<H;j++){\n   const bool bias'),
 ('for(int i=0;i<4;i++)push(baseRead','for(int i=0;i<(branch==7?3:4);i++)push(baseRead')])
 put(lab9/'dual9.hpp',s)
 for a,b in [('check9','testdual'),('train9','fitdual'),('score9','ratedual')]:
  v=(lab9/(a+'.cpp')).read_text().replace('transport9.hpp','dual9.hpp')
  v=v.replace('mode<6','mode<8').replace('h<6','h<8').replace('k<6','k<8').replace('path9/tables/T','path9/tables/D').replace('"T"+to_string(H)','"D"+to_string(H)')
  put(lab9/(b+'.cpp'),v)
if __name__=='__main__':build()
