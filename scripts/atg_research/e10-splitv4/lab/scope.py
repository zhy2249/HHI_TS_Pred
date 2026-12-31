from core import *
v3=p/'e10-n1v3';n=p/'e10-n1';er=p/'e10-r0123';s1=p/'e10-st1';s2=p/'e10-st2';ab=p/'e10-ma1'
cm=proj/'source/Lib/CommonLib';models=root/'models';traces=root/'traces';pub=root/'release';report=root/'report'
bvi=rd(meta/'bvi.json');cases=rd(meta/'inputs.json');cat={v['case']:v for v in rows(meta/'catalog.csv')}
cfgs=['LB','RA'];letters='FHA';axes=['是否划分','四叉划分','方向','二分三分'];bits=[1,2,4]
def read(x):return rows(tables/(x+'.csv'))
def ix(a,*cols):
 z={tuple(q[k]for k in cols):q for q in a};assert len(z)==len(a);return z
def name(m):return ''.join(c for j,c in enumerate(letters)if m&(1<<j)) or 'B'
def mask(i):return i%10 if i>0 else 0
def base(i):return i//10%10
def kind(i):return i//100
def stem(i):return [0,31,31,11,3][base(i)]
def trainid(b):return [0,1,1,3,4][b]
sets=['B','N','ALL','SPV','SP'];families=['-','Q8','Q4','Q4fix','Q4w','Tree','Old']
def prof(i):return f'{families[kind(i)]}_{sets[base(i)]}_{name(mask(i))}' if i>0 else {0:'Current',-1:'fallback',-2:'off',-3:'Slim8',-4:'Slim4'}[i]
def uid(i):return 0x9800+i if i>0 else 0
def modegroup(f,b,m):return 100*f+b*10+m
def valid(f,b):
 if f in (1,2):return range(8)if b in (0,1,2)else [0,7]
 if f==3:return range(8)if b in (0,2)else [0,7]
 if f in (4,5):return [7]if not b else [0,7]
 return [0]if b else []
modes=[modegroup(f,b,m)for f in range(1,7)for b in range(5)for m in valid(f,b)]
def important(i):return i in (100,101,102,104,107,117,120,127,137,147,200,201,202,204,207,217,220,227,237,247,307,327,427,527,610,620,630,640)
def fields(b,m):
 a=[0,1]+(list(range(2,128))if b==1 else list(range(2,48))+list(range(68,108))if b==3 else list(range(2,48))if b==4 else [])
 for j in range(3):
  if m&(1<<j):a.extend(range(128+32*j,160+32*j))
 return a
def role(k):return 'test' if k in cat else 'dev'if int(k[:2])in (2,8,12,17,25,28)else 'fit'
def outpath(i,k):return root/'replay'/k/f'{i}.bin'if i>0 else Path(cases[k]['file'])
assert len(modes)==100 and len(bvi)==137 and len(cat)==16 and len(set(k[:2]for k in bvi))==29
assert all(s['sequence']not in u['seq']for u in bvi.values()for s in cat.values())

def jobs():
 return [(b,m) for b in [1,3,4,0]for m in ([0,7,1,2,4,3,5,6]if b<2 else [0,7])]
def base_mask(b):
 return {0:32,1:31,3:11,4:3}[b]
