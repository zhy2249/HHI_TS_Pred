from twentyfour import *
import inspect
import make24
def gen():
 lag=(lab12/'lag12.hpp').read_text()
 impl=lag[lag.index(' inline int predict('):lag.index(' inline void commit(')]
 assert impl.count('code3(512,')==1
 impl=impl.replace('code3(512,','unit24::interval(512,')
 old=(lab24/'link24.hpp').read_text()
 a=old.replace('namespace link24{','''namespace common24{
using namespace lagpulse;
struct Sign24:lagpulse::Model12<6,9>{
 static constexpr int D=6;
'''+impl+'''};
}
namespace joined24{''')
 a=a.replace('lagpulse::Model12<6,9> signedKernel;', 'common24::Sign24 signedKernel;')
 put(lab24/'joined24.hpp',a)
 b=(lab24/'readout24.cpp').read_text().replace('link24.hpp','joined24.hpp').replace('link24::','joined24::')
 put(lab24/'joined24.cpp',b)
def build(host,name):
 source=inspect.getsource(make24.build).replace("out=work24/name;out.mkdir(exist_ok=True)","out=work24/'ready'/name;out.mkdir(parents=True,exist_ok=True)").replace("lab24/'readout24.cpp'","lab24/'joined24.cpp'").replace("put(out/'Stage24VLC.cpp',src)","put(out/'Stage24VLC.cpp',src.replace('D6-24-R1','D6-24-R2'))")
 ctx=vars(make24).copy();exec(source,ctx);ctx['build'](host,name)
def inspectrom():
 rows=[]
 for v in tab24('cards'):
  for ver,q in [('R1',work24/v['name']),('R2',work24/'ready'/v['name'])]:
   data=subprocess.check_output(['nm','-CS',q/'compute.o'],text=True)
   size=lambda key:sum(int(u.split()[1],16)for u in data.splitlines()if u.endswith(key))
   a,b=size('mapped24::odds'),size('::oddsRatio')
   assert a==196 and b==(388 if ver=='R1'else 0),(ver,v['name'],a,b)
   f=q/('Read'+v['name']);assert ('SIR-D6-24-'+ver+' mode=').encode()in f.read_bytes()
   rows.append(dict(label=v['name'],edition=ver,main=a,legacy=b,fixed=int(v['fixed'])+b,app=sha(f)))
 save24('rom',rows)
if __name__=='__main__':
 gen()
 for k in tab24('cards'):build(sys.argv[1],k['name'])
 inspectrom()
