from play import *
def play(k,pin):
 d=root/'work'/'pairs'/k;d.mkdir(exist_ok=True,parents=True);q=allcases[k];f,md,ev=origin0(k);b=bankpath(k);menu=meta/'net.list'
 rec=rd(raw(k)/'ok.json');parts=[r for r in plan if r['name']=='S-only45_F']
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
 u=run([root/'bin/replay',ev,b,raw(k),n1,menu,mlist,tmp],d,'replay',pin)
 assert (d/'replay.log').read_text().split()==[str(nn),str(len(parts)+1)]
 z={int(r['id']):r for r in parts};data=[];b0=references()
 for j,pay in payload(src,tmp,[65535]+list(z),nn):
  if j==65535:assert pay==src;continue
  r=z[j];val=signal(pay,int(r['sps'],16));cost=count(val);over=cost-count(pay)
  assert over in (24,48);md0=hashlib.sha256(val).hexdigest()
  ref=b0.get((k,r['parent']))
  if ref:assert md0==ref['digest']and int(ref['bits'])==cost,(k,r['name'],r['parent'],ref['bits'],cost)
  if True:
   dest=storebit(r['name'],k);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(val)
  data.append(dict(name=r['name'],mode=j,case=k,window=q['window'],cfg=q['cfg'],seq=q['seq'],start=q['start'],frames=nn,qp=q['qp'],fps=q['fps'],bits=cost,ref_bits=size,rate=cost*int(q['fps'])/nn/1000,ref_rate=q['ref_rate'],y=q['y'],u=q['u'],v=q['v'],header=over,source=sig['source'],digest=md0,matched=r['parent']if ref else''))
 assert len(data)==len(parts)
 write(d/'points.csv',data);put(audit,dict(case=k,n=len(parts),hits=sum(bool(y['matched'])for y in data),**sig,table=sha(d/'points.csv'),kib=u['kib'],cpu=u['cpu']))
 tmp.unlink();cold(b);cold(ev)
 for g in groups:cold(d/f'g{g}.dat')
 log(k,len(parts),u['kib'])
 return data

def go():
 cases=[k for k in tests if tests[k]['window'] == 'main']
 def lane(i):return sum((play(k,i*2+1)for k in cases[i::2]),[])
 with cf.ThreadPoolExecutor(2)as th:v=sum(th.map(lane,range(2)),[])
 a=idx(get('points'),'name','case');assert all(a[x['name'],x['case']]['digest']==x['digest']for x in v)
if __name__=='__main__':go()
