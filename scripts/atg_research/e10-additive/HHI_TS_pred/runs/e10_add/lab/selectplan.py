from pathlib import Path as P
import csv,sys,json,math,shutil
base=P(sys.argv[1]);dest=P(sys.argv[2]);dest.mkdir(exist_ok=True)
jobs=list(csv.DictReader(open('fit/coverage.csv')))
total=sum(int(r['seen'])for r in jobs)
opts=[]
for i,z in enumerate(jobs):
 n=int(z['seen'])
 f=[(0.,0)]
 for depth in [2,4,6,8,10,12,15,18,22,26,30]:
  d,s,a,b,start=map(float,(base/str(depth)/f'{i}.value').read_text().split())
  assert int(s)==int(z['sample']) and d==depth
  f.append(((b-a)*n/s,depth))
 opts.append((n,f))
def choose(l,reg,fixed):
 def sel(x):
  val=0;sw=0;w=[]
  for n,f in opts:
   r,d=max(f,key=lambda a:a[0]-x*((n+reg)*a[1]+fixed*n*bool(a[1])))
   sw+=n*d;w.append(d);val+=r
  return (sw/total,sum(w),round(val,2),w)
 a=0;b=.05
 for _ in range(52):
  m=(a+b)*.5
  if sel(m)[0]>l:a=m
  else:b=m
 return sel(b)
spec={}
for j,(title,l,reg,fix)in enumerate([('micro',6,130000,2),('low',8,155000,3),('mid',10,78000,2),('deep',13,60000,2),('max',19,40000,0)]):
 key=choose(l,reg,fix)
 print(title,key)
 p=dest/title;p.mkdir(exist_ok=True)
 for i,dd in enumerate(key[-1]):
  fn=f'{i}.add'
  (p/fn).write_text((base/str(dd)/fn).read_text()if dd else '0 6\n')
 spec[title]=dict(train=key,cost=[l,reg,fix],identity=0xb300+j)
(dest/'order.txt').write_text(''.join('%s %d\n'%(tit,v['identity'])for tit,v in spec.items()))
(dest/'profiles.json').write_text(json.dumps(spec,indent=1))
