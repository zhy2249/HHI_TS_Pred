from paths import *
from spec import *
from pack import signal,payload,count
menu=get('modes');tab=idx(menu,'name');links={r['alias']:r['name']for r in get('links')}
def real(s):return links.get(s,s)
def dest(n,k):return root/'streams'/k/(real(n)+'.bin')
pm=idx(nj('proof'),'case');ref0=idx(q1('points'),'name','case')
pk=idx([q for q in nj('test')+nj('later')if q['part']=='0'],'case','family')
v=idx(get('validation'),'case')
def wire(k,f):return root/'wire'/k/f'g{f}.dat'
def one(k,pin):
 z=cases[k];f,md,ev=origin0(k);bank=bankpath(k);n1=file1(k)
 op=meta/'selected.txt';app=root/'bin/replay';net=meta/'qmodels.list';folder=root/'work'/k;folder.mkdir(exist_ok=True);done=folder/'ok.json'
 for u,b in [('source',f),('events',ev),('banks',bank),('N1',n1)]:assert sha(b)==pm[k,][u],(k,u)
 for g in [4,5]:assert sha(raw(k)/f'g{g}.dat')==pk[k,str(g)]['sha']
 for g in groups:
  assert sha(obsfile(k,g))==v[k,][f'h{g}'] and wire(k,g).stat().st_size==(capwidth[g]+8)*sum(map(int,v[k,][f'kept{g}'].split()))
 fingerprint=dict(app=sha(app),op=sha(op),menu=sha(net),source=sha(f),banks=sha(bank),N1=sha(n1),events=sha(ev),q06=sha(wire(k,2)),q14=sha(wire(k,3)))
 if done.is_file():
  x=rd(done);assert all(x[n]==y for n,y in fingerprint.items())and x['price']==sha(folder/'price.csv')and x['access']==sha(folder/'pack.dat.csv')
  return rows(folder/'price.csv')
 src=f.read_bytes();size=count(src);assert size==int(z['ref_bits'])and len(md)==int(z['frames'])
 packet=folder/'pack.dat'
 r=run([app,ev,bank,raw(k),n1,net,op,packet,root/'wire'/k,T/'models'],folder,'rate',pin)
 ids=[int(t['id']) or 65535 for t in menu];nn=len(md)
 assert (folder/'rate.log').read_text().split()==[str(nn),str(len(ids))]
 a=[]
 for m0,(j,pay)in zip(menu,payload(src,packet,ids,nn),strict=True):
  n=m0['name']
  if n=='Current':assert j==65535 and pay==src;val=pay
  else:assert int(m0['id'])==j;val=signal(pay,int(m0['sps'],16))
  cost=count(val);d0=cost-count(pay);assert d0 in ((0,)if j==65535 else (24,48))
  h=hashlib.sha256(val).hexdigest()
  if m0['origin']:
   orig=ref0[m0['origin'],k];assert h==orig['digest']and cost==int(orig['bits']),(n,k,h,orig['digest'])
  if n!='Current'and (k in main or n in ['S-F','S-Pair','S-06','S-14','K-F','K-Pair','K-06','K-14','R-Pair']):
   target=dest(n,k);target.parent.mkdir(exist_ok=True);target.write_bytes(val)
  a.append(dict(name=n,id=m0['id'],case=k,cfg=z['cfg'],window=z['window'],seq=z['seq'],start=z['start'],qp=z['qp'],frames=z['frames'],fps=z['fps'],bits=cost,ref_bits=size,header=d0,rate=cost*int(z['fps'])/nn/1000,ref_rate=z['ref_rate'],y=z['y'],u=z['u'],v=z['v'],source=z['source'],digest=h,matched=m0['origin']))
 write(folder/'price.csv',a)
 x=dict(case=k,n=len(a),**fingerprint,price=sha(folder/'price.csv'),access=sha(folder/'pack.dat.csv'),matches=sum(bool(t['matched'])for t in a),cpu=r['cpu'],peak_KiB=r['kib'],inverse='ok')
 put(done,x);packet.unlink();log('verified',k,len(a),r['kib'])
 return a
def collect(seq,tag):
 data=sum([rows(root/'work'/k/'price.csv')for k in seq],[])
 write(tables/(tag+'points.csv'),data)
 write(tables/(tag+'proof.csv'),[rd(root/'work'/k/'ok.json')for k in seq])
 write(tables/(tag+'activity.csv'),[dict(case=k,**r)for k in seq for r in rows(root/'work'/k/'pack.dat.csv')])
def go():
 for m0 in get('banks'):assert sha(models/m0['name'])==m0['sha']
 for nm in ['N4_final_Wide','N5_final_Free']:assert sha(T/'models'/nm)==next(q['sha']for q in nj('banks')if q['file']==nm)
 write(tables/'cases.csv',list(cases.values()))
 for keys0,label in [(main,'main_'),([k for k in cases if k not in main],'')]:
  keys=sorted(keys0,key=lambda k:-int(cases[k]['ref_bits']))
  def lane(i):
   for k in keys[i::3]:one(k,6+2*i)
  with cf.ThreadPoolExecutor(3)as t:list(t.map(lane,range(3)))
  collect(main if label else list(cases),label)
  log('done',label,len(keys))
if __name__=='__main__':go()
