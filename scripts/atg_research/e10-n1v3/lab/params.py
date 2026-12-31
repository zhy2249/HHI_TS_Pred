from core import *
n=root.parent/'e10-n1';er=root.parent/'e10-r0123';ab=p/'e10-ma1';s2=p/'e10-st2';s1=p/'e10-st1'
bvi=rd(meta/'bvi.json');cases=rd(meta/'inputs.json');cat={v['case']:v for v in rows(meta/'catalog.csv')}
traces=n/'traces';models=root/'models';cm=proj/'source/Lib/CommonLib'
variants=['H','L'];axes=['划分标志','四叉划分','方向','二分三分'];cfgs=['LB','RA'];letters='SPRVJ'
longs=['空间几何','划分路径','参考结构','参考纹理与运动','时空一致性']
def read(k):return rows(tables/(k+'.csv'))
def ix(a,*keys):
 z={tuple(r[k]for k in keys):r for r in a}
 assert len(a)==len(z);return z
def name(m):
 if m==0:return 'Current'
 if m==32:return 'B'
 return ''.join(s for j,s in enumerate(letters)if (m>>j)&1)
def prof(i):return ('H'if i<=32 else'L')+'_'+name(mask(i)) if i>0 else {0:'Current',-1:'fallback',-2:'off',-3:'Slim63',-4:'Slim43'}[i]
def mask(i):return 1+(i-1)%32 if i>0 else 0
def num(v,m):return m+(32 if v=='L' else 0)
def uid(i):return 0x9100+i if i>0 else 0
def feature(i):return 0 if i<2 else 1 if i<26 else 2 if i<48 else 4 if i<68 else 8 if i<108 else 16
def col(m,j):return [i for i in range(128)if i<2 or (m&feature(i))]
def role(k):return 'test' if k in cat else 'dev' if int(k[:2])in (2,8,12,17,25,28)else 'fit'
def order():return [32,1,2,4,8,16,31,30,29,27,23,15,3,7,12,9,11]+[i for i in range(1,32) if i not in important()]
def important():return {32,1,2,4,8,16,31,30,29,27,23,15,3,7,12,9,11}
def needs(m):return (m | 13) if m&16 else m
def outpath(i,k):return root/'replay'/k/f'{i}.bin'if i>0 else Path(cases[k]['file'])
def startup():
 assert len(cat)==16 and len(bvi)==137
 assert all(t['config'] in cfgs and not any(q['sequence']in t['seq']for q in cat.values())for t in bvi.values())
 assert len(set(k[:2] for k in bvi if role(k)=='dev'))==6
 assert len(set(k[:2] for k in bvi if role(k)=='fit'))==23
 if not (root/'metadata/catalog.csv').exists():raise RuntimeError
startup()
