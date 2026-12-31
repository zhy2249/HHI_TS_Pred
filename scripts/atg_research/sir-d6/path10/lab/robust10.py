from ten import *
def patch(s,a,b,n=1):
 assert s.count(a)==n,(a,s.count(a));return s.replace(a,b)
def gen():
 s=(lab9/'dual9.hpp').read_text().replace('path9/work/','path10/work/')
 s=patch(s,'Vec old,ctx,dir,gate,write;', 'Vec old,ctx,dir,gate,write,act;')
 s=patch(s,'explicit Model(int k):x(Extended),branch(k){}','''int rule=0;
 explicit Model(int k):x(Extended),branch(6),rule(k){}
 inline bool memory()const{return rule==2||rule==4||rule==6||rule==7;}
 inline float bend(float z,int j,float&der)const{
  if(!rule){der=1.f;return z;}
  if(rule==1||rule==2||rule==5||rule==6||rule==7){
   float lim=rule<=2?1.f:.5f;
   if(rule==7&&(j&1)){der=1.f;return z;}
   der=abs(z)<lim?1.f:0.f;return clamp(z,-lim,lim);
  }
  der=z<0?.25f:1.f;return z*der;
 }''')
 s=patch(s,'   c.ctx.z[j]=z;','   c.ctx.z[j]=bend(z,j,c.act.z[j]);')
 s=patch(s,'   st.z[j]+= (1-a)*(u-st.z[j]);','''   if(memory())st.z[j]=c.ctx.z[j]-c.feed.z[j];
   st.z[j]+= (1-a)*(u-st.z[j]);''')
 s=patch(s,'key.z[j]=c.err*c.dir.z[j];','key.z[j]=c.err*c.dir.z[j]*c.act.z[j];')
 s=patch(s,'gate.z[j]=adj.z[j]*(c.old.z[j]-u)','gate.z[j]=adj.z[j]*((memory()?c.ctx.z[j]-c.feed.z[j]:c.old.z[j])-u)')
 s=patch(s,'float back=update*c.dir.z[j];adj.z[j]=back+a*adj.z[j];','''float back=update*c.dir.z[j]*c.act.z[j];
   float recur=a*adj.z[j];
   adj.z[j]=back+(memory()?c.act.z[j]*recur:recur);
   if(memory())back+=recur*(c.act.z[j]-1.f);''')
 put(lab10/'robust10.hpp',s)
 for a,b in [('fitdual','learn10'),('ratedual','fee10')]:
  s=(lab9/(a+'.cpp')).read_text().replace('"dual9.hpp"','"robust10.hpp"').replace('path9/tables/D','path10/tables/C').replace('"D"+to_string(H)','"C"+to_string(H)')
  if a=='fitdual':
   s=patch(s,'assert(argc==2);','assert(argc==4);int first=stoi(argv[2]),last=stoi(argv[3]);')
   s=patch(s,'for(int h=0;h<8;h++)','for(int h=first;h<last;h++)')
   s=patch(s,'if(!h&&j','if(h==first&&j')
   s=patch(s,'+to_string(H)+".csv"','+to_string(H)+"_"+to_string(first)+".csv"')
  else:
   s=patch(s,'for(int k=0;k<8;k++)for(int j=4;j<=epo;j+=2){','for(int k=stoi(argv[3]);k<stoi(argv[4]);k++)for(int j=epo;j<=epo;j++){')
   s=patch(s,'+"_"+part+".csv"','+"_"+to_string(epo)+"_"+argv[3]+"_"+part+".csv"')
  put(lab10/(b+'.cpp'),s)
if __name__=='__main__':gen()

