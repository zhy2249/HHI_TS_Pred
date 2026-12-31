from ledger import *
import random
cfgs=rows(meta/'catalog.csv')
apps={n:root/'bin'/n/'DecoderApp'for n in ['Current','universal','off']}
def acc():
 seal()
 assert len(rows(tables/'test_bits.csv'))==5056 and len(cfgs)==16
 for q in cfgs:
  k=q['case'];t=cases[k]
  assert t['sha256']==q['source']==sha(t['file']) and sha(t['log'])==q['log']
  seq=proj/'cfg/per-sequence'/(q['sequence']+'.cfg');cfg=proj/'cfg'/('encoder_lowdelay_nx2High.cfg' if t['config']=='LB'else 'encoder_randomaccess_nx2High.cfg')
  assert sha(seq)==q['seq_sha']and sha(cfg)==q['config_sha']
  vid=Path.home()/'videos'/('classC'if q['sequence']=='BQMall'else'classE')/re.search(r'^InputFile\s*:\s*(\S+)',seq.read_text(),re.M)[1]
  mul=int(q['h'])*int(q['w'])*3//2
  with vid.open('rb')as f:
   f.seek(mul*int(q['start']));assert hashlib.sha256(f.read(mul*int(q['frames']))).hexdigest()==q['raw']
  assert t['md5']==re.findall(r'\[MD5:([a-z0-9,]+)\]',Path(t['log']).read_text()),k
 log('anchors OK',len(cfgs))
def mark(m,g):
 return f'EXPERIMENT: E10-ST2-r1 mask={m} scope={g} identity=0x{0xE800+pid(m,g):04X}'
def probe(k,arm,g,cpu,uid,kind,rec=False):
 b=keyed[k,max(arm,0),g];t=cases[k]
 app='off'if arm<0 else'Current'if arm==0 else'universal'
 exe=apps[app];src=srcfile(k,max(arm,0),g)
 me='off'if arm<0 else label(arm,g)
 dest=root/'tests'/('reconstruction' if rec else'clock')/k
 step='%03d_'%uid+me
 flag=dest/(step+'.ok')
 info=dict(case=k,cfg=t['config'],seq=t['seq'],qp=t['qp'],arm=arm,model='off'if arm<0 else codes[arm],scope=g,method=me,core=cpu,position=uid,kind=kind,decoder=signatures[app],stream=b['stream'])
 cmd=[exe,'-b',src,'--SEIDecodedPictureHash=1']
 if rec:cmd+=['-o',step+'.yuv','--OutputBitDepth=10']
 if flag.is_file():
  a=rd(flag);assert all(a[h]==v for h,v in info.items()) and sha(dest/(step+'.log'))==a['log']
  return a
 assert b['stream']==sha(src),(k,arm,g)
 res=run(cmd,dest,step,cpu)
 p=dest/(step+'.log');s=p.read_text(errors='replace')
 md=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',s)
 assert md==t['md5'] and len(md)==int(t['frames']),(k,arm,g,len(md))
 if arm>0:assert mark(arm,g)in s,(mark(arm,g),s[:410])
 else:assert 'E10-ST2-r1'not in s
 recsha=''
 if rec:
  f=dest/(step+'.yuv');recsha=sha(f)
  assert recsha==ref_sha[k],(recsha,ref_sha[k])
  f.unlink()
 out=dict(**info,**res,md5=len(md),recon=recsha,log=sha(p))
 put(flag,out)
 return out
def make_plan():
 # Balance physical cores with historical Current CPU duration, never with ST2 performance.
 loads={i:0. for i in (2,4,6,8)}
 assigned={}
 for k in sorted(times,key=times.get,reverse=True):
  a=min(loads,key=loads.get);assigned[k]=a;loads[a]+=times[k]
 jobs=[]
 for idx,q in enumerate(cfgs):
  k=q['case'];groups=[i for i in range(20)]
  pr=random.Random(37114+idx);pr.shuffle(groups)
  order=[(0,-1,'warm'),(15,-1,'warm'),(-1,-1,'off')]
  for rnd in range(4):
   pool=prim+[0]
   base=(idx+3*(rnd//2))%len(pool)
   pool=pool[base:]+pool[:base]
   if rnd%2:pool=pool[::-1]
   order.extend((j,-1,'full'+str(rnd+1))for j in pool)
   for g in groups[rnd*5:rnd*5+5]:
    arms=list(prim)+[0]
    pr.shuffle(arms)
    order.extend((m0,g if m0 else -1,'family'+str(g))for m0 in arms)
  order.extend([(n,-1,'supplement')for n in range(1,16)if n not in prim])
  order.append((-1,-1,'off'))
  assert len(order)==250
  jobs.append((k,assigned[k],order))
 return jobs
def main():
 acc()
 jobs=make_plan()
 log('PLAN',[(k,a,len(p))for k,a,p in jobs],sum(map(lambda t:len(t[2]),jobs)))
 def lane(cpu):
  accs=[]
  for k,core,order in jobs:
   if cpu!=core:continue
   out=[]
   for idx,(m0,g,kind)in enumerate(order):
    r=probe(k,m0,g,cpu,idx,kind)
    out.append(r)
    if (idx+1)%50==0:log('measured',k,cpu,idx+1,r['kib'])
   write(root/'tests/clock'/k/'all.csv',out);accs.extend(out)
  return accs
 with cf.ThreadPoolExecutor(4)as pool:result=sum(pool.map(lane,[2,4,6,8]),[])
 assert len(result)==4000
 write(tables/'clock.csv',result)
 log('finished',len(result),sum(x['md5']for x in result),max(x['kib']for x in result))
def pilot():
 assert len(keyed)==5056
 all0=[]
 # Also validate all four classes of feature transforms, all triples and the joint model.
 for k in ('LB_BQMall_s64_f32_q32','RA_Johnny_s64_n33_q32'):
  for j,(m0,g)in enumerate([(0,-1)]+[(a,-1)for a in prim]+[(1,12),(2,0),(4,2),(8,10),(15,12)]):
   res=probe(k,m0,g,10,j,'reconstruction',True)
   all0.append(res)
   log('pilot',k,m0,g,res['md5'])
 write(tables/'pilot.csv',all0)
if __name__=='__main__':
 keyed={(a['case'],int(a['mask']),int(a['scope'])):a for a in rows(tables/'test_bits.csv')}
 earlier=rows(root.parent/'e10-st1/tables/decoded.csv')
 ref_sha={r['case']:r['recon']for r in earlier if r['method']=='Current'}
 times={r['case']:float(r['cpu'])for r in earlier if r['method']=='Current'}
 signatures={a:sha(p)for a,p in apps.items() if p.is_file()}
 if 'pilot'in sys.argv:pilot()
 elif 'check'in sys.argv:acc()
 else:main()
