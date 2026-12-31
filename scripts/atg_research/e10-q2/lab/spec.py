from training import *
taglist=['S','K','L','T','J','G','P','A','V','O','D','U','B','H','Lock','Abs','Sign','Gate','Equal','Alone']
families=[2,3]
def groupname(g):return '06'if g==2 else '14'
def subname(t,g,m):return t+'-'+groupname(g)+('' if m==15 else '.'+''.join(str(i+1)for i in range(4)if m>>i&1))
def groupcode(x,mask=15):return [x if mask>>j&1 else 0 for j in range(4)]
def freeze():
 lock=rd(meta/'lock.json')
 assert lock['selection']==sha(tables/'choices.csv') and lock['fit']==sha(tables/'locked.csv')and lock['dictionary']==sha(tables/'dictionary.csv')
 sel={(int(q['f']),q['tag']):q['variant']for q in get('choices')}
 records=get('final');unit={};profiles=[];details=[];links=[];codes=[];rev={};params=[]
 for i,t in enumerate(records,2):
  assert t['model']==sha(models/t['name'])
  f,cap,wb,z=model(t['name']);n=len(z)
  gate=t['variant'];unit[f,gate]=i;profiles.append((f,cap,wb,z))
  counts=[sum(bool(x[1+j])for x in z)for j in range(4)]
  shared=sum(sum(v!=0 for v in x[1:5])>1 for x in z);op=sum(min(x[1:5])<0 for x in z)
  if gate in ('Alone','Private'):assert not shared
  if gate in ('Abs','Gate','Positive','Equal','Common'):assert not op
  used=[pools[f][x[0]]for x in z];assert len(used)==n
  for j,x in enumerate(z):params.append(dict(id=i,f=f,ordinal=j,slot=x[0],addr=used[j]['name'],direction=' '.join(map(str,x[1:5])),step=x[5],zero=x[6],short=int(j<cap),distinct=len(set(x[7:])),sha=hashlib.sha256(bytes(x[7:])).hexdigest()))
  details.append(dict(id=i,f=f,task=axis[f],name=t['name'],variant=gate,n=n,cap=cap,bits=wb,weight_B=n*8*wb,active=' '.join(map(str,counts)),shared=shared,opposite=op,novel=sum(x['gate']=='E'for x in used),trail=int(any(x['trail']for x in used)),sha=t['model']))
 def id0(g,t):return 1 if t=='R'else unit[g,sel.get((g,t),t)]
 def count(g,arr):
  chosen=set(arr)-{0};assert len(chosen)<=1
  if not chosen:return 0,0,0
  i=chosen.pop()
  if i==1:return budgets[g],budgets[g]*8*bits[g],0
  q=details[i-2];f,cap,wb,bank=profiles[i-2];assert f==g
  n=sum(any(arr[j]and row[j+1]for j in range(4))for row in bank)
  return n,n*wb*8,q['trail']
 sps={int(x,16)for x in re.findall(r'0x[0-9A-Fa-f]{4}',(lib/'CommonLib/CommonDef.h').read_text().split('ids[limit+1]={')[1].split('};')[0])}
 assert len(sps)==505
 prior1={t['name']:t for t in q1('modes')}
 def add(n,role,t,scope,x,y,original='',sub=0):
  sig=(scope,*x,*y)
  if sig not in rev:
   if original:
    r=prior1[original];ix=int(r['id']);code=r['sps']
   else:
    ix=506+sum(int(q['id']>505)for q in codes);tag=0xB100+ix-505
    assert tag not in sps;sps.add(tag);code=f'0x{tag:04X}'
   # 0: target families only, 1: retain everything outside both, 2: retain Q without N.
   nx,bx,hx=count(2,x);ny,by,hy=count(3,y)
   q=dict(id=ix,name=n,sps=code,role=role,variant=t,scope=scope,n06=nx,n14=ny,n=nx+ny+[0,326,122][scope],weight_B=bx+by+[0,12096,4736][scope],bytes_pair=bx+by,trail=int(hx or hy),sub=sub,arms=' '.join(map(str,x+y)),origin=original)
   rev[sig]=q;codes.append(q)
  q=rev[sig];links.append(dict(alias=n,name=q['name'],id=q['id'],sps=q['sps'],role=role,variant=t,scope=scope,sub=sub))
 zero,one=[0]*4,[1]*4
 add('Current','control','R',0,zero,zero,'Current')
 add('R-F','base','R',1,one,one,'Full')
 add('R-Q','base','R',2,one,one,'Q')
 add('R-06','single','R',0,one,zero,'Q06')
 add('R-14','single','R',0,zero,one,'Q14')
 add('R-No06','drop','R',1,zero,one,'Full-Q06')
 add('R-No14','drop','R',1,one,zero,'Full-Q14')
 add('R-Pair','pair','R',0,one,one)
 add('Rest','rest','R',1,zero,zero)
 for t in taglist:
  x=groupcode(id0(2,t));y=groupcode(id0(3,t))
  add(t+'-F','full',t,1,x,y)
  add(t+'-06','single',t,0,x,zero)
  add(t+'-14','single',t,0,zero,y)
  add(t+'-Pair','pair',t,0,x,y)
  if t in ('S','K','L','T','G','P','V','H','Abs','Lock','Equal'):
   add(t+'-Only06','swap',t,1,x,one)
   add(t+'-Only14','swap',t,1,one,y)
   add(t+'-No06','drop',t,1,zero,y)
   add(t+'-No14','drop',t,1,x,zero)
   add(t+'-Q','pool',t,2,x,y)
 for ta,tb in [('K','S'),('S','K'),('T','S'),('S','T')]:
  for n,scope in [('F',1),('Pair',0)]:add(ta+tb+'-'+n,'mixed',ta+tb,scope,groupcode(id0(2,ta)),groupcode(id0(3,tb)))
 for t in ('R','S','K'):
  for g in groups:
   for m0 in [1,2,4,8,14,13,11,7,3,12,5,10]:
    ar=groupcode(id0(g,t),m0);add(subname(t,g,m0),'subset',t,0,ar if g==2 else zero,ar if g==3 else zero,sub=m0)
 write(tables/'banks.csv',details);write(tables/'params.csv',params)
 write(tables/'modes.csv',codes);write(tables/'links.csv',links)
 write(proj/'Q2-modes.csv',codes);write(proj/'Q2-links.csv',links);write(proj/'Q2-banks.csv',details)
 put(meta/'qmodels.list',''.join(str(q['id'])+' '+str(models/q['name'])+'\n'for q in details))
 put(meta/'selected.txt',''.join(str(q['id']or 65535)+' '+str(q['scope'])+' '+q['arms']+'\n'for q in codes))
 log(len(codes),'modes',len(links),'names',len(details),'banks',codes[-1]['id'])
if __name__=='__main__':freeze()
