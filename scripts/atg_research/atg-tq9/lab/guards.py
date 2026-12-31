from report import *
ACTIONS=np.array([0]+[v for t in range(16,129,16)for v in [-t,t]])
def unpack(i):
 with np.load(B/f'a{i}.npz')as f:tu=f['tu'];u=f['idx'];z=f['signals'].astype('i4')
 return tu,u,z
def code(mode,intra,start,dc,number,state,parity):
 # 16 cells per prediction class including spare addresses.
 sub=np.where(start,0,np.where(dc,2,1))
 if mode>0:
  high=state//2
  if mode==2:high=high^parity
  sub+=((number%2==0)&(sub==2))*high
 return 16*intra+4*sub+(number-1)
def dataset(i):
 tu,u,z=unpack(i)
 fr,w,h,l,Q,In,sbt,mt,nt,scale,sh,c=tu.T
 j,n,s,y,d,e,g,idx=z.T
 l0=idx==0;dc=j==0;prev=np.r_[0,(n[:-1]+1)//2]%2*(g==1)
 ds=np.ldexp(scale.astype(float),-sh)[u]
 w0=(100*w.astype(float)*h/1024/(.57*2.**((Q+.25)/3))/int(rows[i]['whole_bits']))[u]
 d0=np.floor(n*ds+.5);d1=np.floor((n+1)*ds+.5)
 assert np.array_equal(y,np.floor(d0+(63//n)*(d1-d0)/1024))
 return locals()
def cell(i):
 t=dataset(i);n=t['n'];keep=n<=4;u=t['u'];z=t['z'];a=t['In'][u]
 ks=[code(m,a,t['l0'],t['dc'],n,t['s'],t['prev'])[keep]for m in range(3)]
 d,e,y,d0,d1,w,s,N=[t[h][keep]for h in ('d','e','y','d0','d1','w0','ds','n')]
 g=np.zeros((3,32,2,len(ACTIONS)))
 for k,ac in enumerate(ACTIONS):
  step=np.floor(d0+((63//N)+ac)*(d1-d0)/1024)-y
  for yid,v in enumerate((d,e)):
   f=w*(2*v-step)*step
   for m,q in enumerate(ks):g[m,:,yid,k]=np.bincount(q,f,minlength=32)
 # Bounds for displacement theta times the unrounded unit D, for each frozen cell
 v=dataset_bounds(t)
 return g,v
def dataset_bounds(t):
 n=t['n'];j=t['j'];g=t['g'];l=t['l0'];ix=t['idx'];s=t['s'];u=t['u'];p=t['prev']
 w=t['w0'];h=t['ds'];d=t['d'];e=t['e'];I=t['In'][u];dc=t['dc']
 c=code(2,I,l,dc,n,s,p)
 q=(t['Q'][u]>=32).astype(int)+2*(t['nt'][u]>0)+4*(t['mt'][u]>0)
 occ=(g==1).astype(int)+2*(j<4)+4*(t['l'][u]>=16)+8*(s>=2)
 key=np.where(l,0,np.where(dc,2,1))
 out=[]
 for k,cells,cap in [('unit',n,4),('launch',n+8*l,4),('G',c,4),('Gplus',c+32*q,4),('expanded',n+8*(I+2*key+6*occ+96*q),8)]:
  z=n<=cap;code0=cells[z]
  den=np.bincount(code0,(w*h*h)[z]);dec=np.bincount(code0,(w*h*d)[z]);post=np.bincount(code0,(w*h*e)[z])
  hit=den>0
  out.append((k,np.vstack([np.where(hit,den,0),dec,post])))
 return out
def rule(v,members,mode):
 val=v[members,mode].mean(0)
 score=np.min(val,axis=1)-.01*(ACTIONS/1024.)**2
 return np.argmax(score,axis=1)
def calc(v,md,ix,i):
 a=rule(v,ix,md);pr=v[i,md];g=pr[np.arange(32),:,a];return g.sum(0),a,g
def estimate(x,ix):
 y=np.zeros((3,max(x[t].shape[1]for t in ix)))
 for i in ix:y[:,:x[i].shape[1]]+=x[i]
 m=y[0]>0;d,e,f=y[:,m]/len(ix)
 mid=np.where(e*f>0,np.minimum(abs(e),abs(f)),0)
 return dict(cells=int(m.sum()),local=(e*e/d).sum(),post=(f*f/d).sum(),common=(mid*mid/d).sum(),joint=((.5*(e+f))**2/d).sum())
if __name__=='__main__':
 with ProcessPoolExecutor(4)as ex:ws=list(ex.map(cell,range(6,32)))
 v=np.stack([g for g,_ in ws]);titles=[r['title']for r in rows[6:]]
 iz=lambda idx:[t-6 for t in idx]
 tr=iz(ids('learn'));out=[];w=[];bn=[];scores=[]
 for m in range(3):
  for i in range(26):
   for kind,S in [('train',tr),('cross',[j for j in range(26)if titles[j]!=titles[i]])]:
    r,a,c=calc(v,m,S,i)
    out.append(dict(i=i+6,mode=m,group=kind,local=r[0],post=r[1],end=c[[k for k in range(32) if k%16>=8]].sum(0)[0],active=(a>0).sum()))
    if i==0 and kind=='train':
     for cellnum,z in enumerate(a):w.append(dict(mode=m,cell=cellnum,delta=ACTIONS[z],trainLocal=v[tr,m,cellnum,0,z].mean(),trainPost=v[tr,m,cellnum,1,z].mean()))
     print(m,ACTIONS[a])
 write('robust',out);write('model',w)
 for k,_ in ws[0][1]:
  x=[dict(values)[k]for _,values in ws]
  for name,ix in [('learn',tr),('select',iz(ids('select'))),('LB-held',iz(ids('eval'))[:-1]),('RA-held',[25]),('all',list(range(26)))]:
   bn.append(dict(classifier=k,scope=name,**estimate(x,ix)))
 write('ceiling',bn)
 for typ in ['train','cross']:
  for group in [ids('learn'),ids('select'),ids('eval')[:-1],ids('eval')[-1:],list(range(6,32))]:
   print(typ,group[0],[[round(float(np.mean([q[key]for q in out if q['group']==typ and q['mode']==m and q['i']in group])),6)for key in ['local','post']]for m in range(3)])
