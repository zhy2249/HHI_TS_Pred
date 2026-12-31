from eight import *
import math,struct
scales=[128,256,512,1024,2048]
def plan(k,budget,free):
 rows=[z for z in tab8('response8')if int(z['scope'])==k and int(z['n'])]
 dp={0:(0,[])}
 for t,candidates in by(rows,lambda q:int(q['t'])).items():
  choices={}
  for q in candidates:
   g=float(q['g']);h=float(q['h'])
   # Prior information equal to 64 unit-variance slope samples at a score RMS of eight.
   alpha=4096;scale=16./math.log(2)
   a=min(127,max(-127,round(256*scale*g/(h+alpha))))
   w=a/(256*scale);merit=(w*g-.5*w*w*(h+alpha))/math.log(2)-1.
   if merit<=0 or a==0:continue
   n=int(q['slots']);tag=(int(q['key']),int(q['layout']))
   if n not in choices or merit>choices[n][0]:choices[n]=(merit,(t,n,*tag,a))
  new=dict(dp)
  for cost,(v,c)in dp.items():
   for n,(u,q)in choices.items():
    z=cost+n
    if z<=budget and (z not in new or v+u>new[z][0]):new[z]=(v+u,c+[q])
  dp=new
 cost=max(dp,key=lambda n:dp[n][0]);score,layout=dp[cost]
 return score,cost,layout
def first():
 buf=bytearray();a=[]
 for stage in range(2):
  for budget in scales:
   merit,cost,v=plan(stage,budget,0)
   z=[(255,0,0,0)for i in range(50)];offset=0
   for t,n,i,k,w in v:
    z[t]=i,k,w,offset
    a.append(dict(scope=stage,budget=budget,used=cost,estimated=merit,role=t,key=i,layout=k,weight=w,at=offset,n=n))
    offset+=n
   assert offset==cost
   for i,k,w,offset in z:buf.extend(struct.pack('<BBbxH',i,k,w,offset))
   print(stage,budget,cost,len(v),round(merit))
 with (work8/'plan8.map').open('wb')as h:h.write(buf);h.flush();os.fsync(h.fileno())
 save8('firstplan',a)
if __name__=='__main__':first()
