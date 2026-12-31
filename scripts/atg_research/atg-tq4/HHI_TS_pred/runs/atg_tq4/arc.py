from replica import *
def make_arc():
 h=(R/'tilt.h').read_text()
 pos=h.index('   int st=0,')
 h=h[:pos]+'''   if(mode>=10){
      const int L=tu.lastPos[COMP_Y];int j0=scan[L].idx;const int lead=std::abs(y[j0]);
      int64_t norm=0;int n=0;
      for(int j=0;j<w*h;j++)if(y[j]){norm+=int64_t(y[j])*y[j];n++;}
      if(n==0)abort();
      const int g=gap(1),d=priceStep(2);
      const int center0=std::max(lead-d,1);
      int64_t dif=int64_t(lead)*lead-int64_t(center0)*center0;
      for(int j=0;j<w*h;j++)if(y[j]){
        int x=std::abs(y[j]);int mult=1;
        if(mode==10){
          const int64_t carry=(int64_t(d)*lead*x+norm/2)/norm;
          x=x-(j==j0?d:0)+int(carry);
        }else if(mode==11){
          x=x-(j==j0?d:0)+(d+n/2)/n;
        }else if(mode==12){
          x=(j==j0?x-d:x+priceStep(1));
        }else if(mode==13){
          x=int(std::lround((j==j0?center0:x)*sqrt(double(norm)/std::max(1.,double(norm-dif)))));
        }else if(mode==14){
          const int64_t carry=(int64_t(d)*lead*x+norm/2)/norm;
          x=x-(j==j0?d:0)+int(carry)+(j==j0?0:(g+16)/32);
        }
        (void)mult;
        y[j]=(y[j]<0?-1:1)*std::clamp(x,1,32767);
      }
      return;
   }
''' +h[pos:]
 (R/'orbit.h').write_text(h)
 s=(R/'pack.h').read_text().replace('const bool eligibleP1=lambda<std::exp2((qp.Qp(false)-3.)/3.-4.);','const bool eligibleP1=true;')
 s=s.replace('for(int m:{0,6,5,8})','for(int m:{0,8,10,11,12,13,14})').replace('for(int m:{0,6})','for(int m:{0,8})')
 (R/'orbit_measure.h').write_text(s)
def arc_patch(n,s):
 return pack(n,s).replace('"pack.h"','"orbit_measure.h"').replace('"tilt.h"','"orbit.h"')
def process(k):
 wide(k,'Orbit','orbit')
 path=R/'orbit'/k
 a=np.loadtxt(path/'costs.csv',delimiter=',',skiprows=1,usecols=0,dtype=int)
 assert a[0]==1 and max(np.diff(a))<=1
 sizes=np.bincount(a)[1:]
 assert all(sizes<=64) and all((sizes-1)%7==0)
 (path/'sizes').write_text(''.join(f'{n}\n' for n in sizes))
if __name__=='__main__':
 if 'build'in sys.argv:
    make_arc()
    relink(build,S,'Orbit','Decoder',[('DepQuant','Common'),('CABACReader','Decoder'),('DecCu','Decoder')],arc_patch)
 for k in keys:process(k)
