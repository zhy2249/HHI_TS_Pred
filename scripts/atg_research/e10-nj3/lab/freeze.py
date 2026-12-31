from capture import *
from dev import model,models,priority
cfgs=('LB','RA')
sel={(int(x['f']),x['scene']):x['rule'] for x in get('locked')}
sequence={'R':'原组三','S':'无额外历史首选','K':'限制高频读取','P':'放开历史','L':'轻量','M':'原读取档位'}
def full(g):return (1<<ntag[g])-1
def code(mask,g):
 return 'all' if mask==full(g) else ''.join(str(t+1)for t in range(ntag[g]) if mask>>t&1)
def key(g,v):return 'N'+str(g)+'-'+v
def writeplans():
 allv=get('final_training')
 devd=idx(get('develop'),'f','variant')
 for a in allv:
  if 'Private'in a['variant']or 'Alone'in a['variant']:
   assert a['policy']=='-1' and all(sum(z!=0 for z in v[1:5])==1 for v in model(a['name'])[3])
  assert sha(models/a['name'])==a['model']
 learn={};ctrl={};byid={};records=[];parameters=[]
 for i,a in enumerate(allv,3):
  g,k,b,m0=model(a['name']);n=a['variant']
  learn[g,n]=i
  m=inv[g];controls=[sum(int(r[j+1]!=0)for r in m0)for j in range(ntag[g])]
  byid[i]=(g,m0,b,k)
  hist=any(m[q[0]]['trail']for q in m0)
  shared=sum(sum(u!=0 for u in r[1:5])>1 for r in m0)
  r=dict(bank=i,f=g,variant=n,n=len(m0),cap=k,bits=b,weight_B=len(m0)*b*8,shared=shared,opposite=sum(min(v[1:5])<0 for v in m0),active=' '.join(map(str,controls)),trace=int(hist),extra=sum(m[q[0]]['gate']=='E'for q in m0),sha=a['model'],file=a['name'])
  records.append(r)
  for j,v in enumerate(m0):
   source=m[v[0]];parameters.append(dict(bank=i,f=g,variant=n,order=j,slot=v[0],address=source['name'],step=v[5],zero=v[6],m1=v[1],m2=v[2],m3=v[3],m4=v[4],negative=int(min(v[1:5])<0),uses=sum(u!=0 for u in v[1:5]),short=int(j<k),trail=source['trail'],levels=len(set(v[7:])),sha=hashlib.sha256(bytes(v[7:])).hexdigest()))
 for g in groups:
  for s,rule in [('R','ref'),('S','lead'),('K','matched'),('P','peak'),('M','natural'),('L','light')]:
   ctrl[g,s]=1 if s=='R'else learn[g,sel[g,rule]]
 ids0={r['bank']:r for r in records}
 old={r['id']:r for r in fd('all_catalog')}
 out=[];aliases=[];rev={}
 def blank():return [0]*21
 def setg(z,g,i,mask=None):
  for t in range(ntag[g]):
   z[atom0[g]+t]=i if mask is None or mask>>t&1 else 0
  return z
 def cost(z):
  sources={};n=0;bytes0=0;trail=0;masks=[]
  for g in groups:
   pins=z[atom0[g]:atom0[g]+ntag[g]]
   a0={t for t in pins if t};assert len(a0)<=1
   masks.append(''.join(str(u+1)for u,t in enumerate(pins)if t)or'-')
   if not a0:continue
   b=a0.pop()
   if b==1:
    h=sum(t>0 for t in pins)
    num=budgets[g]if g!=6 else sum(x for j,x in enumerate([26,22,22])if pins[j])
    n+=num;bytes0+=num*(64 if g in [4,5]else 32);sources[g]='R'
   else:
    group,params,bits,short=byid[b];assert group==g
    used=[a for a in params if any(t and a[j+1]for j,t in enumerate(pins))]
    assert len(used)<=budgets[g]
    n+=len(used);bytes0+=len(used)*bits*8
    sources[g]=ids0[b]['variant']
    trail|=int(any(inv[g][v[0]]['trail']for v in used))
  return dict(n=n,weight_B=bytes0,trace=trail,tasks='/'.join(masks),choice=' '.join(f'N{g}.{v}'for g,v in sources.items()))
 def add(n,role,g,v,z,ref='',mask=0,orig=''):
  k=tuple(z)
  if k not in rev:
   ix=len(out)+1
   sig=(old[orig]['sps']if orig in old else {'M30-Six':'0xE475','M30-Full':'0xE476'}.get(orig,f'0xAB{ix:02X}'if ix<256 else f'0x{0xAC00+(ix-256):04X}'))
   item=dict(id=ix,name=n,sps=sig,role=role,f=g,variant=v,mask=mask,ref=ref,parent=orig,scope1=z[0],Q=z[20],**cost(z),route=' '.join(map(str,z)))
   out.append(item);rev[k]=item
  r=rev[k];aliases.append(dict(alias=n,actual=r['name'],mode=r['id'],sps=r['sps'],f=g,role=role,variant=v,mask=mask));return r
 def branch(g,v,mask=None):
  if mask==None:mask=full(g)
  n=key(g,v);b=ctrl.get((g,v),learn.get((g,v)));assert b
  ref=key(g,'R')
  if mask!=full(g):n+='.'+code(mask,g);ref+='.'+code(mask,g)
  orig=('N'+str(g)+(''if mask==full(g)else'.'+code(mask,g))+'-C')if v=='R'else''
  return add(n,'single'if mask==full(g)else'subset',g,v,setg(blank(),g,b,mask),ref,mask,orig)
 def joint(scope,choice):
  z=blank()
  for g,v in choice.items():setg(z,g,ctrl[g,v])
  if scope in ['6','F','M6','MF']:z[:4]=[2 if 'M'in scope else 1]*4
  if scope in ['F','MF']:z[20]=1
  return z
 for v in ['R','S','K','P','M','L']:
  for g in priority:branch(g,v)
 for v in ['R','S','K','P','L','M']:
  all5={g:v for g in groups}
  for s in ['45','5','6','F','M6','MF']:
   orig={'6':'C-六项','F':'C-完整','M6':'M30-Six','MF':'M30-Full'}.get(s,'')if v=='R'else''
   choose0={g:v for g in (4,5)}if s=='45'else all5
   add(v+'-'+s,'aggregate',0,v,joint(s,choose0),'R-'+s,orig=orig)
 for g in priority:
  for r,f in learn:
   if r==g:branch(g,f)
  for v in ['R','S','K','P','M']+(['Wide','Equal','WEqual','WMask','WPrivate']if g in [4,5]else[]):
   for mask in range(1,full(g)):branch(g,v,mask)
 for v in ['R','S','K','P','L','M']:
  for g in groups:
   add(v+'-minus'+str(g),'drop',g,v,joint('5',{t:v for t in groups if t!=g}),'R-minus'+str(g))
   if v!='R':
    for s in ['5','F']:
     add(v+'-swap'+str(g)+'_'+s,'swap',g,v,joint(s,{t:(v if g==t else'R') for t in groups}),'R-'+s)
  if v!='R':
   for s in ['5','6','F','MF']:
    add(v+'-only45_'+s,'pair',0,v,joint(s,{t:(v if t in (4,5)else 'R') for t in groups}),'R-'+s)
 # One common family-level rule keeps the original cap for N2/3/6 while allocating full reads to N4/5.
 for g in (4,5):
  for v in ['M','S','K']:
   add(v+'-only'+str(g)+'_45','swap45',g,v,joint('45',{t:v if t==g else 'R'for t in (4,5)}),'R-45')
 assert len(set(r['sps']for r in out))==len(out)
 assert all(z['n']<=148 for z in out)
 write(tables/'banks.csv',records);write(tables/'params.csv',parameters);write(tables/'modes.csv',out);write(tables/'links.csv',aliases)
 put(meta/'net.list',''.join(f"{q['bank']} {models/q['file']}\n"for q in records))
 put(meta/'profile.json',dict(models=sha(tables/'banks.csv'),route=sha(tables/'modes.csv'),input=sha(tables/'bvi.csv')))
 print('plans',len(out),len(aliases),len(records))
 for e in out[:22]:print(e['name'],e['id'],e['choice'],e['n'])
if __name__=='__main__':writeplans()
