from calibration import *
from freeze import *
which=['tI_F8','P1_6','F1_6','F2_6','J2_6','V3_6','C4_18','C5_18']
variants=['lift','skip','both','flat']
form=[n+'-'+v for n in which for v in variants]
def latent(d,raw,sk,pattern):
 z=np.clip(d,-64,64)
 j=raw>>7
 count=(j<2)
 if pattern=='lift':m=np.where(sk,3,1)
 if pattern=='skip':m=3*sk
 if pattern=='both':m=np.full(len(d),3)
 if pattern=='flat':m=np.full(len(d),1)
 return ((m*z+(4<<j))>>(3+j))*count
def trial(tag,raw):
 a=Events(4,tag,cap=0);j=21
 assert simple(4,j)=='q7<=1'and np.all(a.a[:,j//6]<64)
 sk=(a.a[:,j//6]>>(j%6)&1)==0
 u=a.raw>>7;rows=[];gaps=[]
 for name in which:
  d=compute(a,name)
  p0=prob(a.raw,d)
  q0=loss(p0,a.y)
  z=np.clip(d,-64,64)*step*(1-.5*(u==1))
  h=z*z*p0*(1-p0);grad=(a.y-p0)*z
  for flag in [0,1]:
   for c in [-1,0,1]:
    mask=(sk==flag)&(u<2)&((a.cfg==c) if c>=0 else True);s=a.w[mask]
    A=s@grad[mask];B=s@h[mask]
    raw.append(dict(stage=tag,base=name,cfg=['LB','RA','pooled'][c],skip=flag,events=s.sum(),G=A,H=B,rate=A/B if B else 0,oct=int(np.rint(8*A/B)) if B else 0))
  if tag=='fit':continue
  for label in variants:
   y=latent(d,a.raw,sk,label);ds=d+y;p1=prob(a.raw,ds)
   diff=(p1!=p0);hh=np.where(a.y,1.,0.)
   new=loss(p1,a.y)
   old=a.ref;kl=loss(p1,1)*a.p+loss(p1,0)*(1-a.p)-loss(a.p,1)*a.p-loss(a.p,0)*(1-a.p)
   for cid,sl in byleaf(a.ids):
    m=a.w[sl];calc=lambda v:float(m@v[sl])
    qh=calc(q0);q1=calc(new);q2=calc(old)
    rows.append(dict(model=name+'-'+label,group=4,cid=cid,cfg=a.cfg[sl[0]],n=len(sl),pop=m.sum(),base=calc(a.b),old=q2,cost=q1,kl=calc(kl),equal=calc(p1==a.p),res_old=calc(a.y-a.p),res_new=calc(a.y-p1)))
    gaps.append(dict(plan=name,rule=label,cid=cid,cfg=a.cfg[sl[0]],n=m.sum(),enabled=calc((u<2)&((sk==1) if label=='skip'else True)),moves=calc(diff),before=qh,after=q1,gain=qh-q1))
  print(tag,name,flush=True)
 if tag!='fit':
  save('lift_'+tag,rows);save('changes_'+tag,gaps)
def finish():
 def base(n):return n.split('-')[0]
 rows=get('valid');src=by(rows,lambda r:r['model']);q=by(get('lift_check'),lambda r:r['model'])
 data=[]
 for n in form:
  a=[{**r,'model':n} for r in src[base(n)]if int(r['group'])!=4]
  assert len(a)==264 and len(q[n])==64
  data.extend(a+q[n])
 save('lift',data)
if __name__=='__main__':
 u=[];trial('fit',u)
 pass0=dict(note='Post hoc low-raw slope from BVI fits for MergeIdx. Joint shift and 3 one-factor controls. No change elsewhere.',qsrc='group4 slot3 bit3',threshold=256,clip=64,skipped=3,other=1,plans=form)
 savejson(root/'formula.json',pass0)
 trial('dev',u);trial('check',u);save('moments',u);finish()

