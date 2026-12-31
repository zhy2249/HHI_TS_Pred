from supplement import *
import choices as ch
from extra_source import extra,plus
post0=get('x7_mode')[0]
f0=groupkey(3,7)
rows0=idx(get('points')+get('hold_detail'),'method','case')
ks=list(cat)+[t[0]for t in hold];assert len(set(ks))==32
def reprice():
 u=meta/'extra.list';put(u,'65535 '+'0'*21+'\n24 '+info[f0]['route']+'\n211 '+post0['route']+'\n')
 def one(k,pin):
  a=rows0[f0,k];main=k in cat;d0=plus/'data'/k;d0.mkdir(parents=True,exist_ok=True)
  out=d0/'packed.dat';f=d0/'211.bin';stamp=d0/'price.json'
  if stamp.is_file() and f.is_file():
   old=rd(stamp);assert old['digest']==sha(f) and old['mode']=='211'and old['route']==post0['route'];return old
  if main:
   raw=ref(k).read_bytes();data=wd(k)/'banks.dat';assert sha(data)==rd(wd(k)/'aligned.json')['data'];ev=events(k)
  else:
   src,ev,md=paths(k);raw=src.read_bytes()
   assert appid(obs)==rd(aux/'observer.json')['digest'];data=observe(k,pin,src,md)
  run([root/'bin/router',ev,data,u,out,d0/'cost.csv'],d0,'price',pin)
  for code,pay in payload(raw,out,[65535,24,211],int(a['frames'])):
   if code==65535:assert pay==raw;continue
   val=signal(pay,0xD317 if code==24 else 0xC8D3);digest=hashlib.sha256(val).hexdigest()
   if code==24:assert digest==a['digest'];continue
   f.write_bytes(val);assert sha(f)==digest
   vv={s:a[s] for s in ['case','cfg','seq','start','frames','qp','ref_bits','ref_rate','y','u','v','source']}
   fps=cat[k]['fps']if main else a['fps']
   rec=dict(window='main'if main else 'hold',id='X7',mode='211',route=post0['route'],**vv,bits=count(val),rate=count(val)*int(fps)/1000/int(a['frames']),fps=fps,header=count(val)-count(pay),digest=digest,parent=a['digest'])
   assert int(rec['header'])==int(a['header'])
   put(stamp,rec)
  if not main:data.unlink()
  out.unlink();return rec
 def lane(i):return [one(k,i*2+1)for k in ks[i::2]]
 with cf.ThreadPoolExecutor(2)as th:pp=sum(th.map(lane,range(2)),[])
 write(tables/'x7_points.csv',pp)
def summary():
 imp=get('x7_points');summary=[];per=[]
 try:
  for label in ('main','hold'):
   block=[v for v in imp if v['window']==label];assert len(block)==16
   attrs={v['case']:dict(v,sequence=v['seq'],config=v['cfg']) for v in block}
   vals=dict(rows0)
   for v in block:
    k=v['case'];vals['X7',k]=v;vals['Current',k]=dict(v,bits=v['ref_bits'],header=0)
   ch.cat=attrs
   for v in ('Current',f0,'X3','X5','X2'):
    for c in cfgs:
     seq0=sorted({r['seq']for r in block if r['cfg']==c})
     b=[getcurve(vals,'X7',v,c,t)for t in seq0]
     assert len(b)==2
     l=dict(window=label,trial='X7',ref=idstr(v),cfg=c)
     summary.append(dict(**l,**{q:stats.mean(h[q]for h in b) for q in metrics},wins=sum(h['wins']for h in b)))
     per.extend(dict(**l,**t) for t in b)
 finally:ch.cat=cat
 write(tables/'x7_direct.csv',summary);write(tables/'x7_curves.csv',per)
 a=get('usage');cc0=[]
 for c in cfgs:
  q=[x for x in a if (int(x['atom'])<20 and x['group']==post0['route'][int(x['atom'])] and x['cfg']==c)]
  tb={(x['group'],int(n))for x in q for n in x['used'].split()}
  reads=sum(int(x['tables_read'])for x in q);cnt=sum(int(x['regular'])for x in get('aligned')if cat[x['case']]['config']==c)
  cc0.append(dict(id='X7',cfg=c,tables_used=len(tb),weight_B=sum(32 if g=='2'or t<292 else 64 for g,t in tb),peak=max(int(x['peak'])for x in q),reads=reads,per_regular=reads/cnt))
 write(tables/'x7_cost.csv',cc0)
 print([(v['window'],v['ref'],v['cfg'],round(v['bd_611_pct'],5),v['wins'])for v in summary])
if __name__=='__main__':reprice();summary()
