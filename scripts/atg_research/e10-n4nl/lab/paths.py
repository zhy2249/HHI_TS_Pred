from scale import *
def sample(j):
 raw=(models/('teacher'+str(j))).stat().st_size//4
 return raw
def build(j):
 out=models/f'P{j}.json'
 if out.is_file() and out.stat().st_size:return
 pr=rd(E/f'study/{j}/R2.json')
 q=cc.Counter()
 for tr in pr['forest']:
  def add(i,path):
   f,c,r=tr[i]
   if f==-1:return c,1
   st=path+[(f,c)]
   l,n=add(i+1,st);u,w=add(i+r,st)
   score=(l-u)**2*n*w/(n+w)
   if len(st)>=6:
    # Both prefix interactions and recent conditional tests. No inherited tree in the decoder.
    for sub in [st[:6],st[-6:],st[:2]+st[-4:]]:
     if len(set(sub))==6:q[tuple(sorted(sub))]+=score
   return (l*n+u*w)/(n+w),n+w
  add(0,[])
 cands=[list(t) for t,w in q.most_common(168)]
 base=[t['tests']for t in get(j,'Y',0)['tables']]
 m=len(base)+len(cands);log('P',j,len(cands),m)
 op={};lines=[]
 # Give 6-way interactions a chance to fit the high-mass terms before the more general addends.
 for cols in cands+base:
  tests=[]
  for col in cols:
   key=tuple(col)
   if key not in op:op[key]=len(op)
   tests.append(op[key])
  lines.append(' '.join(map(str,tests)))
 inp=models/f'P{j}.par';txt=models/f'P{j}.txt'
 # No test bins in the learner.
 put(inp,'\n'.join([f'{j} 0 1362 {m} 8 1 -1 1 2 .25',str(len(op)),*[f'{i} {v}'for i,v in op],*lines,'8 7 1 .97'])+'\n')
 r=run([root/'bin/fine',inp,txt],root,'log/paths'+str(j),6)
 it=iter(txt.read_text().splitlines());score=next(it);tab=[]
 for i in range(m):
  v=list(map(int,next(it).split()));assert len(v)==78
  tab.append(dict(tests=list(zip(v[2:14:2],v[3:14:2])),weights=[v[0]*t+v[1]for t in v[14:]]))
 put(out,[dict(bank=j,config=score,tables=tab)]);cold(models/('data'+str(j)));log('P done',j,r['cpu']);os.sync()
def evaluate():
 trials=[]
 for a,(key,d,step) in enumerate([('P0',4,0),('P0',4,64),('P0+Y0',4,0),('P0+Y0',4,64)]):
  x=model(5,key,1,d)
  for h in x.values():h['prec']=step
  trials.append(series(f'P{a}N5',5,2205+10*a,x))
 report('P5',replay(trials,'P5',False,2))
if __name__=='__main__':
 for j in banks[5]:build(j)
 evaluate()

