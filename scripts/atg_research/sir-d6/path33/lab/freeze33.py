from proof33 import arrange,source,test
from pilot33 import measure,report33,app,cases
from thirtythree import *
names=['Slim30','Byte30','Open30']
parents=['Current','567']+names
phases=['Current','567']+sum([[k,'Small'+k] for k in names],[])
def base33(label):return label.removeprefix('Small')
def lock33(only=False):
 parent=sha(pub30/'frozen.json')
 assert parent=='01bbdd9b064f7839153efb46dc6fb2c9044677699f004548158db09477a61e44'
 data=arrange(False);source(False);test(False)
 assert (r33/'logs/proof').read_text().strip()=='89260032 11378402631558659600'
 assert [d['label']for d in data]==names
 files={}
 def hold(p):files[str(p.relative_to(root))]=sha(p)
 for f in ['build33.py','node33.py','compact33.py','route33.hpp','compact33.hpp','packednode33.hpp','fold33.hpp','packedfold33.hpp','node33.hpp','route_test33.cpp','proof33.cpp','proof33.py','freeze33.py','pilot33.py']:hold(lab33/f)
 for f in ['address','compression','proof_check','proof_select']:hold(tb33/(f+'.csv'))
 plans=[('pass1',names[0],['original',*cases])]
 for n in names:
  for suffix in ['.bin']:
   hold(work30/(n+suffix));hold(work33/(n+suffix))
  for f in ['Ratio28.h','RouteBin.cpp','Syntax.cpp']:hold(app(n,'Small').parent/f)
  hold(app(n,'Small'));hold(work30/n/('Read'+n))
  plans.extend([('node'+n,n,['original','Pair','Node']),('tight'+n,n,['original','Small','Direct'])])
 for tag,n,settings in plans:
  if not only:measure(tag,n,settings,True)
  result=report33(tag,False)
  if tag.startswith('tight'):
   assert min((z['time'],z['mode'])for z in result if z['cfg']=='all')[1]=='Small'
  for k in ['_time','_points','_roll']:hold(tb33/(tag+k+'.csv'))
 rec=dict(study='D6-33',parent=parent,programs=phases,source='BVI-DVC development 30/62/35/66. No weight edits or stream format changes.',decision='Small all, prior 6 timing points, 8 position-balanced repetitions after warmup',files=files)
 f=pub33/'frozen.json'
 if not f.exists():
  assert not only;put(f,json.dumps(rec,ensure_ascii=False,indent=2)+'\n')
 assert json.loads(f.read_text())==rec
 return sha(f)
if __name__=='__main__':print(lock33())
