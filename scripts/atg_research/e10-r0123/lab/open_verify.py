from validate import *
from generate import stages
def verify():
 allv=idx(read('open_points'),'case','method')
 v=[]
 for t in [7,1,6,4,2,5,3]:
  for z,g in [('R3',3),('R2',2),('NT',4)]:
   for k in ('LB_BQMall_s64_f32_q32','RA_Johnny_s64_n33_q32'):
    expected=allv[k,name(z,g,t)]['digest']
    v.append(measure(root/'checks'/k,4,k,z,g,t,6,'open',expected,True))
  log('whole SHA',t,len(v))
 write(tables/'open_sha.csv',v)
def reject():
 k='LB_BQMall_s64_f32_q37'
 out=[]
 for g in gs:
  for a,b in [('R0','R1'),('R1','R0'),('H','R1'),('R1','H'),('R3','R1'),('R1','R3')]:
   app=exe(a,g);src=imageof(b,g,0,k)if b!='R3'else imageof('R3',3,7,k)
   fail=subprocess.run([app,'-b',src],capture_output=True)
   msg=(fail.stdout+fail.stderr).decode(errors='replace')
   assert fail.returncode and ('mismatch' in msg or 'ambiguous' in msg),msg[-310:]
   out.append(dict(stage=a,group=g,stream=b,app=sha(app),data=sha(src),status=fail.returncode))
 write(tables/'reject.csv',out)
if __name__=='__main__':
 resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 reject();verify()
