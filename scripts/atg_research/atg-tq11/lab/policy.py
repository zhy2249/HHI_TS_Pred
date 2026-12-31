from risk import *
TYPES='ASMG'
models={'R2':[6,2,4,2],'R4':[8,4,6,4],'R6':[12,6,8,6],'R8':[16,12,16,12],'R0':[0,0,0,0]}
def estimate_row(r,z,how='linear'):
 # linearized sigmoid in Q11: approximate 512 ln(2) p(1-p)/32 once.
 if how=='odds':return predict(r,z)
 r=r.astype('i4')
 if how=='base':return r
 a=2*r+1
 g=(181*a*(1024-a)+4096)>>13
 if how=='attenuate':z=(3*z+2)>>2
 z=z.clip(-32,32)
 return (r+((g*z+1024)>>11)).clip(0,511)
def head(i,b,tag='pnarrow',uncached=False):
 f,y,r=bank(i,b,not uncached)
 rules=model(b,tag)
 return y,r,np.stack([q.copy()for q in scores(f,rules)])
def evalraw(job):
 i,b=job;y,r,path=head(i,b)
 B=int(source()[i]['bits']);res=[]
 for label,m in models.items():
  n=m[TYPES.index(b)]
  if not n:continue
  for how in ['linear','odds','attenuate']:
   z=path[n-1];q=estimate_row(r,z,how)
   w=100./B;v=(lut[r,y]-lut[q,y])/32768
   res.append(dict(i=i,kind=b,model=label,method=how,n=n,total=len(v),gain=v.sum()*w,positive=(v>0).sum(),change=int(sum(q!=r))))
 return res
def select():
 with ProcessPoolExecutor(4)as ex:res=sum(ex.map(evalraw,it.product(ids('learn','select'),TYPES)),[])
 write('initial',res)
 for tag in ['learn','select']:
  for model0,m in models.items():
   if model0=='R0':continue
   for how in ['linear','odds','attenuate']:
    v=[x for x in res if x['i'] in ids(tag)and x['model']==model0 and x['method']==how]
    r=[sum(q['gain']for q in v if q['i']==i)for i in ids(tag)]
    print(tag,model0,how,round(np.mean(r),5),np.round(r,4))
if __name__=='__main__':select()
