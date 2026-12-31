from validate import *
def evidence(i,method='X2'):
 h,p,o=sheet(i);r=points()[i-6];scale=100/int(r['whole_bits'])
 plan=next(x for x in js(out/'exits.json')if x['name']==PICKS[method])
 v,y,z,off,s,rot=calc(h,p,plan);a=np.arange(len(v));margin=v[a,s]-off.min(1)
 delta=off.min(1)-y[a,s];benefit=delta.clip(0)
 bins=np.array([-8,-4,-2,-1,-.5,0,.5,1,2,4,8])
 cat=np.searchsorted(bins,margin)
 repeat=np.minimum(h[:,2]+1,rot[:,1]+1)
 return np.vstack([h[:,4],cat,scale*np.ones(len(a)),margin.clip(max=0),benefit,repeat,np.minimum(16,h[:,2]+1),h[:,2]+1])
def main():
 cases={i:evidence(i)for i in range(6,32)}
 arr=np.hstack([cases[i]for i in ids('learn')])
 rows=[];model=[]
 for k in [.05,.25,.5,1,2,4,8]:
  for m in [0,1]:
   def code(q):return (q[0]*12+q[1]*m).astype(int)
   t=code(arr);fee=arr[4]-k;S=np.bincount(t,fee*arr[2],minlength=24);policy=S>0
   model.append(dict(price=k,info=m,classes=' '.join(map(str,np.where(policy)[0])),trainAbs=np.abs(S).sum()/12))
   for i,q in cases.items():
    action=policy[code(q)];D=q[4]-k;w=q[2];score=lambda y:float(w@y)
    rows.append(dict(i=i,price=k,info=m,tu=len(D),open=int(sum(action)),fraction=float(action.mean()),extraCols=float(q[5]@action/q[7].sum()),base=score(q[3]+q[4]),gross=score(q[3]+q[4]*action),value=score(q[3]+D*action),perfect=score(q[3]+np.maximum(0,D)),train_proxy=score(q[3])))
 save('decision_model',model);save('decision_rows',rows);summary=[]
 for group,idx in groups.items():
  for k in [.05,.25,.5,1,2,4,8]:
   compare=[]
   for m in (0,1):
    db=[q for q in rows if q['price']==k and q['info']==m and q['i']in idx]
    compare.append({k:np.mean([d[k]for d in db])for k in ['fraction','value','gross','base','perfect','extraCols']})
   u,v=compare
   bonus=v['value']-u['value']
   if group=='fit':
    v0,v1=[q['trainAbs']for q in model if q['price']==k];assert abs(bonus-(v1-v0)/2)<1e-9
   summary.append(dict(group=group,price=k,plain=u['value'],new=v['value'],bonus=bonus,perfect=v['perfect'],gross=v['gross'],called=v['fraction'],extra=v['extraCols']))
 save('decision',summary)
if __name__=='__main__':main()
