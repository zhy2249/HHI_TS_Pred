from qbase import *
groups={2:[6],3:[14]}
axis={2:'Q06',3:'Q14'}
parts={2:['预测类型','TIMD','亮度参考及候选','其他预测工具'],3:['帧内起始','帧内后续','帧间起始','帧间后续']}
ntag={2:4,3:4}
budgets={2:10,3:18}
short={2:6,3:18}
bits={2:8,3:4}
taskexpr={2:'(c<72?0:(c>=98&&c<=101)?1:c<87?2:3)',3:'(c<1221?0:c<1223?1:c==1223?2:3)'}
def extract(tag,g):
 p0=inl.split('State::'+tag+'(',1)[1].split('case '+str(g)+':',1)[1]
 return re.split(r'\n  (?:case \d+:|default:)',p0)[0]
def canon(s):
 return re.sub(r'\bq(\d+)\b',r'z\1',s)
def parse(N0):
 heads=groups[N0];a={};d0={};d1={};blocked=[]
 for g in heads:
  at=extract('temporal',g);b=extract('request',g);c=extract('additive',g)
  b0=extract('limited',g)
  for tag,lines in [('B',b),('C',c)]:
   for line in lines.splitlines():
    if not re.match(r' +const (?:uint16_t|int) q\d+=',line):continue
    s=line.strip()if tag=='B'else canon(line.strip())
    k=s.split('=',1)[0].split()[-1]
    dest=d0 if tag=='B'else d1
    if k in dest:assert s==dest[k],(g,k,dest[k],s)
    dest[k]=s
  for j,expr in re.findall(r'weights\[(\d+)\]\[(.+)\];',at):
   name='A'+j
   if set(int(k)for k in re.findall(r't\[(\d+)\]',expr))&(set(range(44,52))|set(range(57,62))):
    blocked.append(name);continue
   a[name]=(expr,'A',g)
  for j,expr in re.findall(r'part<\d+>\((\d+),(.*)\);',b):
   name='B'+j
   a[name]=(expr,'B' if ','+expr+');' in b0 else'b',g)
  for j,expr in re.findall(r'weight<\d+>\((\d+), (.*)\);',c):
   a['C'+j]=(canon(expr),'C',g)
  for j,expr in re.findall(r'fullScore\[(\d+)\]\[(.+)\];',c):
   name='C'+str(292+int(j));a[name]=(canon(expr),'C'if expr in c.split('if (shortPath)')[0]else'c',g)
 assert sum(k[0]=='C' for k in a)==budgets[N0],(N0,list(a))
 return d0,d1,a,blocked
def prune(d,expr):
 use=set(re.findall(r'\b[qz]\d+',expr));ans=[]
 for k,s in reversed(list(d.items())):
  if k in use:
   ans.append(s);use.update(re.findall(r'\b[qz]\d+',s))
 assert use<=set(d),use-set(d)
 return ans[::-1]
origins={g:parse(g)for g in groups}
if __name__=='__main__':
 for task in groups:
  d,e,a,blocked=origins[task];print(task,len(d),len(e),cc.Counter(h for x,h,g in a.values()),'skip',blocked)
  print('trail',[k for k,(x,t,g)in a.items()if 'trail.'in ''.join(prune(d if t in 'Bb'else e,x))])

