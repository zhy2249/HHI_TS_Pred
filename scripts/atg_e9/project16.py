"""Project eight causal innovations into integer odds actions, then re-encode the complete regular and bypass trace."""
from smooth16 import *
from common_report import write
target16=r/'forecast16'
axes={'family':[0,1,2],'global':[3,4,5],'two':[1,2],'shared':[0,1,2,3,4,5],'oriented':[0,1,2,12,13,14],
      'split':[0,1,2,6,7,8,9,10,11],'middle':[1,2,5,7,8],'regional':[0,1,2,21,22,23],
      'all':list(range(24)),'small':[1,2,5],'clock':[1,2,3,5,7,8,14]}
def produce():
    s=(t/'smooth16.cpp').read_text()
    s=s.replace('#include "innovation16.hpp"','#include "innovation16.hpp"\n#include "bank16.hpp"')
    s=s.replace('using namespace Inno16;', '''using namespace Score16;
constexpr int features=D,partitions=40;
struct Data {
   double h[D][D]{},g[D]{},n=0;
   void add(const vec&v,double e,double w){
     double a[D];
     for(int i=0;i<D;i++)a[i]=double(v[i])/double(1024<<(3+3*(i%3)));
     for(int i=0;i<D;i++){
       double u=w*a[i];g[i]+=e*a[i];
       for(int j=0;j<=i;j++)h[i][j]+=u*a[j];
     }
     ++n;
   }
};
struct Fit{Data row[40];};
using Inno16::pRow;''').replace('smooth16data','forecast16')
    s=s.replace('vector<double>models;','vector<int16_t>models;').replace('models=take<double>','models=take<int16_t>').replace('.f64','.i16')
    s=s.replace('    Fit out{};','''    Fit out{};
    struct Term {int j,w;};
    vector<Term> sparse[20][40];
    if(!fit)for(int k=0;k<M;k++)for(int h=0;h<40;h++)for(int j=0;j<D;j++){
       int w=models[(k*40+h)*D+j];if(w)sparse[k][h].push_back({j,w});
    }''')
    s=s.replace('      Device device{};','''      Model device{};
      string paths[20]; Out stream[20],base;
      if(!fit)for(int k=0;k<M;k++){
         paths[k]=target+"/p"+to_string(parent)+"v"+to_string(k)+"/"+v.key+"/";
         if(i==0)fs::create_directories(paths[k]);
      }''')
    s=s.replace('        if(x.ctx>=65534)continue;','''        if(x.ctx>=65534){
           if(!fit){base.bypass(x.truth);for(int k=0;k<M;k++)stream[k].bypass(x.truth);}
           continue;
        }''')
    s=s.replace('Vector u;\n        device.expose(x,g,r,q,u);','vec u;\n        device.vector(u,g,x.ctx,r,q);')
    i=s.index('           prior[g]+=');j=s.index('      if(!fit)for(int g=0;',i)
    s=s[:i]+'''           double before=base.regular(y,q,nullptr);prior[g]+=before;
           n[g]++;
           for(int k=0;k<M;k++){
              int64_t total=0;
              for(auto &coef:sparse[k][h])total+=int64_t(u[coef.j])*coef.w;
              int d=displacement(total);
              gain[g][k]+=before-stream[k].regular(y,d?row(q,d):q,nullptr);
           }
        }
        device.update(g,x.ctx,r,q,y);
      }
      if(!fit){
         string ctrl=parent==28?"s14_plain":parent==26?"s14_merge":"s14_peak";
         base.finish();
         verify(base.buf==take<uint8_t>(root+"/"+ctrl+"/"+v.key+"/"+to_string(i)+".rbsp"),"parent mismatch "+v.key);
         for(int k=0;k<M;k++){
            stream[k].finish();
            store(paths[k]+to_string(i)+".rbsp",stream[k].buf);
         }
      }
''' +s[j:]
    (t/'project16.cpp').write_text(s)
    compile_it('project16')
def fit16(p):
    target16.mkdir(exist_ok=True)
    subprocess.run([r/'project16',r,','.join(train16),str(p),'learn'],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    files=[target16/f'{k}-{p}.mom'for tag,k,n,d in inventory()if tag in train16]
    x=sum(np.fromfile(f,'f8').reshape(40,-1)for f in files)
    assert len(files)==21 and x.shape==(40,601)
    coeff=np.zeros((len(axes),40,24),np.int16)
    for h,y in enumerate(x):
        H=y[:576].reshape(24,24)
        H=H+np.tril(H,-1).T;grad=y[576:-1]
        for j,(method,pick)in enumerate(axes.items()):
            mat=H[np.ix_(pick,pick)]
            penalty=1+.065*np.diag(mat)
            weights=np.linalg.solve(mat+np.diag(penalty),grad[pick])
            scales=np.asarray([.5**(3+3*(i%3))for i in pick])
            val=np.rint(weights*scales*(16./np.log(2.))*512)
            assert np.abs(val).max()<32768
            coeff[j,h,pick]=val
    file=target16/f'lin{p}.i16'
    coeff.tofile(file)
    print('projected',p,sha(file),int(x[:,-1].sum()),np.abs(coeff).max(),flush=True)
def price16(p,tags):
    load()
    subprocess.run([r/'project16',r,','.join(tags),str(p),'cost'],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    key={28:'s14_plain',26:'s14_merge',30:'s14_peak'}[p]
    plans=[(key,key,0xe910+p)]+[('bank_'+m,'forecast16/p'+str(p)+'v'+str(i),0xeb00+int(i))for i,m in enumerate(axes)]
    price9.rates9(plans,target16/f'group_{tags[0]}_{p}',tags,False,key)
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':
    p=int(sys.argv[1]);produce();fit16(p);price16(p,screen)
