from training import *
def run0():
 d=root/'work/reproduce';d.mkdir(exist_ok=True)
 def lane(f,pin):
  res=[]
  groups0={v['variant']for v in get('choices')if int(v['f'])==f and v['tag']in('S','K','V')}
  for name in sorted(groups0):
   for phase in ['design','final']:
    stem=axis[f]+'_'+phase+'_'+name
    args=rd(root/('fit_'+stem+'.cmd'))[3:]
    if phase=='final':args[-2]=d/(axis[f]+'_design_'+name)
    args[-1]=d/stem
    r=run(args,root,'again_'+stem,pin)
    h=sha(d/stem);assert h==sha(models/stem)
    res.append(dict(f=f,name=stem,original=sha(models/stem),repeat=h,**r))
    log(stem,'OK')
  return res
 with cf.ThreadPoolExecutor(2)as t:
  a=t.submit(lane,2,3);b=t.submit(lane,3,7);out=a.result()+b.result()
 write(tables/'repeat.csv',out)
if __name__=='__main__':run0()

