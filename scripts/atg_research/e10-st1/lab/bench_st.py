from decode import *
def collect():
 all=testrows()
 def lane(seq,core):
  entries=[];ncase=0
  for k,gr in all.items():
   if gr[0]['seq']!=seq:continue
   gr=gr+[dict(gr[0],method='off')]
   apps={r['method']:root/'bin'/r['method']/'DecoderApp' for r in gr}
   files={me:getfile(k,me if me!='off' else 'Current')for me in apps}
   assert alltrue([sha(files[r['method']])==r['stream']for r in gr])
   sig={me:sha(apps[me]) for me in apps}
   for cycle in range(5):
    off=(ncase*7+(cycle-1)//2*9)%len(gr)
    order=gr[off:]+gr[:off]
    if cycle and not cycle%2:order=order[::-1]
    for pos,r in enumerate(order):
     me=r['method']
     work=root/'tests/clock'/k/me;step='r'+str(cycle)
     src=files[me]
     token=dict(case=k,config=r['cfg'],seq=seq,QP=r['qp'],method=me,round=cycle,rank=pos+1,core=core,stream=r['stream'],decoder=sig[me])
     saved=work/(step+'.ok')
     if saved.is_file():
      res=rd(saved);assert res['id']==token;u=res['usage']
      assert sha(work/(step+'.log'))==res['log']
     else:u=run([apps[me],'-b',src,'--SEIDecodedPictureHash=1'],work,step,core)
     txt=(work/(step+'.log')).read_text()
     chk=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',txt)
     assert chk==cases[k]['md5']and u['status']==0 and u['cpu']>0,(k,me,cycle)
     if me not in ('off','Current'):assert 'run='+me+' ' in txt
     if not saved.is_file():put(saved,dict(id=token,usage=u,log=sha(work/(step+'.log'))))
     entries.append({**token,**u,'md5':len(chk)})
    log('clock',k,cycle,'lane',seq,len(entries))
   ncase+=1
  assert len(entries)==800
  return entries
 alltrue=__builtins__['all']if isinstance(__builtins__,dict)else __builtins__.all
 with cf.ThreadPoolExecutor(2)as pool:rr=sum([f.result()for f in [pool.submit(lane,'BQMall',2),pool.submit(lane,'Johnny',8)]],[])
 write(tables/'clock_rounds.csv',rr)
def summarize():
 rr=rows(tables/'clock_rounds.csv')
 assert len(rr)==1600
 groups=cc.defaultdict(list)
 for r in rr:
  if int(r['round'])>0:groups[(r['case'],r['method'])].append(r)
 pt=[]
 for (k,me),gr in groups.items():
  ref=groups[k,'Current']
  def vals(a):return [float(r['cpu']) for r in a]
  def med(a):return stats.median(vals(a))
  t=med(gr);b=med(ref)
  assert [int(r['round'])for r in gr]==[1,2,3,4]
  pt.append(dict(case=k,config=gr[0]['config'],seq=gr[0]['seq'],qp=gr[0]['QP'],method=me,core=gr[0]['core'],cpu=t,cur_cpu=b,ratio_pct=100*t/b,lo=min(vals(gr)),hi=max(vals(gr)),mad_pct=100*stats.median(abs(w-t)for w in vals(gr))/t,peak_kib=max(int(z['kib'])for z in gr)))
 write(tables/'clock_point.csv',pt)
 out=[]
 for cfg in ('LB','RA'):
  for me in dict.fromkeys(r['method']for r in pt if r['config']==cfg):
   a=[q for q in pt if q['config']==cfg and q['method']==me]
   assert len(a)==8
   def tt(f,s=''):return sum(q[f]for q in a if not s or q['seq']==s)
   def rate(s):return 100*tt('cpu',s)/tt('cur_cpu',s)
   w=max(a,key=lambda r:r['ratio_pct'])
   dr=[100*sum(vals(groups[q['case'],me])[i] for q in a)/sum(vals(groups[q['case'],'Current'])[i]for q in a)for i in range(4)]
   out.append(dict(cfg=cfg,method=me,ratio_pct=rate(''),C_pct=rate('BQMall'),E_pct=rate('Johnny'),worst=w['case'],worst_pct=w['ratio_pct'],lo_round_pct=min(dr),hi_round_pct=max(dr),median_mad_pct=stats.median(q['mad_pct']for q in a),cpu=tt('cpu'),ref_cpu=tt('cur_cpu'),peak_kib=max(q['peak_kib']for q in a)))
 write(tables/'clock_summary.csv',out);log('summary',len(out),'peak_kib',max(z['peak_kib']for z in out))
if __name__=='__main__':
 if len(sys.argv)==1:collect()
 summarize()
