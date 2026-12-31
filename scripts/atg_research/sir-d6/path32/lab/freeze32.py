from thirtytwo import *
from native32 import options
def plan(save=True):
 audits=[];files=[lab32/n for n in ('blend32.cpp','adj32.cpp','adj32.py','write32.cpp','online32.hpp','native32.py','check32.py')]
 files+=[work32/'project.txt',work32/'write32',work32/'adj32',work30/'Slim30.bin',tb32/'policy.csv',tb32/'members.csv',tb32/'native_select.csv',pub32/'weigh.json']
 for name,key,code in options:
  w=work32/name
  x=next(q for q in tab32('policy')if q['name']==key)
  active=[r for r in tab32('members')if r['name']==key]
  assert len(active)==int(x['count'])and sum(int(q['size'])for q in active)*2==int(x['state'])
  slots=max(len(g)for g in by(active,lambda z:z['family']).values());file=w/('Read'+name)
  records=[v for v in tab32('native_select')if v['label']==name]
  assert len(records)==8 and all(sha(file)==a['program']and a['frames']==a['checked']for a in records)
  total=int(x['state']);n=(total+slots*3+8+3)//4*4
  cmd=subprocess.check_output(['nm','-CS',w/'RouteBin.o'],text=True)
  actual,=[int(r.split()[1],16)for r in cmd.splitlines()if r.endswith('online32::state')]
  assert actual==n
  files.extend([w/r for r in ('Contributions32.inl','Ctx32.cpp','RouteBin.cpp','RouteVLC.cpp','Ratio28.h','Read'+name)])
  audits.append(dict(label=name,key=key,code=hex(code),tables=len(active),weights=total//2,bytes=total,maxOps=slots,object=n,app=sha(file)))
 tag=dict(model='SIR-D6-32-R1',audit=audits,policy='D6-30 Slim30 frozen. All previous parameters fixed. Subset ranking from 77 BVI training streams only. Timed 8-stream native checks include 4 matched timing points in development. No CTC selection or re-encoding. Audit declared prior sensitivity controls separately from sparse historical evaluations. Earlier failed emission rejected and timing omitted.',files={str(f.relative_to(root)):sha(f)for f in files})
 t=pub32/'frozen.json';s=json.dumps(tag,indent=2)+'\n'
 if save:
  if t.exists():assert s==t.read_text()
  else:put(t,s)
  save32('cards',audits)
 else:
  assert t.read_text()==s and tab32('cards')==[{k:str(v)for k,v in a.items()}for a in audits]
 return audits
if __name__=='__main__':print(plan())
