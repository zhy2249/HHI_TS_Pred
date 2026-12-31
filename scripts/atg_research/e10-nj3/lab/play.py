from freeze import *
from pack import payload,signal,count
from streams import prefix,nal,typ
plan=get('modes');tab=idx(plan,'name');links={q['alias']:q['actual']for q in get('links')}
def real(s):return links.get(s,s)
pilots=['LB_BQMall_s64_f32_q27','RA_Johnny_s64_n33_q27']
def active(k):
 if allcases[k]['window'] in ('main','hold'):return plan
 return [m for m in plan if m['role']!='subset' or m['variant'] in ('R','S','P','K','Wide','M')]
def storebit(u,k):return root/'streams'/k/(real(u)+'.bin')if u!='Current'else origin0(k)[0]
def keep(t,k):return k in pilots or t['role']=='aggregate' or t['role']=='single'and(allcases[k]['window']=='main'or t['variant']in ('R','S','K','P','M'))or allcases[k]['window']=='main' and t['role']=='subset'and t['variant']in ('R','S','K','P','M')
@lru_cache(None)
def references():
 a={(x['case'],x['id']):x for x in fd('points')+fd('hold_detail')}
 for q in rows(G/'tables/points.csv')+rows(G/'tables/later_points.csv'):
  name=q['name']
  if name in ('M30-Six','M30-Full','R-Six','R-Full'):a[q['case'],{'R-Six':'C-六项','R-Full':'C-完整'}.get(name,name)]=q
 return a
def file1(k):return (L/'work'/k if k in tests else raw(k))/'n1.dat'
def play(k,pin):
 d=raw(k);q=allcases[k];f,md,ev=origin0(k);b=bankpath(k);menu=meta/'net.list'
 rec=rd(d/'ok.json');parts=active(k)
 mlist=d/'plan';put(mlist,'65535'+' 0'*21+'\n'+''.join(r['id']+' '+r['route']+'\n'for r in parts))
 n1=file1(k)
 sig=dict(exe=sha(root/'bin/replay'),plan=sha(mlist),menu=sha(menu),source=sha(f),events=sha(ev),banks=sha(b),N1=sha(n1))
 assert sig['source']==rec['stream']==q['source']and sig['events']==rec['trace'] and sig['banks']==rec['banks']
 audit=d/'replay.json'
 if audit.is_file():
  v=rd(audit);assert all(v[x]==y for x,y in sig.items())and v['table']==sha(d/'points.csv')
  return rows(d/'points.csv')
 src=f.read_bytes();size=count(src);assert size==int(q['ref_bits'])
 nn=len(md);tmp=d/'packet.dat'
 u=run([root/'bin/replay',ev,b,d,n1,menu,mlist,tmp],d,'replay',pin)
 assert (d/'replay.log').read_text().split()==[str(nn),str(len(parts)+1)]
 z={int(r['id']):r for r in parts};data=[];b0=references()
 for j,pay in payload(src,tmp,[65535]+list(z),nn):
  if j==65535:assert pay==src;continue
  r=z[j];val=signal(pay,int(r['sps'],16));cost=count(val);over=cost-count(pay)
  assert over in (24,48);md0=hashlib.sha256(val).hexdigest()
  ref=b0.get((k,r['parent']))
  if ref:assert md0==ref['digest']and int(ref['bits'])==cost,(k,r['name'],r['parent'],ref['bits'],cost)
  if keep(r,k):
   dest=storebit(r['name'],k);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(val)
  data.append(dict(name=r['name'],mode=j,case=k,window=q['window'],cfg=q['cfg'],seq=q['seq'],start=q['start'],frames=nn,qp=q['qp'],fps=q['fps'],bits=cost,ref_bits=size,rate=cost*int(q['fps'])/nn/1000,ref_rate=q['ref_rate'],y=q['y'],u=q['u'],v=q['v'],header=over,source=sig['source'],digest=md0,matched=r['parent']if ref else''))
 assert len(data)==len(parts)
 write(d/'points.csv',data);put(audit,dict(case=k,n=len(parts),hits=sum(bool(y['matched'])for y in data),**sig,table=sha(d/'points.csv'),kib=u['kib'],cpu=u['cpu']))
 tmp.unlink();cold(b);cold(ev)
 for g in groups:cold(d/f'g{g}.dat')
 log(k,len(parts),u['kib'])
 return data
def go():
 for t in get('banks'):assert sha(models/t['file'])==t['sha']
 cases=sorted(allcases,key=lambda k:(['main','hold','extra','later'].index(allcases[k]['window']),-int(allcases[k]['ref_bits'])))
 def lane(i):return sum((play(k,i*2)for k in cases[i::3]),[])
 with cf.ThreadPoolExecutor(3)as th:v=sum(th.map(lane,range(3)),[])
 write(tables/'points.csv',v)
 write(tables/'proof.csv',[rd(raw(k)/'replay.json')for k in cases])
 write(tables/'uses.csv',[dict(case=k,**r)for k in cases for r in rows(raw(k)/'packet.dat.csv')])
 print('points',len(v))
if __name__=='__main__':go()
