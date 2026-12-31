from runner import *
def single(seq,mode,j,cpu):
 q=27;_,u=makejob(mode,'AI',seq,q,cpu)
 cmd=u['cmd'];cmd[cmd.index('-f')+1]='8';u.update(n=1)
 p=root/'paired'/f'{seq}_{mode}'/str(j);p.mkdir(exist_ok=True,parents=True)
 if (p/'ok.json').is_file():
  assert u==load(p/'plan.json')
  return load(p/'ok.json')
 put(p/'plan.json',u)
 print(stamp(),seq,mode,j,cpu,'start',flush=True)
 run(cmd,cpu,p,'enc.log')
 run(u['decode'],cpu,p,'dec.log')
 v=verify(p,u)
 print(stamp(),seq,mode,j,'end',round(v['app'],3),flush=True)
 return v
def compare():
 pool=ThreadPoolExecutor(3);modes=['Current','B0','D0'];table=[];out1=[]
 for t in titles:
  clocks=[5,7,9]
  for j in range(3):
   tasks=[pool.submit(single,t,m,j,clocks[(i+j)%3])for i,m in enumerate(modes)]
   z=[f.result()for f in tasks]
   for i,v in enumerate(z):table.append(dict(run=j,pin=clocks[(i+j)%3],**v))
   write(root/'tables'/'rotation.csv',table)
  for m in modes:
   v=[q for q in table if q['seq']==t and q['mode']==m]
   assert len(v)==3 and len(set(x['stream']for x in v))==1
   s=[q for q in table if q['seq']==t and q['mode']=='Current']
   res=dict(seq=t,mode=m,cpu=stat.median(x['cpu']for x in v),app=stat.median(x['app'] for x in v),cpu_pct=100*stat.median(x['cpu']for x in v)/stat.median(x['cpu']for x in s),app_pct=100*stat.median(x['app']for x in v)/stat.median(x['app']for x in s))
   out1.append(res);print('median',res,flush=True)
  write(root/'tables'/'rotation_summary.csv',out1)
if __name__=='__main__':compare()
