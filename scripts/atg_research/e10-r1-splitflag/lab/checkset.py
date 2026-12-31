from play import *
import capture as cap,play as actor,rate
keys0=('LB_BasketballDrill_s384_f32_','LB_Johnny_s352_f32_','RA_BasketballDrill_s192_n33_','RA_PartyScene_s96_n33_')
other=rd(S/'metadata/inputs.json')
def readextra():
 p1={}
 for k,t in other.items():
  if not k.startswith(keys0):continue
  assert k not in windows
  logf=Path(t['log']);s=logf.read_text()
  f=Path(t['file']);n=int(t['frames']);assert sha(f)==t['sha256']
  x0=next(s.split()for s in s.splitlines() if re.match(r'^\s*'+str(n)+r'\s+a\s+',s))
  fps={'BasketballDrill':50,'Johnny':60,'PartyScene':50}[t['seq']]
  bits=count(f.read_bytes());assert abs(float(x0[2])-bits*fps/(1000*n))<.0001,(k,x0[2],bits)
  h=[struct.unpack('>d',bytes.fromhex(q))[0]for q in x0[7:10]]
  assert all(abs(float(x0[j+3])-h[j])<.000051 for j in range(3))
  assert re.findall(r'\[MD5:([\w,]+)\]',s)==t['md5']
  q=dict(case=k,cfg=t['config'],role=t['role'],seq=t['seq'],start=t['start'],frames=n,qp=t['qp'],ip=t['ip'],source=t['sha256'],log=sha(logf),fps=fps,y=h[0],u=h[1],v=h[2],ref_bits=bits,header=24*sps(f))
  cap.inputs[k]=t;cap.catalog0[k,'N1.1-C']=q;p1[k]=q
 assert len(p1)==16
 return p1
def sps(f):
 from streams import nal,typ
 return sum(typ(x)==17 for _,x in nal(f.read_bytes()))
def check():
 zz=readextra();write(tables/'check_cases.csv',list(zz.values()))
 orig=files
 def file2(k):
  a,b,c,t=orig(k);return a,b,c,'extra'
 def path2(k):return root/'work'/k/'banks.dat'
 for u in (cap,actor):u.windows=zz;u.files=file2;u.path0=path2
 sub=[t for t in plans if t['short']in ('A','B','C','T9','T6','T7','T8','T9-C','T9-A')or (int(t['scope'])and (t['origin']or t['short'].endswith('-T9')))]
 refs1=[dict(q,origin='') for q in sub]
 sm=meta/'check.list';emit([arm(65535,'Current',set())]+refs1,sm)
 def lane(i):
  results=[];obs0=[]
  for k in list(zz)[i::2]:
   q=cap.observe(k,2*i+1);source0[k,]=q;obs0.append(q)
   results+=actor.play(k,2*i+1,refs1,'backup',sm,lambda r:r['short'] in ('C','T9','Full-T9'))
  return results,obs0
 with cf.ThreadPoolExecutor(2)as th:zz0=list(th.map(lane,range(2)))
 write(tables/'check_capture.csv',sum([a[1]for a in zz0],[]))
 joined=sum([a[0]for a in zz0],[]);write(tables/'check_points.csv',joined)
 rate.source0={x:v for x,v in source0.items()if x[0]in zz}
 rate.windows=zz;rate.wds=['extra'];rate.calculate(rows(tables/'check_points.csv'),refs1,[r for r in get('families_ablation')if r['name']=='T9'],'check_')
if __name__=='__main__':check()
