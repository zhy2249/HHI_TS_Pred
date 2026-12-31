from base import *
def run0():
 app=root/'bin/retrainer'
 run(['g++','-O3','-std=c++17','-fno-fast-math','-ffp-contract=off','-march=native','-DCM_TRAINER=1','lab/fit.cpp','-o',app],root,'build_retrainer',3)
 log(sha(app),sha(root/'bin/fit'))
 out=root/'work/repeated';out.mkdir(exist_ok=True)
 def one(names,pin):
  res=[]
  for g,v in names:
   for phase in ['select','final']:
    name=f'N{g}_{phase}_{v}'
    param=rd(root/'models'/(name+'.json'))
    seed=param['seed']
    a=rd(root/('fit_'+name+'.cmd'))[3:];a[0]=str(app)
    a[-1]=str(out/name)
    if seed!='greedy':a[-2]=str(out/seed)
    z=run(a,root,'repeat_'+name,pin)
    match=sha(out/name)==param['model']
    log(name,match);assert match
    res.append(dict(model=name,original=param['model'],repeat=sha(out/name),fit=sha(app),**z))
  return res
 with cf.ThreadPoolExecutor(2)as w:
  a=w.submit(one,[(5,'Free'),(6,'Limit')],3);b=w.submit(one,[(4,'Wide'),(3,'Free'),(2,'M')],7)
  write(tables/'repeat.csv',a.result()+b.result())
if __name__=='__main__':run0()
