from paths import *
from pack import signal,payload,count
pm=idx(nj('proof'),'case');input1=idx([q for q in nj('test')+nj('later')if q['part']=='0'],'case','family')
full0={q['case']:q for q in nj('points')if q['name']=='S-only45_MF'}
def one(k,core):
 z=cases[k];f,md,ev=origin0(k);old=pm[k,];bank=bankpath(k);n1=file1(k);net=T/'metadata/net.list';a=root/'work'/k;rec=a/'done.json'
 a.mkdir(exist_ok=True)
 for name,x in [('source',f),('events',ev),('banks',bank),('N1',n1),('menu',net)]:
  assert sha(x)==old[name],(k,name)
 assert old['source']==z['source']and len(md)==int(z['frames'])
 for g in range(2,7):assert sha(raw(k)/f'g{g}.dat')==input1[k,str(g)]['sha'],(k,g)
 op=meta/'plan';app=root/'work/replay';finger=dict(source=sha(f),app=sha(app),plan=sha(op),original=full0[k]['digest'])
 if rec.exists():
  val=rd(rec);assert all(val[name]==v for name,v in finger.items())and val['table']==sha(a/'rates.csv')
  return rows(a/'rates.csv')
 cur=f.read_bytes();size=count(cur);assert size==int(z['ref_bits'])
 packet=a/'packets'
 r=run([app,ev,bank,raw(k),n1,net,op,packet],a,'replay',core)
 ids=[65535]+[m['id']for m in menu[1:]];assert (a/'replay.log').read_text().split()==[str(len(md)),str(len(ids))]
 results=[]
 for m,(j,val)in zip(menu,payload(cur,packet,ids,len(md)),strict=True):
  name=m['name']
  if name=='Current':
   assert val==cur and j==65535;coded=val
  else:
   assert j==m['id']
   if name=='Empty':assert val==cur
   coded=signal(val,int(m['sps'],16))
  bits=count(coded);header=bits-count(val)
  assert header in ((0,)if name=='Current'else (24,48))
  digest=hashlib.sha256(coded).hexdigest()
  if name=='Full':assert digest==full0[k]['digest']and bits==int(full0[k]['bits'])
  if name!='Current'and (k in main or name in ('Q','N','Full')or name.startswith('N+Set')):
   file=dest(name,k);file.parent.mkdir(parents=True,exist_ok=True);file.write_bytes(coded)
  results.append(dict(name=name,id=m['id'],case=k,cfg=z['cfg'],window=z['window'],seq=z['seq'],start=z['start'],qp=z['qp'],frames=z['frames'],fps=z['fps'],bits=bits,ref_bits=size,header=header,rate=bits*int(z['fps'])/len(md)/1000,ref_rate=z['ref_rate'],y=z['y'],u=z['u'],v=z['v'],source=z['source'],digest=digest))
 assert len(results)==len(menu);write(a/'rates.csv',results)
 put(rec,dict(case=k,n=len(results),**finger,table=sha(a/'rates.csv'),cpu=r['cpu'],peak_KiB=r['kib'],reference='exact',full='exact',empty_payload='exact',inverse='ok'))
 packet.unlink()
 log(k,len(results),r['kib']);return results
def go():
 for t in nj('banks'):assert sha(T/'models'/t['file'])==t['sha']
 put(meta/'plan',''.join(' '.join(map(str,[(t['id'] or 65535),t['mask']]+route(t)))+'\n'for t in menu))
 seq=sorted(cases,key=lambda k:(['main','hold','extra','later'].index(cases[k]['window']),-int(cases[k]['ref_bits'])))
 def lane(i):return sum((one(k,8+2*i)for k in seq[i::2]),[])
 with cf.ThreadPoolExecutor(2)as ex:data=sum(ex.map(lane,[0,1]),[])
 write(tables/'cases.csv',list(cases.values()));write(tables/'points.csv',data);write(tables/'proof.csv',[rd(root/'work'/k/'done.json')for k in seq])
 log('complete',len(data),len(seq))
if __name__=='__main__':go()
