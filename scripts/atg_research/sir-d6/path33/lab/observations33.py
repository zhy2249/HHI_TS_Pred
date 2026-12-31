from native33 import *
from build33 import opts,link
from pilot33 import ids
from charge21 import source as bvi
from make13 import stamp
namespace=r'''
#include "wire30.hpp"
#include <cstdio>
namespace paired33{
 static united30::Reader<BANKS,WIDTHX,FREEX> control;
 static decltype(control)::Model direct;
 static decltype(direct)::Temporary temp;
 static unsigned long long groups=0,coeffs=0,rest=0,hits=0,empty=0,once=0,prev=0,starts=0;
 inline void retire(){ if(!groups)return; empty+=prev==0; once+=prev==1; }
 inline void refresh(){retire();++groups;prev=0;}
 struct End{
  ~End(){
   retire();
   std::fprintf(stderr,"\nSIR33OBS %llu %llu %llu %llu %llu %llu %llu\n",starts,groups,coeffs,rest,hits,empty,once);
  }
 };static End finalStats;
}
'''
before=r'''
  {
   using namespace paired33;
   if(united30::coeff(role))++coeffs;
   else{++rest;hits+=prev>0;++prev;}
   const int quality=32*std::min(1,int(path.a.inter))+std::clamp((int(path.a.qp)-64)/2,0,31);
   auto key=united30::source<BANKS>(path,role,raw,quality);
   auto old=control.book.read<0>(key),now=stage2::state.observe(path,stage2::model,role,raw);
   if(std::memcmp(&old,&now,16))std::abort();
   const unsigned predicted=direct.predict<0>(paired33::temp,role,control,ctxId,key,raw,left,int(value>>16)-32768,quality,path.a.lw,path.a.lh,path.a.depth);
   if(predicted!=row)std::abort();
  }
'''
after=r'''
  {
   using namespace paired33;
   direct.commit(paired33::temp,role,control.fixed.get(ctxId),bin,left);
   if(std::memcmp(&direct.h,&stage2::state.h,16)||std::memcmp(&direct.live[role],&stage2::state.live[role],16))std::abort();
  }
'''
def make33(host,label):
 ref=next(r for r in tab30('cards')if r['name']==label)
 base=bins['Small'+label].parent
 full=work33/('audit'+label);full.mkdir(exist_ok=True)
 text=(base/'RouteBin.cpp').read_text()
 text=text.replace('namespace stage2{',namespace+'\nnamespace stage2{')
 text=text.replace('state.enter(s,model);','paired33::refresh();state.enter(s,model);')
 text=text.replace('  current=code;',f'  if(!current)paired33::control.load("path30/work/{label}.bin",{stamp(work30/ref["file"])});\n  current=code;')
 text=text.replace('stage2::state.reset();','stage2::state.reset();paired33::direct.reset();++paired33::starts;')
 text=text.replace('  uint32_t lpsRange=path.mode ?',before+'  uint32_t lpsRange=path.mode ?')
 text=text.replace('  stage2::state.commit(temp,role,response,bin,left);','  stage2::state.commit(temp,role,response,bin,left);'+after)
 for k,a in [('BANKS','banks'),('WIDTHX','bits'),('FREEX','slot')]:text=text.replace(k,str(ref[a]))
 assert text.count('predicted!=row')==1 and text.count('paired33::temp,role,control')==2
 put(full/'Pair.cpp',text);obj=full/'Pair.o'
 subprocess.run(opts(host,'DecoderLib')+['-I'+str(base),'-c',full/'Pair.cpp','-o',obj],check=True)
 app=full/'Audit';link(host,[work21/'Split21/Ctx.o',work30/label/'RouteVLC.o',obj,base/'Syntax.o'],app)
 return app
def trace33(label,reader,only):
 expected={v['i']:v for v in tab30('pre')if v['label']==label}
 out=[];card=next(a for a in tab33('compression')if a['label']==label)
 for i in ids:
  a=co[i];r=expected[i];f=work30/'dev'/i.zfill(3)/(label+'.bin')
  assert sha(f)==r['stream']and a['part']=='select'
  md=bvi[a['source']]['md5'];lg=reader.parent/(i+'.log');marker=lg.with_suffix('.json')
  meta=dict(label=label,i=i,cfg=a['cfg'],seq=a['seq'],qp=a['qp'],frames=a['frames'],app=sha(reader),stream=r['stream'])
  if not marker.exists():
   assert not only
   run_log(['taskset','-c','2',reader,'-b',f,'--SEIDecodedPictureHash=1'],root,lg)
  digest=verifylog(lg,md,label)
  matched,=re.findall(r'SIR33OBS ((?:\d+ ){6}\d+)',lg.read_text(errors='replace'))
  starts,g,c,z,h,e,o=map(int,matched.split())
  assert c+z==int(a['regular']) and g==z-h+e and 0<=o<=g-e
  width=int(card['width']);n=int(card['banks']);b=int(n==8)
  old=(c+z)*n*width;new=(4*width+1+b*8)*g+4*width*c+b*8*(c+z)
  data=dict(**meta,log=digest['log'],starts=starts,refresh=g,coeff=c,nonCoeff=z,hits=h,empty=e,once=o,oldBytes=old,newBytes=new,saving=100*(1-new/old),reuse=100*h/z)
  if not marker.exists():put(marker,json.dumps(data))
  assert json.loads(marker.read_text())==data
  out.append(data)
 return out
def audit(host,only=False):
 table=[]
 for k in names:
  reader=work33/('audit'+k)/'Audit'
  if not only:reader=make33(host,k)
  table+=trace33(k,reader,only)
 for i in ids:
  assert len(set(tuple(x[k]for k in ('starts','refresh','coeff','nonCoeff','hits','empty','once'))for x in table if x['i']==i))==1
 for q in table:print(q['label'],q['i'],q['refresh'],round(q['reuse'],4),round(q['saving'],4),flush=True)
 if not only:save33('audit',table)
 assert tab33('audit')==[{a:str(b)for a,b in z.items()}for z in table]
if __name__=='__main__':audit(sys.argv[1],'verify'in sys.argv)
