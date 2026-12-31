from bank import *
from pack import count,signal,payload
from streams import prefix,nal,typ
modes=get('modes');tab=idx(modes,'name');aliases={q['alias']:q['name']for q in get('aliases')}
cat=idx(get('capture'),'case')
previous=idx(fd('points')+fd('hold_detail'),'case','id');sf=idx(oldtab('rd'),'case','short')
pilots=['LB_BQMall_s64_f32_q27','RA_Johnny_s64_n33_q27']
def usecases(k):
 if tests[k]['window']=='extra':return [q for q in modes if q['role']in ('joint','merge','single')or q['family']in ('R','H','B','L','H56','B56','L28','L27','L40')]
 return modes
def bit(k,u):return sourcepaths(k)[0] if u=='Current'else root/'streams'/k/(u+'.bin')
def keep(q,k):
 return k in pilots or q['role']in ('joint','single','merge')
def play(k,cpu):
 u=tests[k];src,md,ev=sourcepaths(k);f=path(k);tmp=f/'replay';tmp.mkdir(exist_ok=True)
 arm=usecases(k);plan=tmp/'ids';prog=root/'bin/replay'
 put(plan,'65535 0 0 4 8 12\n'+''.join(f"{q['id']} {q['scope']} {q['units']}\n"for q in arm))
 dest=tmp/'packed.dat';done=tmp/'done.json'
 check=dict(prog=sha(prog),codes=sha(meta/'full.list'),profiles=sha(plan),n1=sha(f/'n1.dat'),banks=sha(banks(k)),trace=sha(ev),src=sha(src))
 assert check['src']==u['source']and check['trace']==u['trace']and check['banks']==u['banks']and check['n1']==cat[k,]['data']
 if done.exists():
  receipt=rd(done);assert all(receipt[h]==v for h,v in check.items())and receipt['output']==sha(tmp/'points.csv')
  return rows(tmp/'points.csv')
 raw=src.read_bytes();c0=count(raw);assert c0==int(u['ref_bits']);n=len(md)
 status=run([prog,ev,banks(k),f/'n1.dat',meta/'full.list',plan,dest,tmp/'usage.csv'],tmp,'run',cpu)
 assert (tmp/'run.log').read_text().split()==[str(n),str(len(arm)+1)]
 logs=idx(rows(tmp/'usage.csv'),'id');out=[];sel={int(q['id']):q for q in arm}
 for j,pay in payload(raw,dest,[65535]+list(sel),n):
  if j==65535:assert pay==raw;continue
  q=sel[j];y=signal(pay,int(q['sps'],16));bits=count(y);header=bits-count(pay)
  digest=hashlib.sha256(y).hexdigest()
  assert header in (24,48)
  prev=q['parent']
  ref0=previous.get((k,prev)) or sf.get((k,prev))
  if ref0:assert digest==ref0['digest']and int(ref0['bits'])==bits,(k,prev,j,bits,ref0['bits'])
  if keep(q,k):
   file=bit(k,q['name']);file.parent.mkdir(parents=True,exist_ok=True);file.write_bytes(y)
  a=logs[q['id'],];r=dict(case=k,window=u['window'],cfg=u['cfg'],seq=u['seq'],start=u['start'],frames=n,qp=u['qp'],fps=u['fps'],name=q['name'],id=j,bits=bits,ref_bits=c0,rate=bits*int(u['fps'])/n/1000,ref_rate=u['ref_rate'],y=u['y'],u=u['u'],v=u['v'],header=header,source=u['source'],digest=digest,matched=prev if ref0 else'',**{h:a[h] for h in ('s','q','h','b','peak','changed_C','changed_raw')})
  out.append(r)
 assert len(out)==len(arm)
 write(tmp/'points.csv',out);put(done,dict(case=k,window=u['window'],n=len(arm),matches=sum(bool(q['matched'])for q in out),kib=status['kib'],frames=n,output=sha(tmp/'points.csv'),**check));dest.unlink();log(k,len(out),status['kib']);cold(f/'n1.dat');return out
if __name__=='__main__':
 ks=sorted(tests,key=lambda k:(tests[k]['window']!='main',tests[k]['window']=='extra',-int(tests[k]['ref_bits'])))
 def lane(i):return sum((play(k,i*2)for k in ks[i::3]),[])
 with cf.ThreadPoolExecutor(3) as th:ps=sum(th.map(lane,range(3)),[])
 write(tables/'points.csv',ps)
 write(tables/'replay.csv',[rd(path(k)/'replay/done.json')for k in tests])
 print('points',len(ps))
