from clock_ma import *
jobs=organise()
out=cc.defaultdict(list)
for k,(core,plan0)in jobs.items():
 n=sum(1 for _ in (clockbase/k).glob('*.ok'))
 out[core].append((k,n,times[k]*(len(plan0)-n)))
print('native timed',sum(n for r in out.values()for k,n,t in r),'/',sum(len(a)for _,a in jobs.values()))
for core,v in out.items():print(core,round(sum(t for k,n,t in v)),next((k+' '+str(n)for k,n,t in v if n and n<288),''))
for n in ['compile','alts','native','clock']:
 f=root/'logs'/n
 if f.exists()and f.stat().st_size:print(n,f.read_text().splitlines()[-1][:107])
for n in ('appbuild','checktime'):
 path=Path('/sys/fs/cgroup/user.slice/user-1000.slice/user@1000.service/app.slice/ma1-'+n+'.service')
 if path.exists():
  print(n,*(s+'='+str(round(int((path/('memory.'+s)).read_text())/1048576,1))for s in ('current','peak','swap.peak')if(path/('memory.'+s)).exists()))
print('native reference sets',len(list(clockbase.glob('*/all.csv'))))
