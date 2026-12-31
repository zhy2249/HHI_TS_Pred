from core import *
n=root.parent/'e10-n65423';er=root.parent/'e10-r0123';ab=p/'e10-ma1';s2=p/'e10-st2';s1=p/'e10-st1'
bvi=rd(meta/'bvi.json');cases=rd(meta/'inputs.json');cat={v['case']:v for v in rows(meta/'catalog.csv')}
traces=root/'traces';models=root/'models';cm=proj/'source/Lib/CommonLib'
variants=['H','L'];axes=['X','Y','尾部'];cfgs=['LB','RA'];letters='FOCTP'
longs=['邻域频率覆盖','频域方向','二维坐标关联','变换结构条件','当前轴进度']
def read(k):return rows(tables/(k+'.csv'))
def ix(a,*keys):
 z={tuple(r[k]for k in keys):r for r in a}
 assert len(a)==len(z);return z
def name(m):
 if m==0:return 'Current'
 if m==32:return 'B'
 return ''.join(s for j,s in enumerate(letters)if (m>>j)&1)
def prof(i):return ('H'if i<=32 else'L')+'_'+name(mask(i)) if i>0 else {0:'Current',-1:'fallback',-2:'off',-3:'Slim63'}[i]
def mask(i):return 1+(i-1)%32 if i>0 else 0
def num(v,m):return m+(32 if v=='L' else 0)
def uid(i):return 0x8f00+i if i>0 else 0
def col(m,j):return [i for i in range(162) if i<2 or ((m>>((i-2)//32))&1 and (j>0 or not 66<=i<98))]
def role(k):return 'test' if k in cat else 'dev' if int(k[:2])in (2,8,12,17,25,28)else 'fit'
def order():return [32,1,2,4,8,16,31,30,29,27,23,15,3,7]+[i for i in range(1,32) if i not in important()]
def important():return {32,1,2,4,8,16,31,30,29,27,23,15,3,7}
def active(m,k):return not (m==4 and k==0)
def outpath(i,k):return root/'replay'/k/f'{i}.bin'if i>0 else Path(cases[k]['file'])
def startup():
 assert len(cat)==16 and len(bvi)==137
 assert all(t['config'] in cfgs and not any(q['sequence']in t['seq']for q in cat.values())for t in bvi.values())
 assert len(set(k[:2] for k in bvi if role(k)=='dev'))==6
 assert len(set(k[:2] for k in bvi if role(k)=='fit'))==23
 if not (root/'metadata/catalog.csv').exists():raise RuntimeError
startup()
