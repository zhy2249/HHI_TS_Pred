from setup import *
models=root/'models'
def run1(label,bank,all0,stride,num,policy,scope,smooth,seed,pin):
 args=[root/'bin/fit',L/'work',bank,all0,stride,num,policy,scope,smooth,seed if seed in ('greedy','base')else models/seed,models/label]
 rec=models/(label+'.json')
 a=dict(name=label,bank=bank,all=all0,stride=stride,n=num,policy=policy,pool=scope,smooth=smooth,seed=seed,fit=sha(args[0]),seed_hash=sha(args[-2])if seed not in ('greedy','base')else'',list=sha(meta/'bvi.list'))
 if rec.exists():
  old=rd(rec);assert all(a[k]==old[k]for k in a)and old['sha']==sha(args[-1]);return old
 r=run(args,root,'train_'+label,pin)
 assert int(args[-1].read_text().splitlines()[0])==num
 x=dict(**a,sha=sha(args[-1]),**r);put(rec,x)
 log('trained',label,round(x['cpu'],2),x['kib']);return x
def trainplans(plans,phase):
 def runlane(i):
  a0=[]
  for label,bank,all0,stride,n,k,space,s,seed in plans:
   if bank==i:a0.append(run1(label,bank,all0,stride,n,k,space,s,seed,2*i))
  return a0
 with cf.ThreadPoolExecutor(2)as th:ans=sum(th.map(runlane,[0,1]),[])
 write(tables/(phase+'_training.csv'),ans)
if __name__=='__main__':
 trainplans([
  ('devS30',0,0,1,30,0,'fast',140,'preS'),('devM26',1,0,1,26,2,'fast',140,'preJ'),
  ('devC30',0,0,1,30,0,'C',180,'base'),('devC26',1,0,1,26,0,'C',180,'base'),
  ('devS26',0,0,1,26,0,'fast',140,'preS'),('devM30',1,0,1,30,2,'fast',140,'preJ'),
  ('devS34',0,0,1,34,0,'fast',140,'preS'),('devM22',1,0,1,22,2,'fast',140,'preJ'),
  ('devU6',0,0,1,30,0,'fast',140,'U6'),('devG26',1,0,1,26,1,'fast',140,'preJ'),
  ('devS32',0,0,1,32,0,'fast',140,'preS'),('devM24',1,0,1,24,2,'fast',140,'preJ'),
  ('devS28',0,0,1,28,0,'fast',140,'preS'),('devM28',1,0,1,28,2,'fast',140,'preJ'),
  ('devHard26',1,0,1,26,0,'fast',140,'hard'),
  ('devPriv26',1,0,1,26,3,'fast',140,'priv'),
  ('devCM26',1,0,1,26,2,'C',140,'base')
 ],'dev')
