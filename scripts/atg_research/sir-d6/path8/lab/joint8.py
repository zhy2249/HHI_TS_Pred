from eight import *
import numpy as np,struct
def seed():
 result={};features=tab8('response8')
 for row in features:
  if row['scope']!='1'or not int(row['n']):continue
  t,k=int(row['t']),int(row['key']);n=int(row['slots'])
  score=float(row['g'])**2/(4096+float(row['h']))
  result.setdefault((t,k),[]).append((score,n,int(row['layout'])))
 z=[]
 for t in range(50):
  for i in range(22):
   a=result.get((t,i),[(0,4,0)])
   high=max(a);choices=[x for x in a if x[2]!=high[2]]
   low=max(choices,key=lambda u:u[0]/u[1],default=high)
   z.extend([high[2],low[2]])
 with (work8/'seed8.bin').open('wb')as f:f.write(bytes(z));f.flush();os.fsync(f.fileno())
if __name__=='__main__':seed()
