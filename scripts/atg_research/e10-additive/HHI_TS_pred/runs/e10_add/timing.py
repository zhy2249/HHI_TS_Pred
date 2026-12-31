from check import *
def timed(m,k,cycle,slot,core):
 src='cur' if m=='g0' else m
 f=stream(src,k);program=app(m)
 assert ind[src][k]['sha256']==hub.sha(f)
 os.sched_setaffinity(0,{core});assert os.sched_getaffinity(0)=={core}
 before=resource.getrusage(resource.RUSAGE_CHILDREN)
 proc=subprocess.run([program,'-b',f,'--SEIDecodedPictureHash=1'],capture_output=True,env=hub.clean())
 after=resource.getrusage(resource.RUSAGE_CHILDREN)
 txt=proc.stdout.decode(errors='replace');log=out/'bench'/str(cycle)/m
 log.mkdir(exist_ok=True,parents=True)
 (log/f'{k}.txt').write_bytes(proc.stdout+proc.stderr)
 assert proc.returncode==0 and txt.count('(OK)')==32,(m,k,proc.stderr.decode()[-190:],txt[-146:])
 if m in ids:assert 'identity=0x'+ids[m] in txt
 if m=='old3':assert 'U3p-deep' in txt
 md=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',txt);assert md==json.loads((sources[k][2]/'ready.json').read_text())['md5']
 cpu=(after.ru_utime-before.ru_utime)+(after.ru_stime-before.ru_stime)
 return dict(method=m,case=k,round=cycle,slot=slot,core=core,frames=32,md5=len(md),cpu=round(cpu,6),decoder=apps[m],stream=ind[src][k]['sha256'])
def summarize(rec):
 result=[];pairs=[]
 for group,keys in [('all',testcases),('pressure',stress)]:
  cand=['cur','old3','g3'] + (['g0'] if group=='pressure'else [])
  for m in cand:
   t=lambda n,k,i:float(next(x['cpu']for x in rec if x['case']==k and x['method']==n and int(x['round'])==i))
   avail=[k for k in keys if len([z for z in rec if z['case']==k and z['method'] in {m,'cur'}])==2*len({m,'cur'})]
   if not avail:continue
   tt=[[t(m,k,i)for i in (0,1)]for k in avail];cc=[[t('cur',k,i)for i in (0,1)]for k in avail]
   rr=[sum(a)*100/sum(b)for a,b in zip(tt,cc)]
   for k,row,base,q in zip(avail,tt,cc,rr):pairs.append(dict(group=group,case=k,method=m,cpu0=row[0],cpu1=row[1],cur0=base[0],cur1=base[1],ratio=q))
   t0,t1=map(sum,zip(*tt));c0,c1=map(sum,zip(*cc))
   result.append(dict(group=group,method=m,points=len(avail),seconds=t0+t1,reference=c0+c1,percent=100*(t0+t1)/(c0+c1),round0=100*t0/c0,round1=100*t1/c1,worst=max(rr),worst_point=avail[rr.index(max(rr))]))
 if result:
  hub.dump(out/'time.csv',result);hub.dump(out/'perpoint.csv',pairs)
stress=[k for k in testcases if ('RaceHorsesC' in k or 'FourPeople' in k) and k.endswith(('q22','q37'))]
if __name__=='__main__':
 assert len(stress)==4
 core=4
 apps={m:hub.sha(app(m))for m in ['cur','g0','old3','g3']}
 assert apps['cur']=='181aee413cb11bca5a8d504186ae207b000bf9c129b670fb97cdd67adb109603'
 print('clock start',time.asctime(),flush=True)
 records=[];f=out/'clock.csv'
 if f.exists():
  records=list(hub.rows(f))
  assert all(rec['decoder']==apps[rec['method']] for rec in records)
 for ks in [stress,[k for k in testcases if k not in stress]]:
  items=['cur','old3','g3']+(['g0']if ks==stress else [])
  for q in range(2):
   for k in (ks if q==0 else ks[::-1]):
    pos=(sum(k.encode())+testcases.index(k))%len(items)
    seq=items[pos:]+items[:pos]
    if q:seq.reverse()
    for j,m in enumerate(seq):
     if any(x['case']==k and x['method']==m and int(x['round'])==q for x in records):continue
     records.append(timed(m,k,q,j,core));hub.dump(f,records)
    print(time.asctime(),k,q,len(records),flush=True)
    if q:summarize(records)
    with f.open('r')as cp:os.fsync(cp.fileno())
 assert len(records)==176
 summarize(records)
