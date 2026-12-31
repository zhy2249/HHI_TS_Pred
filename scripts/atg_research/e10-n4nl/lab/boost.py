from scale import *
def boost(j):
 out=models/f'Y{j}.json';inp=models/f'Y{j}.par';txt=models/f'Y{j}.txt'
 if out.exists() and out.stat().st_size and len(rd(out))==2:return
 a=get(j,'W',0)['tables'];m=len(a);n=m+56;op={};lines=[]
 for b in a:
  code=[]
  for x in b['tests']:
   k=tuple(x)
   if k not in op:op[k]=len(op)
   code.append(op[k])
  lines.append(' '.join(map(str,code+b['weights'])))
 scores=sorted([v.split()for v in (models/('cuts'+str(j))).read_text().splitlines()],key=lambda x:-float(x[2]))
 for f,c,x in scores:
  if len(op)>=500:break
  k=(int(f),int(c))
  if k not in op:op[k]=len(op)
 put(inp,'\n'.join([f'{j} 0 1362 {n} 147456 4 {len(op)} 1 1.75 .3',str(len(op)),*[f'{i} {v}'for i,v in op],str(m),*lines,'8 9 1 .985','8 7 .98 .975'])+'\n')
 log('refine',j,len(op),n)
 t=run([root/'bin/boost',inp,txt],root,'log/refine'+str(j),4)
 it=iter(txt.read_text().splitlines());both=[]
 for jz in range(2):
  score=next(it);tt=[]
  for k in range(n):
   v=list(map(int,next(it).split()));assert len(v)==78
   tt.append(dict(tests=list(zip(v[2:14:2],v[3:14:2])),weights=[v[0]*c+v[1]for c in v[14:]]))
  both.append(dict(bank=j,config=score,tables=tt))
 put(out,both);os.sync();cold(models/('data'+str(j)));log('finished',j,t['cpu'])
def run0():
 for j in banks[5]:boost(j)
 arms=[]
 for i,(label,grid)in enumerate([('Y0',0),('Y1',0),('Y0',64),('Y1',64),('Y0',256)]):
  b=model(5,label,1,4)
  for x in b.values():x['prec']=grid
  arms.append(series(f'Y{i}N5',5,1905+10*i,b))
 report('Y5',replay(arms,'Y5',False,2));os.sync()
if __name__=='__main__':run0()

