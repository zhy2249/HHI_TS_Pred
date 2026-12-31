from dev import *
ctl=['R','H','Pr'];aliases0={q['alias']:q['name']for q in prev('aliases')}
oldm=idx(prev('modes'),'name');oldbank=idx(prev('banks'),'index')
def maskstr(mask):
 if mask==15:return 'ALL'
 if mask.bit_count()==3:return 'minus'+str((15^mask).bit_length())
 return ''.join(str(j+1)for j in range(4)if mask>>j&1)
def partkey(tag,t):
 if tag.startswith('base'):return 'X'
 if tag[0] in 'SK' and tag[1:].isdigit():return tag
 return 'legacy'+legacy[tag[:-1]]['units'].split()[t]
def resources(tag,t):
 label=partkey(tag,t)
 if label=='X':return {}
 if label.startswith('legacy'):
  return {a:(64 if a.startswith('A')else 32,ntrail[codes[a]],a[0]) for a in oldbank[label[6:],]['keys'].split()}
 v=unitlist(label);return {label+'.'+str(j):(32,ntrail[id0],names[id0][0]) for j,(id0,vec,*_)in enumerate(v)if vec[max(t-1,0)]}
def info(tag,s):
 g=int(s.split()[1]);vals=[resources(tag,t) if int(t>0)==g else {} for t in range(4)]
 use=set.union(*(set(q)for q in vals));n=0
 if s.startswith('3'):
  assert len(unitlist(tag))==len(use)
  n=int(sha(models/tag)[:8],16)
 return dict(tag=tag,section=g,n=len(use),fingerprint=sha(models/tag)if n else'',loads=' '.join(str(len(q))for q in vals),shared=sum(sum(k in q for q in vals)>=2 for k in use),triple=sum(sum(k in q for q in vals)==3 for k in use),description=s)
def build():
 mod=get('final_training')
 a=static()
 for k in mod:
  label=k['name'];assert sha(models/label)==k['sha']
  a[label]=param(label,k['bank'])
 parts=[info(t,s)for t,s in a.items()];write(tables/'dictionaries.csv',parts)
 put(meta/'final.list',''.join(t+' '+s+'\n' for t,s in a.items()))
 dmap={k:[k+'0']+[k+'1']*3 for k in ctl}
 for t in get('design'):dmap[t['name']]=[t['first']]+[t['last']]*3
 resources0={(tag,j):resources(tag,j)for tag in a for j in range(4)if int(a[tag].split()[1])==int(j>0)}
 label={k:i for i,k in enumerate(a)}
 cards=[];modes=[];mapping={};aliases=[]
 def make(n,p0,role0,x,scope=0):
  key=(tuple(partkey(z,j)for j,z in enumerate(x)),scope)
  if key in mapping:z=mapping[key]
  else:
   unit=[resources0[z,j]for j,z in enumerate(x)];r0={k:v for q in unit for k,v in q.items()}
   active=sum(int(len(u)>0)<<j for j,u in enumerate(unit));assert active
   origin=''
   if n in ctl and role0!='swap':
    origin=aliases0[n+'-'+p0]
   mode=len(modes)+1
   sig=oldm[origin,]['sps']if origin else f'0x{0xE400+mode:04X}'
   if 'legacy'in str(key)and not origin:
    # A single trained partition may exceed the reference only in the swap diagnostic.
    pass
   assert len(r0)<=56 or role0=='swap'or n=='H',(n,p0,len(r0))
   z=dict(id=mode,name=n+'-'+p0,sps=sig,family=n,part=p0,role=role0,scope=scope,units=' '.join(str(label[tag]*4+j)for j,tag in enumerate(x)),banks=' '.join(x),sizes=' '.join(str(len(z))for z in unit),tables=len(r0),weight_B=sum(v[0]for v in r0.values()),sum_local=sum(map(len,unit)),shared=sum(sum(k in u for u in unit)>=2 for k in r0),triple=sum(sum(k in u for u in unit)==3 for k in r0),trail=int(any(v[1]for v in r0.values())),A=sum(v[2]=='A'for v in r0.values()),B=sum(v[2]=='B'for v in r0.values()),C=sum(v[2]=='C'for v in r0.values()),parent=origin,keys=' '.join(sorted(r0)))
   modes.append(z);mapping[key]=z
  aliases.append(dict(family=n,part=p0,role=role0,scope=scope,alias=n+'-'+p0,name=z['name'],mode=z['id'],sps=z['sps']))
  return z
 for n,x in dmap.items():cards.append(dict(**make(n,'ALL','joint',x),label=n))
 for n,x in dmap.items():
  for k in range(1,15):
   if k.bit_count()==2 and n not in ('R','H','Pr','M30','M34','M32','M28','M26','M36','Equal','Private','Mask','Hist','C1','Rear','PrM','Focus','Fast'):continue
   v0=[t if k&(1<<j)else'base'+str(int(j!=0))for j,t in enumerate(x)]
   make(n,maskstr(k),{1:'single',2:'pair',3:'drop'}[k.bit_count()],v0)
  for h,scope in [('Six',1),('Full',2)]:make(n,h,'merge',x,scope)
 # Avoid constructing over-budget swap probes. Instead compare matched front/rear pairs on the same support.
 for n,x in dmap.items():
  if n in ctl:continue
  for t in range(4):
   v0=dmap['R'].copy();v0[t]=x[t]
   if len(set.union(*(set(resources0[z,j])for j,z in enumerate(v0))))<=56:make(n,'swap'+str(t+1),'swap',v0)
 assert len(set(z['sps']for z in modes))==len(modes)
 write(tables/'modes.csv',modes);write(tables/'aliases.csv',aliases);write(tables/'candidates.csv',cards)
 records=[]
 for t in mod:
  k=t['name']
  for j,(id0,vec,step,zero,x)in enumerate(unitlist(k)):
   m=vec if t['bank']=='1'else[vec[0],0,0]
   records.append(dict(tag=k,key=k+'.'+str(j),order=j,source=names[id0],id=id0,step=step,zero=zero,q=m[0],hv=m[1],bt=m[2],levels=len(set(x)),active=sum(int(z!=0)for z in m),opposite=int(min(m)<0),trail=int(ntrail[id0]),digest=hashlib.sha256(bytes(x)).hexdigest()))
 write(tables/'trained_tables.csv',records)
 put(meta/'frozen.json',{s:sha(tables/(s+'.csv'))for s in ['design','frontier','trained_tables','modes','candidates','aliases','final_training']})
 print('frozen',len(modes),len(aliases),len(cards))
 for z in cards:print(z['label'],z['id'],z['sizes'],z['tables'],z['shared'],z['triple'],z['trail'])
if __name__=='__main__':build()
