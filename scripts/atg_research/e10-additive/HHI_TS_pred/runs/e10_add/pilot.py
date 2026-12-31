import clinic as c
import time,os,resource,subprocess,sys,csv
from pathlib import Path as P
stress=[k for k in c.testcases if ('RaceHorsesC' in k or 'FourPeople' in k) and k.endswith(('q22','q37'))]
os.sched_setaffinity(0,{4})
def measurement(p,exe,src,key):
 before=resource.getrusage(resource.RUSAGE_CHILDREN)
 sub=subprocess.run([exe,'-b',src],capture_output=True)
 after=resource.getrusage(resource.RUSAGE_CHILDREN)
 assert sub.returncode==0 and sub.stdout.count(b'(OK)')==32,(p,key,sub.stderr[:259],sub.stdout[-187:])
 val=(after.ru_utime-before.ru_utime)+(after.ru_stime-before.ru_stime)
 return val
records=[]
modes=['cur']+sys.argv[1:]
for i,key in enumerate(stress):
 seq=modes[i%len(modes):]+modes[:i%len(modes)]
 for name in seq:
  if name in ('g3','old3','cur'):exe=c.app(name);src=c.stream(name,key)
  else:exe=P('trial',name,'DecoderApp');src=P('trial',name,'streams',key,'stream.bin')
  v=measurement(name,exe,src,key)
  records.append(dict(method=name,case=key,cpu=v))
  print(key,name,round(v,4),flush=True)
for name in modes:
 print(name,100*sum(x['cpu']for x in records if x['method']==name)/sum(x['cpu']for x in records if x['method']=='cur'))
