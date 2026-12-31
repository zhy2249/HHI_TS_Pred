import os,json,zipfile,io,hashlib,csv,sys,statistics as stats,collections as cc,re
from pathlib import Path
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def sha(data):return hashlib.sha256(data).hexdigest()
A,E,Z,L,G=[Path(os.environ[k]) for k in ('OLD','E','Z','L','G')]
p='atg-e10_trace-000'
h=json.loads((Z/(p+'.ok.json')).read_text())
data=(E/(p+'.zip')).read_bytes();decl=(Z/(p+'.files.json')).read_bytes()
assert sha(data)==h['sha256'] and sha(decl)==h['list_sha256']
z=zipfile.ZipFile(io.BytesIO(data))
known=json.loads(decl)
assert set(z.namelist())==set(known)
cur={x['case']:x for x in read(A/'A0_points.csv') if x['scope']=='CE32' and x['name']=='Current'}
assert len(cur)==28
titlelist=sorted(set(x['title']for x in cur.values()))
labels=[x.split('|')[1].split(' ·')[0] for x in (G/'text.txt').read_text().splitlines()[::6]]
rows=cc.defaultdict(float);events=cc.Counter();first=cc.Counter();agg=cc.Counter();nev=cc.Counter()
stages=cc.Counter()
for nm in z.namelist():
 k=Path(nm).parts[-2]
 if k not in cur or '/A0/priced/'not in nm:continue
 raw=z.read(nm);assert sha(raw)==known[nm][0]
 for x in csv.DictReader(io.StringIO(raw.decode())):
  assert x['case']==k
  m=x['method'];f=int(x['syntax']);i=int(x['frame']);bits=float(x['price'])
  rows[m,k,f]+=bits;events[m,k,f]+=int(x['events'])
  agg[m,f,int(i==0)]+=bits;nev[m,f,int(i==0)]+=int(x['events'])
  if i==0:first[m,k,f]+=bits
  stages[k]+=1
assert len(stages)==28 and len(set(stages.values()))==1
for x in read(A/'A0_families.csv'):
 s=x['method'],int(x['family']),int(x['first'])
 assert abs(agg[s]-float(x['price_bits']))<1.e-5 and nev[s]==int(x['events']),s
print('read',len(stages),sum(stages.values()),'rows verified against 720 aggregates')
scope='HPSFVRMAK'
def stats0(m,fs):
 b='baseT'if m in 'VMR'else 'baseK'if m=='K'else 'base'
 def scale(k):return 100/int(cur[k]['bits'])
 def impact(model,k):return scale(k)*sum(rows[model,k,f]for f in fs)
 gross=[impact(m,k) for k in cur]
 net=[impact(m,k)-impact(b,k)for k in cur]
 other=[sum(rows[m,k,f]-first[m,k,f] for f in fs)*scale(k) for k in cur]
 def avglist(z,field,cat):return [stats.mean(x for x,k in zip(z,cur)if cur[k][field]==v)for v in cat]
 tl=avglist(gross,'title',titlelist);q=avglist(gross,'qp',['22','27','32','37'])
 return dict(method=m,fam='+'.join(map(str,fs)),price=stats.mean(gross),margin=stats.mean(net),worst=min(tl),wins=sum(a>0 for a in tl),qwins=sum(a>0 for a in q),points=sum(a>0 for a in gross),nonfirst=stats.mean(other),qp=q,titles=tl,events=sum(events[m,k,f] for k in cur for f in fs))
grid=[stats0(m,[f])for m in scope for f in range(20)]
grid.sort(key=lambda r:-r['price'])

from pathlib import Path
from collections import Counter
from study import O,D
import book
from book import sheet,save
from xml.etree import ElementTree as ET
# Only existing historical per-frame files are read. No executable or model is invoked.
assert sum(stages.values())==28*32*18*20
assert [len([x for x in cur if cur[x]['title']==t])for t in titlelist]==[4]*7
assert len(agg)==720
assert len(grid)==180
stlabel=['是否划分','划分方式','跳过','合并标志','合并索引','高级合并','预测与帧内','运动语法','根残差','分量残差','末位置','非零系数组','显著性','系数幅值','低频次变换','变换工具','符号预测','跳过变换残差','滤波与控制','其他']
names={'H':'历史','P':'路径','S':'空间','F':'频域','V':'参考亮度','R':'参考结构','M':'旧运动联合','A':'概率状态','K':'系数进度'}
pool=list(grid)+[stats0(m,[0,1])for m in scope]
def record(x):
 m=x['method'];fs=list(map(int,x['fam'].split('+')))
 allowed=(m!='K' or all(v in (10,11,12,13,16)for v in fs))
 n=sum(int(v['tests'])for v in read(A/'A0_families.csv')if v['method']==m and int(v['family'])in fs)
 label='划分合计' if len(fs)>1 else stlabel[fs[0]]
 v=dict(method=m,source=names[m],family=x['fam'],target=label,active=int(allowed and n>0),regular_bins=x['events'],mean_pct=x['price'],over_calibration_pct=x['margin'],non_first_pct=x['nonfirst'],min_title_pct=x['worst'],positive_titles=x['wins'],positive_qps=x['qwins'],positive_points=x['points'])
 v.update({k:x['qp'][j]for j,k in enumerate(['QP22','QP27','QP32','QP37'])})
 v.update(dict(zip(titlelist,x['titles'])))
 w=[sum(rows[m,k,f]for f in fs)for k in cur]
 v['bits_per_1k_bins']=sum(w)*1000/x['events'] if x['events'] else 0
 # Conditional flag and interval-history spill only. Do not rank when this family is unmodelled.
 if not v['active']:
  for key in list(v)[6:]:v[key]=''
 return v
calc=[record(x)for x in pool]
by={(r['method'],r['family']):r for r in calc}
print('cells:',sum(r['active'] for r in calc[:180]))
print('7/7+4/4 positive; >=0.05 and 0.1',[(a,sum(r['active'] and r['positive_titles']==7 and r['positive_qps']==4 and r['mean_pct']>=a for r in calc[:180])) for a in (0,0.05,0.1)])
print('focus keys')
focus=[('S','0+1'),('S','2'),('V','0+1'),('R','0+1'),('M','0+1'),('H','0+1'),('F','10'),('K','13')]
for key in focus:
 v=by[key];print(key,*[round(v[h],4)for h in ['mean_pct','min_title_pct','positive_points','non_first_pct','over_calibration_pct']])
def fnum(v,s=7):return (None,s)if v==''else(v/100,s)
def dx(m,f,k='mean_pct'):return fnum(by[m,f][k])
cand=[('02 S','邻块结构','划分 0+1','S','0+1','无时域，检查边遍历成本'),('02 S','邻块结构','跳过 2','S','2','同源不同语法，检查能否独立提案'),('04 V','参考亮度','划分 0+1','V','0+1','同位置亮度，不访问运动场'),('05 R','参考结构','划分 0+1','R','0+1','只访问标签，单列标签图负担'),('06 M','纯运动场','划分 0+1',None,'0+1','旧 M 含配准像素。纯运动值未知'),('07 X','位移差异','划分 0+1',None,'0+1','单独承担像素和运动访问，不继承旧 M 数值'),('01 H','短历史','划分 0+1','H','0+1','无跨帧，注意前一 bin 真值依赖'),('03 F','邻块频域','末位置 10','F','10','首帧占比较大，单独检查非首帧')]
book.F=O/'E10-M1-ST1-screen.xlsx'
sheet('推荐顺序','首选 4 项与扩展 4 项','优先级参考。蓝绿色数字来自旧 A0 的 LB 逐族区间费用估计，正值表示有利。黄色待填项只记新候选直接相对 Current 的四点 BD-rate，负值表示节码。', ['批次','ST1 来源','输入','目标与族号','旧 LB 估计','旧正向点','新 LB BD','新 RA BD','用途与边界'],[
 [('优先' if j<4 else '扩展',5),a,b,c,(None,7)if not m else dx(m,f), '待分离' if not m else str(by[m,f]['positive_points'])+'/28',(None,6),(None,6),rem]for j,(a,b,c,m,f,rem) in enumerate(cand)],[12,15,18,20,16,15,16,16,49],2,42)
def color(x):
 if x=='':return (None,4)
 return (x/100,13 if x>=.15 else 14 if x>=.08 else 15 if x>=.03 else 16 if x>0 else 17)
extra=['13695F','84CABA','CDEAE2','F1F6F8','FBE0D6']
book.style=book.style.replace('<fills count="11">','<fills count="16">').replace('</fills>',''.join(book.fill(c) for c in extra)+'</fills>').replace('<cellXfs count="13">','<cellXfs count="18">').replace('</cellXfs>',''.join(book.sty(3 if i==11 else 0,i,164,'right')for i in range(11,16))+'</cellXfs>')
sheet('历史热图','A0 九类信息 × 二十个实际语法族','28 个点，逐点按 Current 总码量归一，再等权平均。每格为区间费用节省占比，非 BD-rate。深绿为较高值，浅红为非正值。灰色空格表示没有本族的预测。',['族','编码目标']+[m+' '+names[m]for m in scope],[[i,(n,5),*[color(by[m,str(i)]['mean_pct']) for m in scope]]for i,n in enumerate(stlabel)],[8,22,15,15,15,15,18,17,20,17,18],2,28)
hdr=['来源','语法族','编码目标','平均估计','扣校准后','非首帧','最弱片名','片名正向 / 7','QP正向 / 4','点正向 / 28','每千bin位差','常规bin数']
def front(v):
 return [v['method']+' '+v['source'],v['family'],v['target'],*[fnum(v[k],12 if k=='mean_pct'else 7)for k in ('mean_pct','over_calibration_pct','non_first_pct','min_title_pct')],*[v[k]for k in ('positive_titles','positive_qps','positive_points')],round(v['bits_per_1k_bins'],4)if v['active']else'',v['regular_bins']]
sheet('逐族排序','A0 同一信息源模型的费用分解','180 个单族格子加 9 行划分合计，合计行不与单族相加。非首帧仍用完整窗口位数作分母。旧 M 包含运动和参考像素。',hdr,[front(v)for v in sorted(calc,key=lambda a:a['mean_pct'] if a['active']else -999,reverse=True)],[21,12,22,15,16,15,16,15,14,15,16,17],3,29)
sheet('分片与QP','片名及 QP 稳定性','先在当前点求价格差占总流比例。各 QP 列取七片平均，各片列取四个 QP 平均。只用来选试验，不能替代实际四点曲线。',['来源','语法族','编码目标','QP22','QP27','QP32','QP37',*titlelist],[[v['method'],v['family'],v['target'],*[color(v[k])for k in ['QP22','QP27','QP32','QP37',*titlelist]]]for v in calc],[10,12,21]+[15]*4+[max(16,len(n)+4) for n in titlelist],3,28)
sheet('使用说明','数据来源与筛选口径','E10-M1-ST1    /    仅分析历史数据，不含新训练、重写、计时或编解码结果。',['问题','方法及解释'],[[('输入',5),'原 E10-A0，LB_HIGH C/E 七片各 32 帧，QP22、27、32、37。核对归档 28 份 families.csv 与原始 720 条分组合计。'],[('正负号',5),'历史估计 = 100 × (Current 区间对数价格 − 旧单来源模型区间对数价格) ÷ Current 总计费位数，正值有利。不是只开该族的码流。'],[('校准敏感性',5),'V、R、旧 M 参考 baseT，K 参考 baseK，其余参考 base。在同一族的费用估计中抵消对应校准项。正式比较始终直接对 Current。'],[('判定',5),'结合总量、最弱片名、四个 QP、非首帧和额外访问成本。小幅和未启用项不能据此判断上限。'],[('适用范围',5),'M1 与 A0 的模型和特征不同。G、C0 没有对应旧单项。旧 M 综合项不能拆成新 M 与 X 的独立数值。RA 另用开发点重新筛选。'],[('验证',5),'只把目标族切到候选行，其余用原始行，维护合法历史。每组从相同入口单独推进区间与反馈，计入信令、终止、对齐与转义。']], [22,116],1,43)
save()
with zipfile.ZipFile(book.F)as out:
 assert out.testzip()==None and all(b'AB1' not in out.read(f'xl/worksheets/sheet{i}.xml') for i in range(1,6))
def pick(r,x):
 return r['active'] and r['positive_titles']==7 and r['positive_qps']==4 and r['mean_pct']>=x
sel=[r for r in calc[:180] if pick(r,.10)]
print('selected',[(x['method'],x['family'],round(x['mean_pct'],4),x['positive_points'])for x in sel])
assert len(sel)==6
from study import write
write(A/'A0_family_screen.csv',calc)
# Check all 28 case x method x family totals against stored per-case totals
n=0
for key in cur:
 t=Path(os.environ['Q'])/key/'complete.csv'
 if not t.is_file():continue
 records=read(t)
 for m in scope:
  u=[r for r in records if r['method']==m]
  assert len(u)==32 and all(r['case']==key for r in u)
  assert abs(sum(float(r['price'])for r in u)-sum(rows[m,key,f]for f in range(20)))<1e-6
  assert sum(int(r['reg'])for r in u)==sum(events[m,key,f]for f in range(20))
  n+=1
print('point crosschecks',n)
# Validate cells against independent normalization by title
import xml.etree.ElementTree as ET
with zipfile.ZipFile(book.F)as zz:
 for i,rn in enumerate([8,20,189,189,6],1):
  t=ET.fromstring(zz.read('xl/worksheets/sheet%d.xml'%i))
  body=t.find('{*}sheetData').findall('{*}row')[3:]
  assert len(body)==rn
  if i==2:
   for f,rr in enumerate(body):
    for j,m in enumerate(scope):
     v=rr.findall('{*}c')[j+2].findtext('{*}v')
     r=by[m,str(f)]
     if r['active']:
      assert abs(float(v)*100-stats.mean(r[t]for t in titlelist))<1e-9
     else:assert not v
print('checked xlsx rows & 180 cells')
