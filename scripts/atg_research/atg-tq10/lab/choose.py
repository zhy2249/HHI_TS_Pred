from design import *
compatible=np.array([[not set(a).intersection(b) for a in planes] for b in planes])
def matching(score):
 ids0=np.argmax(score.reshape(len(planes),-1),axis=1)+len(ANGLES)*np.arange(len(planes));v=score[ids0].clip(0)
 if not np.any(v>1.e-9):return []
 i,j=np.unravel_index(np.where(compatible,v[None,:]+v[:,None],-np.inf).argmax(),(len(v),len(v)))
 return [int(ids0[k])for k in [i,j]if v[k]>1e-9]
def design():
 learn=np.stack([np.load(cache/f'rot{i}.npy')for i in ids('learn')])
 sel=np.stack([np.load(cache/f'rot{i}.npy')for i in ids('select')])
 base=learn.mean(0);delta=sel.mean(0);y=base.transpose(3,0,1,2);c,f,t,k,plus,minus=y
 schemes={'C':np.zeros_like(c),'F':f,'relative':t,'RD':c,'use':f+c,'safe':np.where(c>=0,f,-np.inf),'bounded':np.where(c>=-.001,f,-np.inf),'stable':np.where((learn[:,:,:, :,0]>=-0.0005).sum(0)>=10,f+c,-np.inf)}
 models=[];pars=[]
 for key,value in schemes.items():
  for ori in [0,1]:
   plan=[matching(value[intra,ori])for intra in [0,1]]
   model=key+str(ori);pres={'name':model,'orient':ori,'plane':plan}
   gain,add=np.zeros(6),np.zeros(6)
   for cls in range(2):
    for n in plan[cls]:
     gain+=base[cls,ori,n];add+=delta[cls,ori,n]
     i,j,t=map(int,P0[n]);pars.append(dict(method=model,intra=cls,mirror=ori,i=i,j=j,k=t,fit=base[cls,ori,n,0],fitF=base[cls,ori,n,1],sel=delta[cls,ori,n,0],selF=delta[cls,ori,n,1]))
   models.append(pres)
   print(model,[[tuple(P0[n].tolist())for n in b]for b in plan],np.round([gain[0],gain[1],add[0],add[1]],6))
 save('basis',pars);(out/'proposals.json').write_text(json.dumps(models,indent=1))
def apply(h,p,o,plan):
 z=p.copy()
 for cls in range(2):
  x=h[:,4]==cls
  for l in plan['plane'][cls]:
   i,j,k=P0[l];t=(k/64)*(o[:,i]*o[:,j] if plan['orient']else np.ones(len(p)))
   c=((1-t*t)/(1+t*t))[x,None];s=(2*t/(1+t*t))[x,None]
   z[x,i,:3]=c*p[x,i,:3]+s*p[x,j,:3]
   z[x,j,:3]=-s*p[x,i,:3]+c*p[x,j,:3]
 return z
def score(i):
 h,p,o=sheet(i);rate0=100/int(points()[i-6]['whole_bits']);out0=[]
 for plan in js(out/'proposals.json'):
  q=apply(h,p,o,plan);args=dict(pairs=P0[:0]);y=sweep(h,q,o,**args)[:,0];ref=sweep(h,p,o,**args)[:,0]
  g=ref[:,0]-y[:,0];f=1-np.clip(y[:,1]-ref[:,0],0,1);u=1-np.clip(ref[:,1]-ref[:,0],0,1)
  out0.append(dict(i=i,method=plan['name'],gain=g.sum()*rate0,extra=(f-u).sum()*rate0,first=g[h[:,7]==0].sum()*rate0,rest=g[h[:,7]!=0].sum()*rate0))
 return out0
if __name__=='__main__':
 design()
 with ProcessPoolExecutor(4)as ex:y=sum(ex.map(score,ids('learn','select')),[])
 save('train_joint',y)
 for m in js(out/'proposals.json'):
  z=[t for t in y if t['method']==m['name']]
  print(m['name'],np.round([np.mean([q[x]for q in a])for a in [z[:12],z[12:]]for x in ['gain','extra']],6))
