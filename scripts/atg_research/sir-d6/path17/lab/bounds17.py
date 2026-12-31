from seventeen import *
def compute(write=True):
 rec=[]
 for part in ['select','check','ctc']:
  a=tab17('stability_'+part)
  old=tab17('verified_'+part)
  for c,v in by(a,lambda z:z['label']).items():
   s=lambda k:sum(int(z[k])for z in v)
   assert s('events')==sum(int(z['active'])for z in old if z['label']==c)
   assert s('batches')==sum(int(z['published'])for z in old if z['label']==c)
   x=dict(sample=part,label=c,events=s('events'),batches=s('batches'),unproved=s('unproved'),clip1=s('clip1'),clip2=s('clip2'),avg=sum(float(z['mean'])*int(z['batches'])for z in v)/s('batches'),peak=max(float(z['peak'])for z in v),bound=max(float(z['worst'])for z in v),worst_tasks=sum(float(z['worst'])>=1 for z in v))
   rec.append(x);print(part,c,x['batches'],x['unproved'],x['clip1'],x['clip2'],round(x['peak'],4))
 if write:save17('bounds',rec)
 else:assert tab17('bounds')==[{a:str(b)for a,b in v.items()}for v in rec]
if __name__=='__main__':compute()
