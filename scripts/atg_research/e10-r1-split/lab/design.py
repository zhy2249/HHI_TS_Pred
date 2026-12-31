from core import *
from pack import signal,payload,count
A=p/'e10-ma1';E=p/'e10-r0123';S=p/'e10-st2';R=d/'results/atg_e10_mixed'
cat={r['case']:r for r in rows(meta/'catalog.csv')}
cases=rd(meta/'inputs.json');cfgs=('LB','RA')
def db(src,*keys):
 v={tuple(q[k]for k in keys):q for q in src}
 assert len(v)==len(src);return v
def docs(f):return rows(R/(f+'.csv'))
def read(f):return rows(tables/(f+'.csv'))
def ref(k):
 f=Path(cases[k]['file']);assert sha(f)==cat[k]['source'];return f.read_bytes()
def gt(g):return ['','VRM-L-M1','W1','J3-Add-M1'][int(g)]
def digits(m):return ' '.join(str(i)for i in range(20) if m&(1<<i))
protocol={g:[x for x in docs('ma1/protocol')if x['stage']=='frozen' and int(x['group'])==g] for g in (1,2,3)}
evroot=E/'streams'
def moth(g):return f'R0_G{g}_'
def mark(g,r):return f'G{g}-{r}'
F=(1<<20)-1
mask={'N1':3,'N2':4,'N3':1<<9,'N4':1<<10,'N5':1<<13,'N6':56}
B=sum(mask.values());mask['Q']=F^B
assert B==0x263f and sum(mask.values())==F and all(not a&b for a,b in itertools.combinations(mask.values(),2))
task={'N1':'划分','N2':'跳过标志','N3':'分量残差与联合色度','N4':'末位置','N5':'系数幅值','N6':'合并语法','Q':'其余十一族','SIX':'六项合开','ALL':'原组完整'}
def profiles(g):
 deck=[(255,'Current',0,0),(0,'ALL',F,0),(1,'JOIN20',F,1),(2,'JOIN7',F,2),(3,'SIX',B,2),(4,'JOIN9',B,1)]
 for i,(n,m)in enumerate(mask.items()):
  deck.extend([(10+i,n,m,2),(20+i,'no'+n,F^m,2)])
  if n!='Q':deck.append((30+i,'less'+n,B^m,2))
 for r in protocol[g]:
  deck.append((100+int(r['code']),r['run'],int(r['active'],16),1))
 assert len(deck)==74 and len({r[0]for r in deck})==len(deck)
 return deck
def verify_frozen():
 f=p/'e10-mixed/source.zip';assert sha(f)=='39c60a7c460e388ed43f1ab8623e28d58d2223267da735524d6552958e22da71'
 for g in (1,2,3):
  q=profiles(g);put(meta/f'spec{g}', ''.join(f'{a} {b} {c}\n' for a,n,b,c in q))
  assert sha(meta/f'{g}_families.txt')==sha(A/f'metadata/{g}_families.txt')
  assert sha(old/f'prod{g}/source/Lib/CommonLib/E10Models.inl')=='c6a5c5cbc4dead9c728d472f71984011b350c06d3c25ee194e097acba2d7500f'
  assert sha(lab/'E10ModelWeights.inl')==sha(A/'lab/E10ModelWeights.inl')
 for k in cat:
  assert cat[k]['qp']==cases[k]['qp']or int(cat[k]['qp'])==int(cases[k]['qp'])
  assert sha(S/'traces'/k/'events.dat')==rd(S/'traces'/k/'ok.json')['digest']
def calc(g,k):
 out=root/'work'/str(g)/k;tr=A/'traces'/str(g)/(k+'.cmt');ev=S/'traces'/k/'events.dat'
 dest=out/'payload.dat';exe=root/'bin/verify'
 assert sha(tr)==rd(tr.with_suffix('.json'))['hash']
 marker=out/'computed.json'
 assert not marker.exists() or not dest.exists()
 met=run([exe,g,tr,ev,meta/f'{g}_families.txt',meta/f'spec{g}',dest,out/'work.csv'],out,'check',2+2*(g-1))
 line=(out/'check.log').read_text().strip()
 assert line.startswith(f"passed {cat[k]['frames']} frames {len(profiles(g))} streams slots"),line
 put(marker,dict(case=k,group=g,trace=sha(tr),source=cat[k]['source'],slots=line.split(' slots ')[1],exe=sha(exe),payload=sha(dest),**met));cold(tr);cold(ev)
 log('verified',g,k,met['kib'])
def lane(g):
 for k in sorted(cat,key=lambda s:int(cat[s]['qp']),reverse=True):
  out=root/'work'/str(g)/k
  if not(out/'computed.json').exists() or not(out/'payload.dat').exists():calc(g,k)
if __name__=='__main__':
 verify_frozen()
 with cf.ThreadPoolExecutor(3)as pool:list(pool.map(lane,[1,2,3]))
 os.sync()

