from base import *
import numpy as np
def derive():
 terms=get('dictionary');sc,ct,_=[[int(y)for y in x.split()] for x in (meta/'basis.txt').read_text().splitlines()]
 full=np.array(list(map(int,(meta/'r1.txt').read_text().split())),dtype=int).reshape(354,64)
 pm=[list(map(int,re.findall('-?[0-9]+',s)))for s in (meta/'m30.h').read_text().splitlines() if s.strip().startswith('{') and s.count(',')>55]
 qn={}
 for k,fn in {6:'Q06_final_Positive',14:'Q14_final_Positive',10:'N4_final_Wide',13:'N5_final_Free'}.items():
  h,*rows0=[list(map(int,s.split()))for s in (meta/fn).read_text().splitlines()]
  qn[k]=rows0
 lines=[];values=[]
 for r in terms:
  g,j,i=[int(r[k])for k in ('group','local','original')]
  m0=[1]*4;offset=-ct[i];step=sc[i];w=full[i]*step
  if g<2:
   a=pm[i];m0=([*a[1:4],0]if g else [1,0,0,0]);w=np.array(a[4:]);step=1;offset=0
  if g in qn:
   a=qn[g][j];m0=a[1:5];step=a[5];w=(np.array(a[7:])-a[6])*step;offset=0
  assert len(w)==64
  lines.append(' '.join(map(str,[g,j,offset,*m0,*w]))+'\n')
  values.append(dict(group=g,local=j,offset=offset,step=step,scales=' '.join(map(str,m0)),unique=len(set(w)),lo=min(w),hi=max(w)))
 write(meta/'teacher.txt',''.join(lines));save('weight_stat',values)
if __name__=='__main__':derive()
