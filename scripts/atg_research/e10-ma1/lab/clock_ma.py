from alts import *
from front import src,cat
from prices import folder
import random
clockbase=root/'tests/time'
ref0=rows(s2/'tables/points.csv')
earlier=rows(s1/'tables/decoded.csv')
official={t['case']:t['recon']for t in earlier if t['method']=='Current'}
times={t['case']:float(t['cpu'])for t in earlier if t['method']=='Current'}
tasks=[(g,j) for g in indices for j in plan(g)]
major=[(g,x)for g in indices for x in range(8)]+[(2,x)for x in (55,56,57,58,70)]
rest=[z for z in tasks if z not in major]
programs={(g,x):program(g,x)for g,x in tasks}
programs[0,0]=program('Current');programs[-1,0]=program('off')
def basefile(g,x,k):return Path(cases[k]['file'])if g<=0 else folder(g,k)/(str(x)+'.bin')
def select(g,x):return label(g,x)if g>0 else'off'if g==-1 else'Current'
def organise():
 loads={i:0. for i in [2,4,6,8]};cores={};jobs={}
 for k in sorted(times,key=times.get,reverse=True):
  core=min(loads,key=loads.get);loads[core]+=times[k];cores[k]=core
 for ii,k in enumerate(cat):
  deck=random.Random(52010+ii);more=rest[:];deck.shuffle(more)
  order=[(0,0,'warm'),(2,0,'warm'),(-1,0,'off')]
  for rnd in range(4):
   pool=[(0,0)]+major
   i=(ii*7+11*(rnd//2))%len(pool)
   pool=pool[i:]+pool[:i]
   if rnd%2:pool=pool[::-1]
   order.extend((g,x,'R'+str(rnd+1))for g,x in pool)
   for block in range(4):
    idx=rnd*4+block
    a=more[idx*len(more)//16:(idx+1)*len(more)//16]+[(0,0)]
    deck.shuffle(a);order.extend((g,x,'Q'+str(idx))for g,x in a)
  order+=[(-1,0,'off')]
  assert len(order)==288 and set((g,x)for g,x,h in order if g>0)==set(tasks)
  jobs[k]=(cores[k],order)
 return jobs
def checks():
 global wanted,signatures
 points=[r for g in indices for stage in ('A','B')for r in src(g,stage)]
 wanted={(r['case'],int(r['group']),int(r['id'])):r['stream']for r in points}
 assert len(wanted)==16*177
 signatures={f:sha(f)for f in set(programs.values())}
 for k,c in cat.items():
  t=cases[k];assert sha(t['file'])==c['source']==t['sha256'] and c['log']==sha(t['log'])
  host=root/'builds/2/cfg'
  seq=host/'per-sequence'/(c['sequence']+'.cfg')
  cfg=host/('encoder_lowdelay_nx2High.cfg' if c['config']=='LB'else'encoder_randomaccess_nx2High.cfg')
  assert sha(cfg)==c['config_sha']and sha(seq)==c['seq_sha']
  vid=Path.home()/'videos'/('classC'if c['sequence']=='BQMall'else'classE')/re.search(r'^InputFile\s*:\s*(\S+)',seq.read_text(),re.M)[1]
  mul=int(c['h'])*int(c['w'])*3//2
  with vid.open('rb')as f:
   f.seek(mul*int(c['start']));assert hashlib.sha256(f.read(mul*int(c['frames']))).hexdigest()==c['raw']
  assert t['md5']==re.findall(r'\[MD5:([\w,]+)\]',Path(t['log']).read_text()),k
 log('identity OK',len(points),len(signatures))
def measure(k,g,x,index,group,cpu,rec=False):
 a=programs[g,x];stream=basefile(g,x,k);me=select(g,x);b=cat[k]
 sig=wanted[k,g,x]if g>0 else b['source']
 z=dict(case=k,cfg=b['config'],seq=b['sequence'],qp=b['qp'],group=g,id=x,method=me,round=group,order=index,core=cpu,binary=signatures[a],stream=sig)
 q=(root/'tests/check' if rec else clockbase)/k
 name=f'{index:03}_{me}';stamp=q/(name+'.ok')
 if stamp.is_file():
  stored=rd(stamp)
  assert all(stored[u]==t for u,t in z.items()) and stored['log']==sha(q/(name+'.log'))
  return stored
 assert sig==sha(stream)
 cmd=[a,'-b',stream,'--SEIDecodedPictureHash=1']
 if rec:cmd+=['--OutputBitDepth=10','-o',name+'.yuv']
 u=run(cmd,q,name,cpu)
 t=(q/(name+'.log')).read_text()
 if g>0:assert tag(g,x) in t,(g,x,k,t[:380])
 else:assert 'EXPERIMENT: MA1-r1' not in t
 md5=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',t)
 assert md5==cases[k]['md5'] and len(md5)==int(b['frames']),(k,g,x,len(md5))
 digest=''
 if rec:
  f=q/(name+'.yuv');digest=sha(f);assert digest==official[k];f.unlink()
 row=dict(**z,**u,verified=len(md5),log=sha(q/(name+'.log')),recon=digest)
 put(stamp,row);return row
def pilot():
 a=[]
 for k in ('LB_BQMall_s64_f32_q32','RA_Johnny_s64_n33_q32'):
  v=[(0,0),(-1,0)]+[(g,x)for g in indices for x in [0,1,4,7,10,43,51,fullmap[g]]]+[(2,57),(2,66),(2,68),(2,70)]
  for j,(g,x)in enumerate(v):
   t=measure(k,g,x,j,'check',10,True);a.append(t)
   log('SHA',k,g,x,t['verified'])
 write(tables/'reconstruction.csv',a)
 log('all pilot',len(a))
def timing():
 jobs=organise();log('timing',len(jobs),len(major),len(rest))
 def lane(cpu):
  result=[]
  for k,(core,order)in jobs.items():
   if core!=cpu:continue
   acc=[]
   for i,(g,x,r)in enumerate(order):
    a=measure(k,g,x,i,r,cpu);acc.append(a)
    if (i+1)%48==0:log('pass',k,cpu,i+1,a['kib'])
   write(clockbase/k/'all.csv',acc);result+=acc
  return result
 with cf.ThreadPoolExecutor(4)as pool:a=sum(pool.map(lane,[2,4,6,8]),[])
 assert len(a)==4608
 write(tables/'timing.csv',a)
 log('timing OK',len(a),sum(r['verified']for r in a),max(t['kib']for t in a))
def reject():
 resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 k='LB_BQMall_s64_f32_q37'
 out=[]
 for a,b in [((-1,0),(2,1)),((1,0),(3,0)),((2,0),(2,57)),((2,55),(2,57)),((3,52),(3,0))]:
  z=subprocess.run([programs[a],'-b',basefile(*b,k)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
  t=z.stdout.decode(errors='replace')
  assert z.returncode!=0 and ('mismatch'in t or 'requires E10 support'in t),t[-315:]
  out.append(dict(reader=select(*a),stream=select(*b),status=z.returncode))
 write(tables/'rejected.csv',out)
if __name__=='__main__':
 checks();reject();pilot();timing()
